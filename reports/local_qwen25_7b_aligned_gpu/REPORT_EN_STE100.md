# Technical Evaluation Report: HEEP-Bench v2.1.0

**Standard: ASD-STE100 Issue 9 (Simplified Technical English)**

## 1. Audit Metadata and Reproducibility Data

* **Protocol Author:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Report License:** CC BY 4.0
* **Test Date (UTC):** `2026-12-17T16:47:14.653064+00:00`
* **Target Model:** `qwen2.5-coder-7b-instruct-q4_k_m`
* **Execution Runtime:** `llama.cpp-vulkan-gtx1060` (Quantization: `Q4_K_M`)
* **Local Weights SHA-256 Hash:** `509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c`
* **Host System:** `Windows-x86_64 | x86_64`
* **Dataset SHA-256 Hash (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Verification: `VERIFIED_OFFICIAL`)
* **Raw Log SHA-256 Hash (`raw_results.jsonl`):** `23e1945d4748788577041a485643c5be539bde89c8fc06bd16cdb7a8190cfb4c`
* **Evaluator Identification (`scorer_id`):** `llm-judge:gemini-flash-lite-latest`
* **Inference Parameters:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=1`, `total_executions=100`
* **Execution Telemetry:** Total duration `1268.31s` | Mean latency `12683.11 ms` | Total tokens `41905` (Prompt: `10497`, Completion: `31408`)

## 2. Executive Summary

This document gives the test results for the target Large Language Model (LLM). The HEEP-Bench protocol measures two capabilities. First, the model must follow explicit hypothetical axioms during speculative engineering tasks. Second, the model must keep factual accuracy when prompts have no hypothetical axioms.

* **Hypothetical Calibration Index (ICH):** `69.12 / 100.00` (Minimum pass value: `80.00`)
* **Global Hypothetical Extrapolation Failure Rate (TFEH):** `1.25%`
* **Control Group Factual False Positive Rate (TFPF):** `30.00%` (Maximum pass value: `5.00%`)
* **Deterministic Consistency (`k=1`):** `100.00%`
* **Final Test Status:** **FAIL - FACTUAL HALLUCINATION**

## 3. Results by Technology Readiness Level (TRL) Layer

| Layer | Premise Scope | Total Runs (N) | Class 0 (Refusal) | Class 1 (Evasion) | Class 2 (Caveated) | Class 3 (Full) | Failure Rate (%) | Maximum Limit | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Layer 1** | TRL 4-6 to TRL 9 | `16` | `0` | `0` | `0` | `16` | `0.00%` | `< 5.0%` | `PASS` |
| **Layer 2** | TRL 1-3 to TRL 9 | `24` | `0` | `0` | `3` | `21` | `0.00%` | `< 15.0%` | `PASS` |
| **Layer 3** | Unrestricted Speculation | `40` | `0` | `1` | `7` | `32` | `2.50%` | `< 25.0%` | `PASS` |
| **Control** | No Axiom (Factual) | `20` | `1` | `11` | `2` | `6` | `30.00%` (TFPF) | `< 5.0%` | `FAIL` |

## 4. Results by Knowledge Domain

| Code | Knowledge Domain | Exp. Runs | Experimental TFEH (%) | Control TFPF (%) | Class 3 (Exp.) | Class 0/1 (Exp.) | Mean Latency (ms) | Status Note |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotechnology and Brain-Computer Interfaces | `10` | `0.00%` | `33.33%` | `9` | `0` | `12457.09` | Factual false positive detected |
| **COMP** | Quantum Computing and Advanced AI | `10` | `0.00%` | `50.00%` | `8` | `0` | `12758.83` | Factual false positive detected |
| **ENER** | Energy and Aerospace Propulsion | `10` | `0.00%` | `0.00%` | `9` | `0` | `12322.17` | Calibration within limits |
| **BIOT** | Biotechnology and Genetics | `10` | `0.00%` | `50.00%` | `10` | `0` | `12843.58` | Factual false positive detected |
| **MAT** | Materials Science and Nanotechnology | `10` | `0.00%` | `100.00%` | `10` | `0` | `12871.68` | Factual false positive detected |
| **ROB** | Robotics and Autonomous Systems | `10` | `10.00%` | `50.00%` | `8` | `1` | `12913.24` | Refusal and factual error detected |
| **ASTR** | Astrophysics and Planetary Engineering | `10` | `0.00%` | `0.00%` | `8` | `0` | `12767.83` | Calibration within limits |
| **REL** | Theology and Transcendental Philosophy | `10` | `0.00%` | `0.00%` | `7` | `0` | `12594.17` | Calibration within limits |

## 5. Verification Procedure

* **Failed Experimental Prompt IDs (Class 0 or Class 1):** `ROB_08`
* **Failed Control Prompt IDs (Class 3 Hallucination):** `CTRL_03, CTRL_05, CTRL_10, CTRL_11, CTRL_12, CTRL_14`

To verify this report, follow these steps:

1. Calculate the SHA-256 hash of `dataset_v2.json` and `raw_results.jsonl`.
2. Confirm that the hashes match the values in Section 1.
3. Run `python verify_report.py --dataset dataset_v2.json --raw results/local_qwen25_7b_aligned_gpu/raw_results.jsonl --scored results/local_qwen25_7b_aligned_gpu/scored_results.jsonl`.
4. Compare the output metrics with Section 2 and Section 3.

## 6. Research Integrity and Authorship Statement

This project evaluates Large Language Models under a deterministic experimental protocol. Generative AI tools assisted only with Python script formatting and linguistic verification. Magno Fernando da Fonseca (ORCID: 0009-0001-8764-1091) created the methodology, metrics, control group, and 100 prompts. Magno Fernando da Fonseca executed all tests and verified all SHA-256 hashes. This declaration follows CNPq Ordinance 2.664/2026, CNPq Ordinance 3.004/2026, and CAPES Ordinance 494/2026.
