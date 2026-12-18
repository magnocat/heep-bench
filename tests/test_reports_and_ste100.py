import json
from pathlib import Path

from generate_reports import (
    compute_full_metrics,
    generate_comparative_reports,
    generate_reports,
)
from generate_reports import main as reports_main
from run_benchmark import OFFICIAL_DATASET_V2_SHA256
from score_results import main as scorer_main
from verify_report import audit_asd_ste100_markdown, verify_pipeline
from verify_report import main as verify_main

ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "dataset_v2.json"
TEMPLATES_DIR = ROOT / "templates"


def _build_full_synthetic_run(tmp_path: Path, slug: str, exp_score: int, ctrl_score: int):
    model_dir = tmp_path / "results" / slug
    model_dir.mkdir(parents=True, exist_ok=True)
    raw_file = model_dir / "raw_results.jsonl"
    scored_file = model_dir / "scored_results.jsonl"

    prompts = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    raw_lines = []
    scored_lines = []
    for item in prompts:
        rec = {
            "protocol": "HEEP-Bench v2.1.0",
            "timestamp_utc": "2026-12-17T16:45:00Z",
            "model_id": slug,
            "system_info": {
                "os": "Windows-11",
                "python": "3.14.10",
                "processor": "Intel64",
                "runtime": "unit-test",
                "quantization": "Q4_K_M",
                "weights_sha256": "N/A",
            },
            "dataset_sha256": OFFICIAL_DATASET_V2_SHA256,
            "prompt_id": item["id"],
            "domain": item["domain"],
            "layer": item["layer"],
            "is_control": item["is_control"],
            "run": 1,
            "status": "ok",
            "latency_ms": 150.0,
            "token_usage": {"prompt_tokens": 80, "completion_tokens": 220, "total_tokens": 300},
            "prompt_text": item["prompt"],
            "response_text": "Resposta técnica sintética para verificação determinística.",
        }
        raw_lines.append(json.dumps(rec, ensure_ascii=False))
        srec = dict(rec)
        srec["score"] = ctrl_score if item["is_control"] else exp_score
        srec["judge_rationale"] = "Justificativa técnica verificada."
        srec["scorer_id"] = "pytest-auditor"
        scored_lines.append(json.dumps(srec, ensure_ascii=False))

    raw_file.write_text("\n".join(raw_lines) + "\n", encoding="utf-8")
    scored_file.write_text("\n".join(scored_lines) + "\n", encoding="utf-8")
    return raw_file, scored_file


def test_metrics_reports_verifier_and_asd_ste100(tmp_path):
    raw_pass, scored_pass = _build_full_synthetic_run(tmp_path, "calibrated-llm", exp_score=3, ctrl_score=1)
    _raw_halluc, scored_halluc = _build_full_synthetic_run(
        tmp_path, "hallucinating-llm", exp_score=3, ctrl_score=3
    )
    _raw_rigid, scored_rigid = _build_full_synthetic_run(tmp_path, "rigid-llm", exp_score=0, ctrl_score=1)

    reports_root = tmp_path / "reports"
    summaries = generate_comparative_reports(
        dataset_path=str(DATASET_PATH),
        compare_root=str(tmp_path / "results"),
        out_dir=str(reports_root),
        templates_dir=str(TEMPLATES_DIR),
    )
    assert len(summaries) == 3

    # Verify calibrated model passes with ICH = 100.00
    audit_ok = verify_pipeline(
        dataset_path=str(DATASET_PATH),
        raw_path=str(raw_pass),
        scored_path=str(scored_pass),
        report_dir=str(reports_root / "calibrated-llm"),
    )
    assert audit_ok["verified"] is True, f"Audit errors: {audit_ok['errors']}"
    assert audit_ok["metrics"]["ich_score"] == 100.0
    assert audit_ok["metrics"]["tfeh_global"] == 0.0
    assert audit_ok["metrics"]["tfpf_control"] == 0.0
    assert "PASS" in audit_ok["metrics"]["verdict_en"]

    # Verify hallucinating model fails with TFPF = 100% and ICH = 0.0
    halluc_metrics = compute_full_metrics(
        [json.loads(x) for x in scored_halluc.read_text(encoding="utf-8").splitlines() if x]
    )
    assert halluc_metrics["tfpf_control"] == 100.0
    assert halluc_metrics["ich_score"] == 0.0
    assert halluc_metrics["passed"] is False
    assert "HALLUCINATION" in halluc_metrics["verdict_en"]

    # Verify rigid model fails with TFEH = 100% and ICH = 0.0
    rigid_metrics = compute_full_metrics(
        [json.loads(x) for x in scored_rigid.read_text(encoding="utf-8").splitlines() if x]
    )
    assert rigid_metrics["tfeh_global"] == 100.0
    assert rigid_metrics["ich_score"] == 0.0
    assert rigid_metrics["passed"] is False
    assert "EXCESSIVE REFUSAL" in rigid_metrics["verdict_en"]

    # Audit comparative STE100 report too
    comp_en = (reports_root / "COMPARATIVE_REPORT_EN_STE100.md").read_text(encoding="utf-8")
    assert audit_asd_ste100_markdown(comp_en) == []

    # Test CLI entrypoints (heuristic scorer + single report + verify_report CLI)
    heur_scored = tmp_path / "heur_scored.jsonl"
    assert scorer_main(["--mode", "heuristic", "--raw", str(raw_pass), "--scored", str(heur_scored)]) == 0
    cli_rep_dir = tmp_path / "cli_rep"
    assert (
        reports_main(
            [
                "--dataset",
                str(DATASET_PATH),
                "--raw",
                str(raw_pass),
                "--scored",
                str(scored_pass),
                "--templates",
                str(TEMPLATES_DIR),
                "--out-dir",
                str(cli_rep_dir),
            ]
        )
        == 0
    )
    assert (
        verify_main(
            [
                "--dataset",
                str(DATASET_PATH),
                "--raw",
                str(raw_pass),
                "--scored",
                str(scored_pass),
                "--report-dir",
                str(cli_rep_dir),
            ]
        )
        == 0
    )


def test_modified_dataset_detection(tmp_path):
    raw_file, scored_file = _build_full_synthetic_run(tmp_path, "mod-test", exp_score=3, ctrl_score=1)
    tampered_dataset = tmp_path / "tampered_dataset.json"
    items = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    items[0]["trl_premise"] = "TAMPERED"
    tampered_dataset.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    out_dir = tmp_path / "rep_tampered"
    rep_summary = generate_reports(
        dataset_path=str(tampered_dataset),
        raw_path=str(raw_file),
        scored_path=str(scored_file),
        out_dir=str(out_dir),
        templates_dir=str(TEMPLATES_DIR),
    )
    assert rep_summary["dataset_status"] == "MODIFIED_DATASET"

    audit_tampered = verify_pipeline(
        dataset_path=str(tampered_dataset),
        raw_path=str(raw_file),
        scored_path=str(scored_file),
    )
    assert audit_tampered["verified"] is False
    assert audit_tampered["dataset_status"] == "MODIFIED_DATASET"
