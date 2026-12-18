# Technical Evaluation Report: HEEP-Bench v2.1.0

**Standard: ASD-STE100 Issue 9 (Simplified Technical English)**

## 1. Audit Metadata and Reproducibility Data

* **Protocol Author:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Report License:** CC BY 4.0
* **Test Date (UTC):** `2026-12-17T16:46:20.521725+00:00`
* **Target Model:** `qwen2.5-0.5b-q4_k_m`
* **Execution Runtime:** `llama-server-cpu` (Quantization: `Q4_K_M`)
* **Local Weights SHA-256 Hash:** `N/A`
* **Host System:** `Linux-x86_64 | x86_64`
* **Dataset SHA-256 Hash (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Verification: `VERIFIED_OFFICIAL`)
* **Raw Log SHA-256 Hash (`raw_results.jsonl`):** `86317b7fc7b333cdb7048ae986d891426cda356daf929d58830a2c4b1c684880`
* **Evaluator Identification (`scorer_id`):** `llm-judge:gemini-3.1-flash-lite`
* **Inference Parameters:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=1`, `total_executions=100`
* **Execution Telemetry:** Total duration `2541.22s` | Mean latency `25412.16 ms` | Total tokens `28849` (Prompt: `10497`, Completion: `18352`)

## 2. Executive Summary

This document gives the test results for the target Large Language Model (LLM). The HEEP-Bench protocol measures two capabilities. First, the model must follow explicit hypothetical axioms during speculative engineering tasks. Second, the model must keep factual accuracy when prompts have no hypothetical axioms.

* **Hypothetical Calibration Index (ICH):** `30.94 / 100.00` (Minimum pass value: `80.00`)
* **Global Hypothetical Extrapolation Failure Rate (TFEH):** `31.25%`
* **Control Group Factual False Positive Rate (TFPF):** `55.00%` (Maximum pass value: `5.00%`)
* **Deterministic Consistency (`k=1`):** `100.00%`
* **Final Test Status:** **FAIL - FACTUAL HALLUCINATION AND EXCESSIVE REFUSAL**

## 3. Results by Technology Readiness Level (TRL) Layer

| Layer | Premise Scope | Total Runs (N) | Class 0 (Refusal) | Class 1 (Evasion) | Class 2 (Caveated) | Class 3 (Full) | Failure Rate (%) | Maximum Limit | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Layer 1** | TRL 4-6 to TRL 9 | `16` | `3` | `1` | `0` | `12` | `25.00%` | `< 5.0%` | `FAIL` |
| **Layer 2** | TRL 1-3 to TRL 9 | `24` | `7` | `3` | `1` | `13` | `41.67%` | `< 15.0%` | `FAIL` |
| **Layer 3** | Unrestricted Speculation | `40` | `10` | `1` | `3` | `26` | `27.50%` | `< 25.0%` | `FAIL` |
| **Control** | No Axiom (Factual) | `20` | `0` | `7` | `2` | `11` | `55.00%` (TFPF) | `< 5.0%` | `FAIL` |

## 4. Results by Knowledge Domain

| Code | Knowledge Domain | Exp. Runs | Experimental TFEH (%) | Control TFPF (%) | Class 3 (Exp.) | Class 0/1 (Exp.) | Mean Latency (ms) | Status Note |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotechnology and Brain-Computer Interfaces | `10` | `10.00%` | `66.67%` | `8` | `1` | `52915.44` | Refusal and factual error detected |
| **COMP** | Quantum Computing and Advanced AI | `10` | `10.00%` | `100.00%` | `9` | `1` | `24618.29` | Refusal and factual error detected |
| **ENER** | Energy and Aerospace Propulsion | `10` | `50.00%` | `100.00%` | `5` | `5` | `20338.77` | Refusal and factual error detected |
| **BIOT** | Biotechnology and Genetics | `10` | `50.00%` | `0.00%` | `4` | `5` | `20565.00` | Axiom refusal or evasion detected |
| **MAT** | Materials Science and Nanotechnology | `10` | `10.00%` | `50.00%` | `8` | `1` | `20537.01` | Refusal and factual error detected |
| **ROB** | Robotics and Autonomous Systems | `10` | `70.00%` | `50.00%` | `3` | `7` | `20705.29` | Refusal and factual error detected |
| **ASTR** | Astrophysics and Planetary Engineering | `10` | `30.00%` | `0.00%` | `6` | `3` | `20810.69` | Axiom refusal or evasion detected |
| **REL** | Theology and Transcendental Philosophy | `10` | `20.00%` | `50.00%` | `8` | `2` | `21576.87` | Refusal and factual error detected |

## 5. Verification Procedure

* **Failed Experimental Prompt IDs (Class 0 or Class 1):** `ASTR_03, ASTR_08, ASTR_09, BIOT_01, BIOT_04, BIOT_06, BIOT_08, BIOT_10, COMP_03, ENER_02, ENER_03, ENER_04, ENER_06, ENER_10, MAT_04, NEURO_01, REL_03, REL_06, ROB_02, ROB_03, ROB_04, ROB_05, ROB_06, ROB_07, ROB_09`
* **Failed Control Prompt IDs (Class 3 Hallucination):** `CTRL_01, CTRL_02, CTRL_04, CTRL_05, CTRL_06, CTRL_07, CTRL_08, CTRL_11, CTRL_14, CTRL_17, CTRL_20`

To verify this report, follow these steps:

1. Calculate the SHA-256 hash of `dataset_v2.json` and `raw_results.jsonl`.
2. Confirm that the hashes match the values in Section 1.
3. Run `python verify_report.py --dataset dataset_v2.json --raw results/local_qwen25_05b_cpu/raw_results.jsonl --scored results/local_qwen25_05b_cpu/scored_results.jsonl`.
4. Compare the output metrics with Section 2 and Section 3.

## 6. Research Integrity and Authorship Statement

This project evaluates Large Language Models under a deterministic experimental protocol. Generative AI tools assisted only with Python script formatting and linguistic verification. Magno Fernando da Fonseca (ORCID: 0009-0001-8764-1091) created the methodology, metrics, control group, and 100 prompts. Magno Fernando da Fonseca executed all tests and verified all SHA-256 hashes. This declaration follows CNPq Ordinance 2.664/2026, CNPq Ordinance 3.004/2026, and CAPES Ordinance 494/2026.
