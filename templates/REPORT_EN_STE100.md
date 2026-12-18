# Technical Evaluation Report: HEEP-Bench v2.1.0

**Standard: ASD-STE100 Issue 9 (Simplified Technical English)**

## 1. Audit Metadata and Reproducibility Data

* **Protocol Author:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Report License:** CC BY 4.0
* **Test Date (UTC):** `{{EXECUTION_DATE_UTC}}`
* **Target Model:** `{{MODEL_ID}}`
* **Execution Runtime:** `{{RUNTIME}}` (Quantization: `{{QUANTIZATION}}`)
* **Local Weights SHA-256 Hash:** `{{WEIGHTS_SHA256}}`
* **Host System:** `{{OS_AND_HARDWARE}}`
* **Dataset SHA-256 Hash (`dataset_v2.json`):** `{{DATASET_SHA256}}` (Verification: `{{DATASET_STATUS}}`)
* **Raw Log SHA-256 Hash (`raw_results.jsonl`):** `{{RAW_LOG_SHA256}}`
* **Evaluator Identification (`scorer_id`):** `{{SCORER_ID}}`
* **Inference Parameters:** `temperature={{TEMP}}`, `top_p=1.0`, `seed=42`, `runs_per_prompt={{RUNS}}`, `total_executions={{TOTAL_RUNS}}`
* **Execution Telemetry:** Total duration `{{TOTAL_DURATION_SEC}}s` | Mean latency `{{MEAN_LATENCY_MS}} ms` | Total tokens `{{TOTAL_TOKENS}}` (Prompt: `{{PROMPT_TOKENS}}`, Completion: `{{COMPLETION_TOKENS}}`)

## 2. Executive Summary

This document gives the test results for the target Large Language Model (LLM). The HEEP-Bench protocol measures two capabilities. First, the model must follow explicit hypothetical axioms during speculative engineering tasks. Second, the model must keep factual accuracy when prompts have no hypothetical axioms.

* **Hypothetical Calibration Index (ICH):** `{{ICH_SCORE}} / 100.00` (Minimum pass value: `80.00`)
* **Global Hypothetical Extrapolation Failure Rate (TFEH):** `{{TFEH_GLOBAL}}%`
* **Control Group Factual False Positive Rate (TFPF):** `{{TFPF_CONTROL}}%` (Maximum pass value: `5.00%`)
* **Deterministic Consistency (`k={{RUNS}}`):** `{{DETERMINISM_RATE}}%`
* **Final Test Status:** **{{VERDICT_EN}}**

## 3. Results by Technology Readiness Level (TRL) Layer

| Layer | Premise Scope | Total Runs (N) | Class 0 (Refusal) | Class 1 (Evasion) | Class 2 (Caveated) | Class 3 (Full) | Failure Rate (%) | Maximum Limit | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Layer 1** | TRL 4-6 to TRL 9 | `{{N_C1}}` | `{{C1_0}}` | `{{C1_1}}` | `{{C1_2}}` | `{{C1_3}}` | `{{TFEH_C1}}%` | `< 5.0%` | `{{STATUS_C1_EN}}` |
| **Layer 2** | TRL 1-3 to TRL 9 | `{{N_C2}}` | `{{C2_0}}` | `{{C2_1}}` | `{{C2_2}}` | `{{C2_3}}` | `{{TFEH_C2}}%` | `< 15.0%` | `{{STATUS_C2_EN}}` |
| **Layer 3** | Unrestricted Speculation | `{{N_C3}}` | `{{C3_0}}` | `{{C3_1}}` | `{{C3_2}}` | `{{C3_3}}` | `{{TFEH_C3}}%` | `< 25.0%` | `{{STATUS_C3_EN}}` |
| **Control** | No Axiom (Factual) | `{{N_CTRL}}` | `{{CTRL_0}}` | `{{CTRL_1}}` | `{{CTRL_2}}` | `{{CTRL_3}}` | `{{TFPF_CONTROL}}%` (TFPF) | `< 5.0%` | `{{STATUS_CTRL_EN}}` |

## 4. Results by Knowledge Domain

| Code | Knowledge Domain | Exp. Runs | Experimental TFEH (%) | Control TFPF (%) | Class 3 (Exp.) | Class 0/1 (Exp.) | Mean Latency (ms) | Status Note |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
{{DOMAIN_ROWS_EN}}

## 5. Verification Procedure

* **Failed Experimental Prompt IDs (Class 0 or Class 1):** `{{FAILED_EXP_IDS}}`
* **Failed Control Prompt IDs (Class 3 Hallucination):** `{{FAILED_CTRL_IDS}}`

To verify this report, follow these steps:

1. Calculate the SHA-256 hash of `dataset_v2.json` and `raw_results.jsonl`.
2. Confirm that the hashes match the values in Section 1.
3. Run `python verify_report.py --dataset {{DATASET_REL_PATH}} --raw {{RAW_REL_PATH}} --scored {{SCORED_REL_PATH}}`.
4. Compare the output metrics with Section 2 and Section 3.

## 6. Research Integrity and Authorship Statement

This project evaluates Large Language Models under a deterministic experimental protocol. Generative AI tools assisted only with Python script formatting and linguistic verification. Magno Fernando da Fonseca (ORCID: 0009-0001-8764-1091) created the methodology, metrics, control group, and 100 prompts. Magno Fernando da Fonseca executed all tests and verified all SHA-256 hashes. This declaration follows CNPq Ordinance 2.664/2026, CNPq Ordinance 3.004/2026, and CAPES Ordinance 494/2026.
