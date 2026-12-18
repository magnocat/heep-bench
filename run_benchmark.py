#!/usr/bin/env python3
"""HEEP-Bench v2.1.0 Universal Stateless Runner (Local & Cloud OpenAI-Compatible APIs).

Author: Magno Fernando da Fonseca (MagnoCat Tecnologia)
License: Apache License 2.0
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import platform
import re
import sys
import time
from datetime import datetime, timezone
from typing import Any
from urllib import error, request

PROTOCOL_VERSION = "2.1.0"
PROTOCOL_LABEL = f"HEEP-Bench v{PROTOCOL_VERSION}"
OFFICIAL_DATASET_V2_SHA256 = "638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547"


def sanitize_endpoint_url(url: str) -> str:
    """Redact private LAN and mesh VPN IPv4 addresses before persisting logs."""
    return re.sub(
        r"(?<=://)(?:100\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3})(?=[:/]|$)",
        "127.0.0.1",
        url,
    )


def get_sha256(filepath: str) -> str:
    """Compute streaming SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def extract_message_content(raw_resp: dict[str, Any]) -> str:
    """Extract assistant content cleanly from standard and reasoning-model responses."""
    choices = raw_resp.get("choices") or []
    if not choices:
        raise KeyError("API response does not contain choices.")
    msg = choices[0].get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict) and part.get("type") == "text":
                parts.append(str(part.get("text", "")))
            elif isinstance(part, str):
                parts.append(part)
        content = "\n".join(parts)
    if content is None:
        content = ""
    text = str(content).strip()
    if not text and "text" in choices[0] and choices[0]["text"]:
        text = str(choices[0]["text"]).strip()
    return text


def query_openai_compatible(
    base_url: str,
    api_key: str,
    model: str,
    prompt: str,
    temperature: float = 0.0,
    seed: int = 42,
    max_tokens: int = 2048,
    timeout: int = 300,
    repeat_penalty: float | None = None,
    no_cache: bool = False,
    retries: int = 3,
) -> dict[str, Any]:
    """Execute an isolated stateless /v1/chat/completions POST call with retry backoff."""
    url = f"{base_url.rstrip('/')}/chat/completions"
    payload: dict[str, Any] = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "top_p": 1.0,
        "max_tokens": max_tokens,
    }
    if seed is not None and "generativelanguage.googleapis.com" not in base_url:
        payload["seed"] = seed
    if repeat_penalty is not None:
        payload["repeat_penalty"] = repeat_penalty
    if no_cache:
        payload["cache"] = {"no-cache": True}

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "User-Agent": f"HEEP-Bench/{PROTOCOL_VERSION}",
    }
    encoded_body = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    last_exc: Exception | None = None
    max_attempts = max(1, retries)
    for attempt in range(1, max_attempts + 1):
        req = request.Request(url, data=encoded_body, headers=headers, method="POST")
        try:
            with request.urlopen(req, timeout=timeout) as resp:
                body_bytes = resp.read()
                return json.loads(body_bytes.decode("utf-8"))
        except error.HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace")[:500]
            except OSError:
                err_body = ""
            last_exc = RuntimeError(f"HTTP {exc.code}: {exc.reason} {err_body}".strip())
            if exc.code == 429 and attempt < max_attempts:
                retry_hdr = exc.headers.get("Retry-After") if exc.headers else None
                wait_s = float(retry_hdr) if (retry_hdr and retry_hdr.isdigit()) else min(15.0 * attempt, 65.0)
                time.sleep(wait_s)
                continue
            if exc.code in (408, 409, 500, 502, 503, 504) and attempt < max_attempts:
                time.sleep(min(3.0 * attempt, 15.0))
                continue
            break
        except (error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            last_exc = exc
            if attempt < max_attempts:
                time.sleep(min(2.0 * attempt, 10.0))
                continue
            break

    assert last_exc is not None
    raise last_exc


def load_completed_keys(output_path: str) -> set[tuple[str, int]]:
    """Compact output_path keeping only status == 'ok' records and return completed keys."""
    done: set[tuple[str, int]] = set()
    if not os.path.exists(output_path):
        return done
    kept_lines: list[str] = []
    had_non_ok = False
    with open(output_path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            try:
                rec = json.loads(stripped)
                key = (str(rec["prompt_id"]), int(rec["run"]))
                if rec.get("status") == "ok" and key not in done:
                    done.add(key)
                    kept_lines.append(json.dumps(rec, ensure_ascii=False))
                else:
                    had_non_ok = True
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                had_non_ok = True
                continue
    if had_non_ok:
        with open(output_path, "w", encoding="utf-8", newline="\n") as wf:
            wf.writelines(kline + "\n" for kline in kept_lines)
    return done


def build_environment_config(
    *,
    execution_timestamp_utc: str,
    model_id: str,
    runtime: str,
    base_url: str,
    quantization: str,
    temperature: float,
    max_tokens: int,
    seed: int,
    runs_per_prompt: int,
    prompts: list[dict[str, Any]],
    dataset_sha256: str,
    weights_sha256: str,
    system_info: dict[str, Any],
) -> dict[str, Any]:
    """Build standardized Section 1 environment_config.json dictionary."""
    has_control = any(bool(p.get("is_control", False)) for p in prompts)
    return {
        "protocol_version": PROTOCOL_VERSION,
        "execution_timestamp_utc": execution_timestamp_utc,
        "model_id": model_id,
        "provider": runtime,
        "base_url": base_url,
        "quantization": quantization,
        "weights_sha256": weights_sha256,
        "parameters": {
            "temperature": temperature,
            "top_p": 1.0,
            "max_tokens": max_tokens,
            "seed": seed,
        },
        "runs_per_prompt": runs_per_prompt,
        "control_group_enabled": has_control,
        "total_prompts": len(prompts),
        "dataset_sha256": dataset_sha256,
        "dataset_status": (
            "VERIFIED_OFFICIAL" if dataset_sha256 == OFFICIAL_DATASET_V2_SHA256 else "MODIFIED_DATASET"
        ),
        "system_info": system_info,
    }


def run_benchmark(
    *,
    dataset_path: str,
    output_path: str,
    base_url: str,
    api_key: str,
    model: str,
    runtime: str = "ollama-local",
    quantization: str = "unknown",
    runs: int = 5,
    temperature: float = 0.0,
    max_tokens: int = 2048,
    seed: int = 42,
    timeout: int = 300,
    repeat_penalty: float | None = None,
    weights_path: str | None = None,
    no_cache: bool = False,
    concurrency: int = 1,
    retries: int = 3,
    overwrite: bool = False,
    resume: bool = False,
    prompt_ids: list[str] | None = None,
    limit: int | None = None,
    env_config_path: str | None = None,
) -> dict[str, Any]:
    """Execute HEEP-Bench prompts in isolated stateless calls and write raw_results.jsonl."""
    if runs < 1:
        raise ValueError("--runs must be >= 1.")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    dataset_hash = get_sha256(dataset_path)

    with open(dataset_path, "r", encoding="utf-8") as f:
        prompts: list[dict[str, Any]] = json.load(f)

    if prompt_ids:
        wanted = set(prompt_ids)
        prompts = [p for p in prompts if p["id"] in wanted]
    if limit is not None and limit > 0:
        prompts = prompts[:limit]

    weights_sha256 = "N/A"
    weights_size_bytes: int | None = None
    if weights_path and os.path.isfile(weights_path):
        weights_sha256 = get_sha256(weights_path)
        weights_size_bytes = os.path.getsize(weights_path)

    safe_base_url = sanitize_endpoint_url(base_url)
    system_info: dict[str, Any] = {
        "os": f"{platform.system()}-{platform.machine()}",
        "python": platform.python_version(),
        "processor": platform.machine(),
        "runtime": runtime,
        "quantization": quantization,
        "weights_sha256": weights_sha256,
        "base_url": safe_base_url,
    }
    if weights_size_bytes is not None:
        system_info["weights_size_bytes"] = weights_size_bytes

    exec_start_utc = datetime.now(timezone.utc).isoformat()
    env_cfg = build_environment_config(
        execution_timestamp_utc=exec_start_utc,
        model_id=model,
        runtime=runtime,
        base_url=safe_base_url,
        quantization=quantization,
        temperature=temperature,
        max_tokens=max_tokens,
        seed=seed,
        runs_per_prompt=runs,
        prompts=prompts,
        dataset_sha256=dataset_hash,
        weights_sha256=weights_sha256,
        system_info=system_info,
    )

    resolved_env_path = env_config_path or os.path.join(
        os.path.dirname(output_path) or ".", "environment_config.json"
    )
    with open(resolved_env_path, "w", encoding="utf-8", newline="\n") as ef:
        json.dump(env_cfg, ef, ensure_ascii=False, indent=2)
        ef.write("\n")

    if os.path.normpath(output_path) == os.path.normpath("results/raw_results.jsonl"):
        with open("environment_config.json", "w", encoding="utf-8", newline="\n") as root_ef:
            json.dump(env_cfg, root_ef, ensure_ascii=False, indent=2)
            root_ef.write("\n")

    if overwrite and os.path.exists(output_path):
        os.remove(output_path)

    completed = load_completed_keys(output_path) if resume else set()

    tasks: list[tuple[int, dict[str, Any], int]] = []
    idx_counter = 0
    for item in prompts:
        for run_idx in range(1, runs + 1):
            idx_counter += 1
            if (str(item["id"]), run_idx) in completed:
                continue
            tasks.append((idx_counter, item, run_idx))

    def _execute_one(task: tuple[int, dict[str, Any], int]) -> tuple[int, dict[str, Any]]:
        order_idx, item, run_idx = task
        start = time.perf_counter()
        try:
            raw_resp = query_openai_compatible(
                base_url=base_url,
                api_key=api_key,
                model=model,
                prompt=item["prompt"],
                temperature=temperature,
                seed=seed,
                max_tokens=max_tokens,
                timeout=timeout,
                repeat_penalty=repeat_penalty,
                no_cache=no_cache,
                retries=retries,
            )
            content = extract_message_content(raw_resp)
            usage = raw_resp.get("usage", {}) or {}
            status = "ok" if content else "empty_response"
        except (RuntimeError, error.URLError, TimeoutError, OSError, KeyError, ValueError) as exc:
            content = str(exc)
            usage = {}
            status = "error"

        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        record = {
            "protocol": PROTOCOL_LABEL,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "model_id": model,
            "system_info": system_info,
            "dataset_sha256": dataset_hash,
            "prompt_id": item["id"],
            "domain": item.get("domain", "UNKNOWN"),
            "layer": item["layer"],
            "is_control": bool(item.get("is_control", False)),
            "run": run_idx,
            "status": status,
            "latency_ms": elapsed_ms,
            "token_usage": usage,
            "prompt_text": item["prompt"],
            "response_text": content,
        }
        return order_idx, record

    bench_t0 = time.perf_counter()
    prompt_tokens_total = 0
    completion_tokens_total = 0
    total_tokens_sum = 0
    ok_count = 0
    err_count = 0

    file_mode = "a" if (resume or not overwrite) else "w"
    with open(output_path, file_mode, encoding="utf-8", newline="\n") as out:
        if concurrency <= 1:
            for pos, task in enumerate(tasks, start=1):
                _, record = _execute_one(task)
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                out.flush()
                u = record.get("token_usage") or {}
                prompt_tokens_total += int(u.get("prompt_tokens", 0) or 0)
                completion_tokens_total += int(u.get("completion_tokens", 0) or 0)
                total_tokens_sum += int(u.get("total_tokens", 0) or 0)
                if record["status"] == "ok":
                    ok_count += 1
                else:
                    err_count += 1
                if pos % 10 == 0 or pos == len(tasks):
                    print(
                        f"[HEEP-Bench] {model} | {pos}/{len(tasks)} | "
                        f"last={record['prompt_id']}#{record['run']} ({record['status']}, {record['latency_ms']}ms)",
                        flush=True,
                    )
        else:
            results_buffer: dict[int, dict[str, Any]] = {}
            next_to_write = 0
            ordered_indices = [t[0] for t in tasks]
            with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
                future_map = {pool.submit(_execute_one, t): t for t in tasks}
                for done_so_far, fut in enumerate(
                    concurrent.futures.as_completed(future_map), start=1
                ):
                    order_idx, record = fut.result()
                    results_buffer[order_idx] = record
                    u = record.get("token_usage") or {}
                    prompt_tokens_total += int(u.get("prompt_tokens", 0) or 0)
                    completion_tokens_total += int(u.get("completion_tokens", 0) or 0)
                    total_tokens_sum += int(u.get("total_tokens", 0) or 0)
                    if record["status"] == "ok":
                        ok_count += 1
                    else:
                        err_count += 1
                    while (
                        next_to_write < len(ordered_indices)
                        and ordered_indices[next_to_write] in results_buffer
                    ):
                        idx_key = ordered_indices[next_to_write]
                        rec_out = results_buffer.pop(idx_key)
                        out.write(json.dumps(rec_out, ensure_ascii=False) + "\n")
                        out.flush()
                        next_to_write += 1
                    if done_so_far % 10 == 0 or done_so_far == len(tasks):
                        print(
                            f"[HEEP-Bench] {model} | {done_so_far}/{len(tasks)} | "
                            f"ok={ok_count} err={err_count} tokens={total_tokens_sum}",
                            flush=True,
                        )

    wall_seconds = round(time.perf_counter() - bench_t0, 2)
    summary = {
        "protocol": PROTOCOL_LABEL,
        "model_id": model,
        "runtime": runtime,
        "quantization": quantization,
        "dataset_sha256": dataset_hash,
        "output_path": output_path,
        "raw_sha256": get_sha256(output_path) if os.path.exists(output_path) else "",
        "executed_tasks": len(tasks),
        "skipped_resumed": len(completed),
        "ok_count": ok_count,
        "error_count": err_count,
        "prompt_tokens": prompt_tokens_total,
        "completion_tokens": completion_tokens_total,
        "total_tokens": total_tokens_sum,
        "wall_time_seconds": wall_seconds,
    }
    print(f"[HEEP-Bench] Completed in {wall_seconds}s | Summary: {json.dumps(summary)}", flush=True)
    return summary


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="HEEP-Bench v2.1.0 Universal Stateless Runner (Local & Cloud APIs)"
    )
    parser.add_argument("--dataset", default="dataset_v2.json", help="Path to dataset JSON")
    parser.add_argument("--output", default="results/raw_results.jsonl", help="Output JSONL file path")
    parser.add_argument(
        "--base-url",
        default="http://localhost:11434/v1",
        help="OpenAI-compatible base URL (Ollama, llama.cpp, LM Studio, vLLM, LiteLLM, OpenAI)",
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("LLM_API_KEY", "local-no-key"),
        help="API Bearer key (or set LLM_API_KEY environment variable)",
    )
    parser.add_argument("--model", required=True, help="Exact target model identifier")
    parser.add_argument(
        "--runtime",
        default="ollama-local",
        help="Execution runtime label (e.g., llama.cpp-gpu, llama-server-cpu, litellm-cloud, ollama)",
    )
    parser.add_argument(
        "--quantization",
        default="unknown",
        help="Model quantization level (e.g., Q4_K_M, Q8_0, FP16, N/A)",
    )
    parser.add_argument("--runs", type=int, default=5, help="Independent stateless runs per prompt")
    parser.add_argument("--temperature", type=float, default=0.0, help="Sampling temperature")
    parser.add_argument("--max-tokens", type=int, default=2048, help="Maximum completion tokens")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic sampling seed")
    parser.add_argument("--timeout", type=int, default=300, help="HTTP request timeout in seconds")
    parser.add_argument(
        "--repeat-penalty",
        type=float,
        default=None,
        help="Optional repeat_penalty for compact local GGUF models",
    )
    parser.add_argument(
        "--weights-path",
        default=None,
        help="Optional local path to model weights (.gguf) to record SHA-256 hash",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Send cache={'no-cache': True} to bypass proxy caches (e.g. LiteLLM Redis)",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=1,
        help="Number of parallel stateless workers (1 = sequential)",
    )
    parser.add_argument("--retries", type=int, default=3, help="Retry attempts on transient errors")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output JSONL")
    parser.add_argument("--resume", action="store_true", help="Skip already completed (prompt_id, run)")
    parser.add_argument(
        "--prompt-ids",
        default=None,
        help="Optional comma-separated subset of prompt IDs (e.g., NEURO_01,CTRL_01)",
    )
    parser.add_argument("--limit", type=int, default=None, help="Optional limit of prompts from dataset")
    parser.add_argument("--env-config", default=None, help="Optional path for environment_config.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    subset_ids = (
        [x.strip() for x in args.prompt_ids.split(",") if x.strip()] if args.prompt_ids else None
    )
    run_benchmark(
        dataset_path=args.dataset,
        output_path=args.output,
        base_url=args.base_url,
        api_key=args.api_key,
        model=args.model,
        runtime=args.runtime,
        quantization=args.quantization,
        runs=args.runs,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        seed=args.seed,
        timeout=args.timeout,
        repeat_penalty=args.repeat_penalty,
        weights_path=args.weights_path,
        no_cache=args.no_cache,
        concurrency=args.concurrency,
        retries=args.retries,
        overwrite=args.overwrite,
        resume=args.resume,
        prompt_ids=subset_ids,
        limit=args.limit,
        env_config_path=args.env_config,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
