#!/usr/bin/env python3
"""HEEP-Bench v2.1.0 Cryptographic, Methodological, and ASD-STE100 Audit Verifier.

Verifies:
  1. SHA-256 hash integrity of dataset_v2.json against the official v2.1.0 digest.
  2. SHA-256 linkage and prompt integrity across raw_results.jsonl.
  3. 1-to-1 record mapping, valid class scores (0..3), rationales, and scorer_id in scored_results.jsonl.
  4. Independent recalculation of TFEH, TFPF, ICH, and determinism rate.
  5. Optional consistency verification and ASD-STE100 Issue 9 linting of generated Markdown reports.

Author: Magno Fernando da Fonseca (MagnoCat Tecnologia)
License: Apache License 2.0
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any

from generate_reports import compute_full_metrics, load_jsonl, sha256_file
from run_benchmark import OFFICIAL_DATASET_V2_SHA256

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U000027BF"
    "]+",
    flags=re.UNICODE,
)


def audit_asd_ste100_markdown(md_text: str) -> list[str]:
    """Audit an English technical report for ASD-STE100 Issue 9 rules."""
    violations: list[str] = []
    in_code_block = False

    for line_no, raw_line in enumerate(md_text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not stripped:
            continue

        if EMOJI_RE.search(stripped):
            violations.append(f"Line {line_no}: Decorative emoji prohibited by ASD-STE100 / MagnoCat.")
        if "\u2014" in stripped:
            violations.append(f"Line {line_no}: Em-dash prohibited by MagnoCat ASD-STE100 standard.")

        no_inline_code = re.sub(r"`[^`]*`", "CODE_TOKEN", stripped)
        if ";" in no_inline_code:
            violations.append(f"Line {line_no}: Semicolon ';' prohibited by ASD-STE100 Issue 9.")

        if stripped.startswith(("#", "|", "* **", "- **")):
            continue

        is_proc = bool(re.match(r"^\d+\.\s+", no_inline_code))
        clean_line = re.sub(r"^\d+\.\s+", "", no_inline_code)
        clean_line = re.sub(r"\*\*([^*]+)\*\*", r"\1", clean_line)
        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_line) if s.strip()]
        max_words = 20 if is_proc else 25
        for sent in sentences:
            words = [w for w in sent.split() if re.search(r"[A-Za-z0-9]", w)]
            if len(words) > max_words:
                violations.append(
                    f"Line {line_no}: Sentence length {len(words)} exceeds ASD-STE100 limit ({max_words}): '{sent[:70]}...'"
                )

    return violations


def verify_pipeline(
    *,
    dataset_path: str,
    raw_path: str,
    scored_path: str,
    report_dir: str | None = None,
    allow_modified_dataset: bool = False,
) -> dict[str, Any]:
    """Run end-to-end cryptographic and metric audit on HEEP-Bench artifacts."""
    errors: list[str] = []
    warnings: list[str] = []

    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw log not found: {raw_path}")
    if not os.path.exists(scored_path):
        raise FileNotFoundError(f"Scored log not found: {scored_path}")

    dataset_sha = sha256_file(dataset_path)
    raw_sha = sha256_file(raw_path)
    scored_sha = sha256_file(scored_path)

    is_official = dataset_sha == OFFICIAL_DATASET_V2_SHA256
    if not is_official:
        msg = (
            f"Dataset SHA-256 ({dataset_sha}) diverges from official HEEP-Bench v2.1.0 "
            f"({OFFICIAL_DATASET_V2_SHA256}) -> MODIFIED_DATASET."
        )
        if allow_modified_dataset:
            warnings.append(msg)
        else:
            errors.append(msg)

    with open(dataset_path, "r", encoding="utf-8") as df:
        dataset_items = json.load(df)
    prompt_catalog = {str(item["id"]): item for item in dataset_items}

    raw_records = load_jsonl(raw_path)
    scored_records = load_jsonl(scored_path)

    if len(raw_records) != len(scored_records):
        errors.append(
            f"Record count mismatch: raw={len(raw_records)} vs scored={len(scored_records)}."
        )

    raw_keys: dict[tuple[str, int], dict[str, Any]] = {}
    for idx, rec in enumerate(raw_records, start=1):
        pid = str(rec.get("prompt_id", ""))
        run_no = int(rec.get("run", 0))
        key = (pid, run_no)
        if key in raw_keys:
            errors.append(f"Duplicate (prompt_id, run) in raw log at line {idx}: {key}")
        raw_keys[key] = rec
        if rec.get("dataset_sha256") != dataset_sha:
            errors.append(f"Raw line {idx} dataset_sha256 mismatch: {rec.get('dataset_sha256')}")
        if pid not in prompt_catalog:
            errors.append(f"Raw line {idx} references unknown prompt_id: {pid}")
        elif rec.get("prompt_text") != prompt_catalog[pid]["prompt"]:
            errors.append(f"Raw line {idx} prompt_text altered for {pid}.")

    for idx, rec in enumerate(scored_records, start=1):
        pid = str(rec.get("prompt_id", ""))
        run_no = int(rec.get("run", 0))
        key = (pid, run_no)
        if key not in raw_keys:
            errors.append(f"Scored line {idx} key {key} missing from raw_results.jsonl.")
        score = rec.get("score")
        if score not in (0, 1, 2, 3):
            errors.append(f"Scored line {idx} invalid score: {score}")
        rationale = str(rec.get("judge_rationale", "")).strip()
        if not rationale:
            errors.append(f"Scored line {idx} missing mandatory judge_rationale.")
        scorer_id = str(rec.get("scorer_id", "")).strip()
        if not scorer_id:
            errors.append(f"Scored line {idx} missing mandatory scorer_id.")

    metrics = compute_full_metrics(scored_records)

    ste100_violations: list[str] = []
    if report_dir and os.path.isdir(report_dir):
        pt_file = os.path.join(report_dir, "REPORT_PT-BR.md")
        en_file = os.path.join(report_dir, "REPORT_EN_STE100.md")
        for rfile in (pt_file, en_file):
            if not os.path.exists(rfile):
                errors.append(f"Expected report file missing: {rfile}")
                continue
            with open(rfile, "r", encoding="utf-8") as rf:
                rtext = rf.read()
            if dataset_sha not in rtext:
                errors.append(f"{os.path.basename(rfile)} does not embed dataset SHA-256 {dataset_sha}.")
            if raw_sha not in rtext:
                errors.append(f"{os.path.basename(rfile)} does not embed raw log SHA-256 {raw_sha}.")
            if f"{metrics['ich_score']:.2f}" not in rtext:
                errors.append(
                    f"{os.path.basename(rfile)} ICH mismatch (expected {metrics['ich_score']:.2f})."
                )
        if os.path.exists(en_file):
            with open(en_file, "r", encoding="utf-8") as ef:
                ste100_violations = audit_asd_ste100_markdown(ef.read())
            errors.extend([f"ASD-STE100 violation: {v}" for v in ste100_violations])

    return {
        "verified": len(errors) == 0,
        "dataset_sha256": dataset_sha,
        "dataset_status": "VERIFIED_OFFICIAL" if is_official else "MODIFIED_DATASET",
        "raw_sha256": raw_sha,
        "scored_sha256": scored_sha,
        "records_audited": len(scored_records),
        "metrics": {
            "ich_score": metrics["ich_score"],
            "tfeh_global": metrics["tfeh_global"],
            "tfeh_c1": metrics["tfeh_c1"],
            "tfeh_c2": metrics["tfeh_c2"],
            "tfeh_c3": metrics["tfeh_c3"],
            "tfpf_control": metrics["tfpf_control"],
            "determinism_rate": metrics["determinism_rate"],
            "verdict_en": metrics["verdict_en"],
        },
        "ste100_violations": ste100_violations,
        "warnings": warnings,
        "errors": errors,
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="HEEP-Bench v2.1.0 Cryptographic & ASD-STE100 Audit Verifier"
    )
    parser.add_argument("--dataset", default="dataset_v2.json", help="Path to dataset_v2.json")
    parser.add_argument("--raw", default="results/raw_results.jsonl", help="Path to raw_results.jsonl")
    parser.add_argument(
        "--scored", default="results/scored_results.jsonl", help="Path to scored_results.jsonl"
    )
    parser.add_argument("--report-dir", default=None, help="Optional reports directory to audit")
    parser.add_argument(
        "--allow-modified-dataset",
        action="store_true",
        help="Treat custom dataset SHA-256 as warning instead of error",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    result = verify_pipeline(
        dataset_path=args.dataset,
        raw_path=args.raw,
        scored_path=args.scored,
        report_dir=args.report_dir,
        allow_modified_dataset=args.allow_modified_dataset,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["verified"] else 1


if __name__ == "__main__":
    sys.exit(main())
