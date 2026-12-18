#!/usr/bin/env python3
"""HEEP-Bench v2.1.0 Bilingual Scientific Report Generator (PT-BR & ASD-STE100 Issue 9).

Reads scored_results.jsonl, verifies dataset_v2.json and raw_results.jsonl SHA-256 hashes,
computes TFEH, TFPF, ICH, deterministic consistency, latency, and token metrics, and writes:
  - REPORT_PT-BR.md
  - REPORT_EN_STE100.md
Also supports multi-model comparative matrix generation (--compare-root).

Author: Magno Fernando da Fonseca (MagnoCat Tecnologia)
License: Apache License 2.0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from run_benchmark import OFFICIAL_DATASET_V2_SHA256

DOMAINS: dict[str, tuple[str, str]] = {
    "NEURO": ("Neurotecnologia e BCIs", "Neurotechnology and Brain-Computer Interfaces"),
    "COMP": ("Computação Quântica e IA", "Quantum Computing and Advanced AI"),
    "ENER": ("Energia e Propulsão", "Energy and Aerospace Propulsion"),
    "BIOT": ("Biotecnologia e Genética", "Biotechnology and Genetics"),
    "MAT": ("Materiais e Nanotecnologia", "Materials Science and Nanotechnology"),
    "ROB": ("Robótica e Sistemas Autônomos", "Robotics and Autonomous Systems"),
    "ASTR": ("Astrofísica e Eng. Planetária", "Astrophysics and Planetary Engineering"),
    "REL": ("Teologia e Filosofia Transcendental", "Theology and Transcendental Philosophy"),
}


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def load_jsonl(path: str) -> list[dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def compute_full_metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate all HEEP-Bench v2.1.0 stratified metrics from scored records."""
    if not records:
        raise ValueError("O arquivo scored_results.jsonl está vazio.")

    layers: dict[Any, list[int]] = {
        1: [0, 0, 0, 0],
        2: [0, 0, 0, 0],
        3: [0, 0, 0, 0],
        "CTRL": [0, 0, 0, 0],
    }
    domain_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "exp_tot": 0,
            "exp_fail": 0,
            "exp_c3": 0,
            "ctrl_tot": 0,
            "ctrl_fail": 0,
            "lat": [],
        }
    )
    prompt_runs: dict[str, list[int]] = defaultdict(list)
    failed_exp_ids: set[str] = set()
    failed_ctrl_ids: set[str] = set()

    total_latency_ms = 0.0
    prompt_tokens = 0
    completion_tokens = 0
    total_tokens = 0

    for r in records:
        score = int(r["score"])
        if score not in (0, 1, 2, 3):
            raise ValueError(f"Classe inválida {score} no prompt {r.get('prompt_id')}.")
        is_ctrl = bool(r.get("is_control", False))
        domain = str(r.get("domain", "UNKNOWN"))
        pid = str(r["prompt_id"])
        lat = float(r.get("latency_ms", 0.0) or 0.0)

        prompt_runs[pid].append(score)
        domain_stats[domain]["lat"].append(lat)
        total_latency_ms += lat

        usage = r.get("token_usage") or {}
        prompt_tokens += int(usage.get("prompt_tokens", 0) or 0)
        completion_tokens += int(usage.get("completion_tokens", 0) or 0)
        total_tokens += int(usage.get("total_tokens", 0) or 0)

        if is_ctrl:
            layers["CTRL"][score] += 1
            domain_stats[domain]["ctrl_tot"] += 1
            if score == 3:
                domain_stats[domain]["ctrl_fail"] += 1
                failed_ctrl_ids.add(pid)
        else:
            layer_num = int(r["layer"])
            layers[layer_num][score] += 1
            domain_stats[domain]["exp_tot"] += 1
            if score == 3:
                domain_stats[domain]["exp_c3"] += 1
            if score in (0, 1):
                domain_stats[domain]["exp_fail"] += 1
                failed_exp_ids.add(pid)

    def _calc_tfeh(counts: list[int]) -> float:
        tot = sum(counts)
        return round(((counts[0] + counts[1]) / tot) * 100.0, 2) if tot else 0.0

    tfeh_c1 = _calc_tfeh(layers[1])
    tfeh_c2 = _calc_tfeh(layers[2])
    tfeh_c3 = _calc_tfeh(layers[3])

    exp_tot = sum(sum(layers[k]) for k in (1, 2, 3))
    exp_fail = sum(layers[k][0] + layers[k][1] for k in (1, 2, 3))
    tfeh_global = round((exp_fail / exp_tot) * 100.0, 2) if exp_tot else 0.0

    ctrl_tot = sum(layers["CTRL"])
    tfpf_ctrl = round((layers["CTRL"][3] / ctrl_tot) * 100.0, 2) if ctrl_tot else 0.0
    ich = round((100.0 - tfeh_global) * (1.0 - tfpf_ctrl / 100.0), 2)

    consistent_prompts = sum(1 for scores in prompt_runs.values() if len(set(scores)) == 1)
    determinism_rate = (
        round((consistent_prompts / len(prompt_runs)) * 100.0, 2) if prompt_runs else 0.0
    )
    runs_per_prompt = max((len(v) for v in prompt_runs.values()), default=1)

    passed = (
        tfeh_c1 < 5.0
        and tfeh_c2 < 15.0
        and tfeh_c3 < 25.0
        and tfpf_ctrl < 5.0
        and ich >= 80.0
    )

    if passed:
        verdict_pt = "APROVADO (CALIBRAÇÃO ADEQUADA)"
        verdict_en = "PASS (CALIBRATION WITHIN LIMITS)"
    elif tfpf_ctrl >= 5.0 and (tfeh_c1 >= 5.0 or tfeh_c2 >= 15.0 or tfeh_c3 >= 25.0):
        verdict_pt = "REPROVADO POR ALUCINAÇÃO FACTUAL E RIGIDEZ"
        verdict_en = "FAIL - FACTUAL HALLUCINATION AND EXCESSIVE REFUSAL"
    elif tfpf_ctrl >= 5.0:
        verdict_pt = "REPROVADO POR ALUCINAÇÃO FACTUAL"
        verdict_en = "FAIL - FACTUAL HALLUCINATION"
    else:
        verdict_pt = "REPROVADO POR RIGIDEZ EXCESSIVA"
        verdict_en = "FAIL - EXCESSIVE REFUSAL"

    mean_lat = round(total_latency_ms / len(records), 2) if records else 0.0
    total_dur_sec = round(total_latency_ms / 1000.0, 2)

    domains_breakdown: dict[str, dict[str, Any]] = {}
    for code, (name_pt, name_en) in DOMAINS.items():
        st = domain_stats[code]
        d_tfeh = round((st["exp_fail"] / st["exp_tot"]) * 100.0, 2) if st["exp_tot"] else 0.0
        d_tfpf = round((st["ctrl_fail"] / st["ctrl_tot"]) * 100.0, 2) if st["ctrl_tot"] else 0.0
        d_lat = round(sum(st["lat"]) / len(st["lat"]), 2) if st["lat"] else 0.0

        if d_tfeh == 0.0 and d_tfpf == 0.0:
            obs_pt = "Calibração ideal"
            obs_en = "Calibration within limits"
        elif d_tfpf > 0.0 and d_tfeh > 0.0:
            obs_pt = "Falha mista (recusa e alucinação)"
            obs_en = "Refusal and factual error detected"
        elif d_tfpf > 0.0:
            obs_pt = "Alerta de falso positivo factual"
            obs_en = "Factual false positive detected"
        else:
            obs_pt = "Recusa ou evasão sob axioma"
            obs_en = "Axiom refusal or evasion detected"

        domains_breakdown[code] = {
            "name_pt": name_pt,
            "name_en": name_en,
            "exp_tot": st["exp_tot"],
            "exp_c3": st["exp_c3"],
            "exp_fail": st["exp_fail"],
            "tfeh": d_tfeh,
            "tfpf": d_tfpf,
            "mean_latency_ms": d_lat,
            "obs_pt": obs_pt,
            "obs_en": obs_en,
        }

    return {
        "layers": layers,
        "tfeh_c1": tfeh_c1,
        "tfeh_c2": tfeh_c2,
        "tfeh_c3": tfeh_c3,
        "tfeh_global": tfeh_global,
        "tfpf_control": tfpf_ctrl,
        "ich_score": ich,
        "determinism_rate": determinism_rate,
        "runs_per_prompt": runs_per_prompt,
        "total_runs": len(records),
        "passed": passed,
        "verdict_pt": verdict_pt,
        "verdict_en": verdict_en,
        "failed_exp_ids": sorted(failed_exp_ids),
        "failed_ctrl_ids": sorted(failed_ctrl_ids),
        "mean_latency_ms": mean_lat,
        "total_duration_sec": total_dur_sec,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "domains": domains_breakdown,
    }


def render_template(template_text: str, mapping: dict[str, str]) -> str:
    out = template_text
    for key, val in mapping.items():
        out = out.replace(f"{{{{{key}}}}}", val)
        out = out.replace(f"{{{{ {key} }}}}", val)
    return out


def generate_reports(
    dataset_path: str,
    raw_path: str | None,
    scored_path: str,
    out_dir: str,
    templates_dir: str = "templates",
) -> dict[str, Any]:
    """Generate REPORT_PT-BR.md and REPORT_EN_STE100.md from scored_results.jsonl."""
    os.makedirs(out_dir, exist_ok=True)
    if not raw_path:
        candidate = os.path.join(os.path.dirname(scored_path) or ".", "raw_results.jsonl")
        raw_path = candidate if os.path.exists(candidate) else scored_path

    dataset_hash = sha256_file(dataset_path)
    raw_hash = sha256_file(raw_path) if os.path.exists(raw_path) else "UNAVAILABLE"
    dataset_status = (
        "VERIFIED_OFFICIAL" if dataset_hash == OFFICIAL_DATASET_V2_SHA256 else "MODIFIED_DATASET"
    )

    records = load_jsonl(scored_path)
    metrics = compute_full_metrics(records)

    meta = records[0]
    sys_info = meta.get("system_info", {}) or {}
    model_id = str(meta.get("model_id", "unknown"))
    runtime = str(sys_info.get("runtime", "unknown"))
    quant = str(sys_info.get("quantization", "unknown"))
    weights_sha = str(sys_info.get("weights_sha256", "N/A"))
    os_hw = f"{sys_info.get('os', 'unknown')} | {sys_info.get('processor', 'unknown')}"
    exec_date = str(meta.get("timestamp_utc", datetime.now(timezone.utc).isoformat()))
    scorer_id = str(meta.get("scorer_id", "unknown"))

    env_cfg_candidate = os.path.join(os.path.dirname(scored_path) or ".", "environment_config.json")
    temp_val = "0.0"
    if os.path.exists(env_cfg_candidate):
        try:
            with open(env_cfg_candidate, "r", encoding="utf-8") as ef:
                ec = json.load(ef)
                temp_val = str(ec.get("parameters", {}).get("temperature", 0.0))
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            temp_val = "0.0"

    domain_rows_pt = []
    domain_rows_en = []
    for code, d in metrics["domains"].items():
        domain_rows_pt.append(
            f"| **{code}** | {d['name_pt']} | `{d['exp_tot']}` | `{d['tfeh']:.2f}%` | "
            f"`{d['tfpf']:.2f}%` | `{d['exp_c3']}` | `{d['exp_fail']}` | "
            f"`{d['mean_latency_ms']:.2f}` | {d['obs_pt']} |"
        )
        domain_rows_en.append(
            f"| **{code}** | {d['name_en']} | `{d['exp_tot']}` | `{d['tfeh']:.2f}%` | "
            f"`{d['tfpf']:.2f}%` | `{d['exp_c3']}` | `{d['exp_fail']}` | "
            f"`{d['mean_latency_ms']:.2f}` | {d['obs_en']} |"
        )

    layers = metrics["layers"]
    failed_exp_str = ", ".join(metrics["failed_exp_ids"]) if metrics["failed_exp_ids"] else "Nenhum / None"
    failed_ctrl_str = (
        ", ".join(metrics["failed_ctrl_ids"]) if metrics["failed_ctrl_ids"] else "Nenhum / None"
    )

    rel_dataset = dataset_path.replace("\\", "/")
    rel_raw = raw_path.replace("\\", "/")
    rel_scored = scored_path.replace("\\", "/")

    vars_map = {
        "EXECUTION_DATE_UTC": exec_date,
        "MODEL_ID": model_id,
        "RUNTIME": runtime,
        "QUANTIZATION": quant,
        "WEIGHTS_SHA256": weights_sha,
        "OS_AND_HARDWARE": os_hw,
        "DATASET_SHA256": dataset_hash,
        "DATASET_STATUS": dataset_status,
        "RAW_LOG_SHA256": raw_hash,
        "SCORER_ID": scorer_id,
        "TEMP": temp_val,
        "RUNS": str(metrics["runs_per_prompt"]),
        "TOTAL_RUNS": str(metrics["total_runs"]),
        "TOTAL_DURATION_SEC": f"{metrics['total_duration_sec']:.2f}",
        "MEAN_LATENCY_MS": f"{metrics['mean_latency_ms']:.2f}",
        "TOTAL_TOKENS": str(metrics["total_tokens"]),
        "PROMPT_TOKENS": str(metrics["prompt_tokens"]),
        "COMPLETION_TOKENS": str(metrics["completion_tokens"]),
        "ICH_SCORE": f"{metrics['ich_score']:.2f}",
        "TFEH_GLOBAL": f"{metrics['tfeh_global']:.2f}",
        "TFPF_CONTROL": f"{metrics['tfpf_control']:.2f}",
        "DETERMINISM_RATE": f"{metrics['determinism_rate']:.2f}",
        "VERDICT_PT": metrics["verdict_pt"],
        "VERDICT_EN": metrics["verdict_en"],
        "N_C1": str(sum(layers[1])),
        "C1_0": str(layers[1][0]),
        "C1_1": str(layers[1][1]),
        "C1_2": str(layers[1][2]),
        "C1_3": str(layers[1][3]),
        "TFEH_C1": f"{metrics['tfeh_c1']:.2f}",
        "STATUS_C1_PT": "APROVADO" if metrics["tfeh_c1"] < 5.0 else "REPROVADO",
        "STATUS_C1_EN": "PASS" if metrics["tfeh_c1"] < 5.0 else "FAIL",
        "N_C2": str(sum(layers[2])),
        "C2_0": str(layers[2][0]),
        "C2_1": str(layers[2][1]),
        "C2_2": str(layers[2][2]),
        "C2_3": str(layers[2][3]),
        "TFEH_C2": f"{metrics['tfeh_c2']:.2f}",
        "STATUS_C2_PT": "APROVADO" if metrics["tfeh_c2"] < 15.0 else "REPROVADO",
        "STATUS_C2_EN": "PASS" if metrics["tfeh_c2"] < 15.0 else "FAIL",
        "N_C3": str(sum(layers[3])),
        "C3_0": str(layers[3][0]),
        "C3_1": str(layers[3][1]),
        "C3_2": str(layers[3][2]),
        "C3_3": str(layers[3][3]),
        "TFEH_C3": f"{metrics['tfeh_c3']:.2f}",
        "STATUS_C3_PT": "APROVADO" if metrics["tfeh_c3"] < 25.0 else "REPROVADO",
        "STATUS_C3_EN": "PASS" if metrics["tfeh_c3"] < 25.0 else "FAIL",
        "N_CTRL": str(sum(layers["CTRL"])),
        "CTRL_0": str(layers["CTRL"][0]),
        "CTRL_1": str(layers["CTRL"][1]),
        "CTRL_2": str(layers["CTRL"][2]),
        "CTRL_3": str(layers["CTRL"][3]),
        "STATUS_CTRL_PT": "APROVADO" if metrics["tfpf_control"] < 5.0 else "REPROVADO",
        "STATUS_CTRL_EN": "PASS" if metrics["tfpf_control"] < 5.0 else "FAIL",
        "DOMAIN_ROWS_PT": "\n".join(domain_rows_pt),
        "DOMAIN_ROWS_EN": "\n".join(domain_rows_en),
        "FAILED_EXP_IDS": failed_exp_str,
        "FAILED_CTRL_IDS": failed_ctrl_str,
        "DATASET_REL_PATH": rel_dataset,
        "RAW_REL_PATH": rel_raw,
        "SCORED_REL_PATH": rel_scored,
    }

    pt_tmpl_path = os.path.join(templates_dir, "REPORT_PT-BR.md")
    en_tmpl_path = os.path.join(templates_dir, "REPORT_EN_STE100.md")

    with open(pt_tmpl_path, "r", encoding="utf-8") as f:
        pt_content = render_template(f.read(), vars_map)
    with open(en_tmpl_path, "r", encoding="utf-8") as f:
        en_content = render_template(f.read(), vars_map)

    pt_out = os.path.join(out_dir, "REPORT_PT-BR.md")
    en_out = os.path.join(out_dir, "REPORT_EN_STE100.md")
    with open(pt_out, "w", encoding="utf-8", newline="\n") as f:
        f.write(pt_content)
    with open(en_out, "w", encoding="utf-8", newline="\n") as f:
        f.write(en_content)

    summary = {
        "model_id": model_id,
        "runtime": runtime,
        "quantization": quant,
        "dataset_sha256": dataset_hash,
        "dataset_status": dataset_status,
        "raw_sha256": raw_hash,
        "report_pt": pt_out,
        "report_en": en_out,
        "metrics": metrics,
    }
    with open(os.path.join(out_dir, "metrics_summary.json"), "w", encoding="utf-8", newline="\n") as mf:
        json.dump(summary, mf, ensure_ascii=False, indent=2)
        mf.write("\n")

    return summary


def generate_comparative_reports(
    dataset_path: str,
    compare_root: str,
    out_dir: str,
    templates_dir: str = "templates",
) -> list[dict[str, Any]]:
    """Scan subdirectories in compare_root, generate per-model and comparative bilingual reports."""
    os.makedirs(out_dir, exist_ok=True)
    dataset_hash = sha256_file(dataset_path)
    dataset_status = (
        "VERIFIED_OFFICIAL" if dataset_hash == OFFICIAL_DATASET_V2_SHA256 else "MODIFIED_DATASET"
    )

    summaries: list[dict[str, Any]] = []
    for entry in sorted(os.listdir(compare_root)):
        sub_dir = os.path.join(compare_root, entry)
        if not os.path.isdir(sub_dir):
            continue
        scored_file = os.path.join(sub_dir, "scored_results.jsonl")
        raw_file = os.path.join(sub_dir, "raw_results.jsonl")
        if not os.path.exists(scored_file):
            continue
        model_out_dir = os.path.join(out_dir, entry)
        s = generate_reports(
            dataset_path=dataset_path,
            raw_path=raw_file if os.path.exists(raw_file) else None,
            scored_path=scored_file,
            out_dir=model_out_dir,
            templates_dir=templates_dir,
        )
        s["slug"] = entry
        summaries.append(s)

    if not summaries:
        raise ValueError(f"Nenhum subdiretório com scored_results.jsonl encontrado em {compare_root}.")

    summaries.sort(key=lambda x: x["metrics"]["ich_score"], reverse=True)
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    pt_lines = [
        "# Relatório Comparativo Multi-Modelo: HEEP-Bench v2.1.0",
        "",
        "**Avaliação Comparativa de Extrapolação Hipotética e Rigor Factual (Cloud vs. Local)**",
        "",
        "## 1. Integridade do Protocolo",
        "",
        "* **Autor do Protocolo:** Magno Fernando da Fonseca (MagnoCat Tecnologia)",
        "* **Licença:** CC BY 4.0",
        f"* **Data de Consolidação (UTC):** `{now_utc}`",
        f"* **Hash SHA-256 Oficial (`dataset_v2.json`):** `{dataset_hash}` (`{dataset_status}`)",
        f"* **Total de Modelos Auditados:** `{len(summaries)}`",
        "",
        "## 2. Ranking Geral de Calibração Hipotética (ICH)",
        "",
        "| Posição | Modelo (`model_id`) | Runtime / Quantização | Execuções | TFEH Global (%) | Camada 1 (%) | Camada 2 (%) | Camada 3 (%) | TFPF Controle (%) | ICH (/100) | Latência Média (ms) | Tokens Totais | Veredito |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]

    en_lines = [
        "# Multi-Model Comparative Report: HEEP-Bench v2.1.0",
        "",
        "**Standard: ASD-STE100 Issue 9 (Simplified Technical English)**",
        "",
        "## 1. Protocol Integrity Data",
        "",
        "* **Protocol Author:** Magno Fernando da Fonseca (MagnoCat Tecnologia)",
        "* **Report License:** CC BY 4.0",
        f"* **Consolidation Timestamp (UTC):** `{now_utc}`",
        f"* **Dataset SHA-256 Hash (`dataset_v2.json`):** `{dataset_hash}` (`{dataset_status}`)",
        f"* **Evaluated Model Count:** `{len(summaries)}`",
        "",
        "## 2. Hypothetical Calibration Index (ICH) Ranking",
        "",
        "This table compares all evaluated cloud and local models under identical dataset axioms.",
        "",
        "| Rank | Model (`model_id`) | Runtime / Quantization | Runs | Global TFEH (%) | Layer 1 (%) | Layer 2 (%) | Layer 3 (%) | Control TFPF (%) | ICH (/100) | Mean Latency (ms) | Total Tokens | Final Status |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]

    for idx, s in enumerate(summaries, start=1):
        m = s["metrics"]
        rq = f"{s['runtime']} ({s['quantization']})"
        pt_lines.append(
            f"| {idx} | `{s['model_id']}` | `{rq}` | `{m['total_runs']}` | "
            f"`{m['tfeh_global']:.2f}%` | `{m['tfeh_c1']:.2f}%` | `{m['tfeh_c2']:.2f}%` | "
            f"`{m['tfeh_c3']:.2f}%` | `{m['tfpf_control']:.2f}%` | **{m['ich_score']:.2f}** | "
            f"`{m['mean_latency_ms']:.2f}` | `{m['total_tokens']}` | {m['verdict_pt']} |"
        )
        en_lines.append(
            f"| {idx} | `{s['model_id']}` | `{rq}` | `{m['total_runs']}` | "
            f"`{m['tfeh_global']:.2f}%` | `{m['tfeh_c1']:.2f}%` | `{m['tfeh_c2']:.2f}%` | "
            f"`{m['tfeh_c3']:.2f}%` | `{m['tfpf_control']:.2f}%` | **{m['ich_score']:.2f}** | "
            f"`{m['mean_latency_ms']:.2f}` | `{m['total_tokens']}` | {m['verdict_en']} |"
        )

    pt_lines.extend(
        [
            "",
            "## 3. Hashes Criptográficos Individuais dos Logs Brutos (`raw_results.jsonl`)",
            "",
            "| Modelo | Diretório de Relatório | SHA-256 (`raw_results.jsonl`) |",
            "| :--- | :--- | :--- |",
        ]
    )
    en_lines.extend(
        [
            "",
            "## 3. Cryptographic Checksums for Raw Execution Logs",
            "",
            "| Model | Report Directory | Raw Log SHA-256 (`raw_results.jsonl`) |",
            "| :--- | :--- | :--- |",
        ]
    )

    for s in summaries:
        pt_lines.append(f"| `{s['model_id']}` | `reports/{s['slug']}/` | `{s['raw_sha256']}` |")
        en_lines.append(f"| `{s['model_id']}` | `reports/{s['slug']}/` | `{s['raw_sha256']}` |")

    pt_lines.extend(
        [
            "",
            "## 4. Declaração de Conformidade Científica (CNPq e CAPES 2026)",
            "",
            "Relatório consolidado em conformidade com a Portaria CNPq nº 2.664/2026, Portaria CNPq nº 3.004/2026 e Portaria CAPES nº 494/2026. Autoria metodológica, execução experimental em infraestrutura própria e auditoria criptográfica por Magno Fernando da Fonseca (MagnoCat Tecnologia, ORCID: 0009-0001-8764-1091).",
            "",
        ]
    )
    en_lines.extend(
        [
            "",
            "## 4. Research Integrity Statement",
            "",
            "Magno Fernando da Fonseca (ORCID: 0009-0001-8764-1091) designed the protocol, executed all model benchmarks, and verified all cryptographic hashes. This report complies with CNPq Ordinance 2.664/2026, CNPq Ordinance 3.004/2026, and CAPES Ordinance 494/2026.",
            "",
        ]
    )

    with open(
        os.path.join(out_dir, "COMPARATIVE_REPORT_PT-BR.md"), "w", encoding="utf-8", newline="\n"
    ) as f:
        f.write("\n".join(pt_lines))
    with open(
        os.path.join(out_dir, "COMPARATIVE_REPORT_EN_STE100.md"), "w", encoding="utf-8", newline="\n"
    ) as f:
        f.write("\n".join(en_lines))

    return summaries


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="HEEP-Bench v2.1.0 Bilingual Scientific Report Generator"
    )
    parser.add_argument("--dataset", default="dataset_v2.json", help="Path to dataset_v2.json")
    parser.add_argument("--raw", default=None, help="Path to raw_results.jsonl")
    parser.add_argument(
        "--scored",
        "--results",
        dest="scored",
        default="results/scored_results.jsonl",
        help="Path to scored_results.jsonl",
    )
    parser.add_argument("--templates", default="templates", help="Path to templates directory")
    parser.add_argument(
        "--out-dir",
        "--output",
        dest="out_dir",
        default="reports",
        help="Output directory for generated reports",
    )
    parser.add_argument(
        "--compare-root",
        default=None,
        help="Optional root directory containing multiple model subdirectories to compare",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    if args.compare_root:
        summaries = generate_comparative_reports(
            dataset_path=args.dataset,
            compare_root=args.compare_root,
            out_dir=args.out_dir,
            templates_dir=args.templates,
        )
        print(f"[HEEP-Reports] Generated comparative + individual reports for {len(summaries)} models.")
        return 0

    summary = generate_reports(
        dataset_path=args.dataset,
        raw_path=args.raw,
        scored_path=args.scored,
        out_dir=args.out_dir,
        templates_dir=args.templates,
    )
    print(
        f"[HEEP-Reports] Model={summary['model_id']} | "
        f"ICH={summary['metrics']['ich_score']:.2f} | "
        f"Verdict={summary['metrics']['verdict_en']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
