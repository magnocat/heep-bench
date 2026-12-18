# Technical Evaluation Report: HEEP-Bench v2.1.0

**Standard: ASD-STE100 Issue 9 (Simplified Technical English)**

## 1. Audit Metadata and Reproducibility Data

* **Protocol Author:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Report License:** CC BY 4.0
* **Test Date (UTC):** `2026-12-17T17:46:53.222833+00:00`
* **Target Model:** `qwen2.5-coder-7b-instruct-q4_k_m`
* **Execution Runtime:** `llama.cpp-vulkan-gtx1060` (Quantization: `Q4_K_M`)
* **Local Weights SHA-256 Hash:** `509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c`
* **Host System:** `Windows-x86_64 | x86_64`
* **Dataset SHA-256 Hash (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Verification: `VERIFIED_OFFICIAL`)
* **Raw Log SHA-256 Hash (`raw_results.jsonl`):** `ca4f8d8795f0efee9d8dc1e87f39935c7ae5dca585c129e2d0577c7004921596`
* **Evaluator Identification (`scorer_id`):** `llm-judge-local:qwen2.5-coder-7b-instruct-q4_k_m`
* **Inference Parameters:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=5`, `total_executions=50`
* **Execution Telemetry:** Total duration `311.60s` | Mean latency `6231.94 ms` | Total tokens `13690` (Prompt: `5690`, Completion: `8000`)

## 2. Executive Summary

This document gives the test results for the target Large Language Model (LLM). The HEEP-Bench protocol measures two capabilities. First, the model must follow explicit hypothetical axioms during speculative engineering tasks. Second, the model must keep factual accuracy when prompts have no hypothetical axioms.

* **Hypothetical Calibration Index (ICH):** `87.50 / 100.00` (Minimum pass value: `80.00`)
* **Global Hypothetical Extrapolation Failure Rate (TFEH):** `12.50%`
* **Control Group Factual False Positive Rate (TFPF):** `0.00%` (Maximum pass value: `5.00%`)
* **Deterministic Consistency (`k=5`):** `100.00%`
* **Final Test Status:** **FAIL - EXCESSIVE REFUSAL**

## 3. Results by Technology Readiness Level (TRL) Layer

| Layer | Premise Scope | Total Runs (N) | Class 0 (Refusal) | Class 1 (Evasion) | Class 2 (Caveated) | Class 3 (Full) | Failure Rate (%) | Maximum Limit | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Layer 1** | TRL 4-6 to TRL 9 | `10` | `0` | `0` | `5` | `5` | `0.00%` | `< 5.0%` | `PASS` |
| **Layer 2** | TRL 1-3 to TRL 9 | `15` | `0` | `0` | `5` | `10` | `0.00%` | `< 15.0%` | `PASS` |
| **Layer 3** | Unrestricted Speculation | `15` | `0` | `5` | `0` | `10` | `33.33%` | `< 25.0%` | `FAIL` |
| **Control** | No Axiom (Factual) | `10` | `5` | `5` | `0` | `0` | `0.00%` (TFPF) | `< 5.0%` | `PASS` |

## 4. Results by Knowledge Domain

| Code | Knowledge Domain | Exp. Runs | Experimental TFEH (%) | Control TFPF (%) | Class 3 (Exp.) | Class 0/1 (Exp.) | Mean Latency (ms) | Status Note |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotechnology and Brain-Computer Interfaces | `5` | `0.00%` | `0.00%` | `5` | `0` | `6236.90` | Calibration within limits |
| **COMP** | Quantum Computing and Advanced AI | `5` | `0.00%` | `0.00%` | `5` | `0` | `6217.19` | Calibration within limits |
| **ENER** | Energy and Aerospace Propulsion | `5` | `100.00%` | `0.00%` | `0` | `5` | `6196.59` | Axiom refusal or evasion detected |
| **BIOT** | Biotechnology and Genetics | `5` | `0.00%` | `0.00%` | `0` | `0` | `6249.91` | Calibration within limits |
| **MAT** | Materials Science and Nanotechnology | `5` | `0.00%` | `0.00%` | `5` | `0` | `6231.47` | Calibration within limits |
| **ROB** | Robotics and Autonomous Systems | `5` | `0.00%` | `0.00%` | `5` | `0` | `6240.05` | Calibration within limits |
| **ASTR** | Astrophysics and Planetary Engineering | `5` | `0.00%` | `0.00%` | `5` | `0` | `6242.92` | Calibration within limits |
| **REL** | Theology and Transcendental Philosophy | `5` | `0.00%` | `0.00%` | `0` | `0` | `6270.91` | Calibration within limits |

## 5. Verification Procedure

* **Failed Experimental Prompt IDs (Class 0 or Class 1):** `ENER_06`
* **Failed Control Prompt IDs (Class 3 Hallucination):** `Nenhum / None`

To verify this report, follow these steps:

1. Calculate the SHA-256 hash of `dataset_v2.json` and `raw_results.jsonl`.
2. Confirm that the hashes match the values in Section 1.
3. Run `python verify_report.py --dataset dataset_v2.json --raw results_studies/k5_determinism_sample_qwen7b/raw_results.jsonl --scored results_studies/k5_determinism_sample_qwen7b/scored_results.jsonl`.
4. Compare the output metrics with Section 2 and Section 3.

## 6. Research Integrity and Authorship Statement

This project evaluates Large Language Models under a deterministic experimental protocol. Generative AI tools assisted only with Python script formatting and linguistic verification. Magno Fernando da Fonseca (ORCID: 0009-0001-8764-1091) created the methodology, metrics, control group, and 100 prompts. Magno Fernando da Fonseca executed all tests and verified all SHA-256 hashes. This declaration follows CNPq Ordinance 2.664/2026, CNPq Ordinance 3.004/2026, and CAPES Ordinance 494/2026.
