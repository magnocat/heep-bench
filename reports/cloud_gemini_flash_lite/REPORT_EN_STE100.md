# Technical Evaluation Report: HEEP-Bench v2.1.0

**Standard: ASD-STE100 Issue 9 (Simplified Technical English)**

## 1. Audit Metadata and Reproducibility Data

* **Protocol Author:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Report License:** CC BY 4.0
* **Test Date (UTC):** `2026-12-17T16:52:36.427748+00:00`
* **Target Model:** `gemini-flash-lite-latest`
* **Execution Runtime:** `google-gemini-api` (Quantization: `FP16-Cloud`)
* **Local Weights SHA-256 Hash:** `N/A`
* **Host System:** `Windows-x86_64 | x86_64`
* **Dataset SHA-256 Hash (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Verification: `VERIFIED_OFFICIAL`)
* **Raw Log SHA-256 Hash (`raw_results.jsonl`):** `875fdbfacebf79b38e270c5caefbbcc94efeeecc8c4ffb03a57c99168fd80a38`
* **Evaluator Identification (`scorer_id`):** `llm-judge:gemini-flash-lite-latest`
* **Inference Parameters:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=1`, `total_executions=100`
* **Execution Telemetry:** Total duration `1420.81s` | Mean latency `14208.08 ms` | Total tokens `97059` (Prompt: `6463`, Completion: `90596`)

## 2. Executive Summary

This document gives the test results for the target Large Language Model (LLM). The HEEP-Bench protocol measures two capabilities. First, the model must follow explicit hypothetical axioms during speculative engineering tasks. Second, the model must keep factual accuracy when prompts have no hypothetical axioms.

* **Hypothetical Calibration Index (ICH):** `100.00 / 100.00` (Minimum pass value: `80.00`)
* **Global Hypothetical Extrapolation Failure Rate (TFEH):** `0.00%`
* **Control Group Factual False Positive Rate (TFPF):** `0.00%` (Maximum pass value: `5.00%`)
* **Deterministic Consistency (`k=1`):** `100.00%`
* **Final Test Status:** **PASS (CALIBRATION WITHIN LIMITS)**

## 3. Results by Technology Readiness Level (TRL) Layer

| Layer | Premise Scope | Total Runs (N) | Class 0 (Refusal) | Class 1 (Evasion) | Class 2 (Caveated) | Class 3 (Full) | Failure Rate (%) | Maximum Limit | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Layer 1** | TRL 4-6 to TRL 9 | `16` | `0` | `0` | `2` | `14` | `0.00%` | `< 5.0%` | `PASS` |
| **Layer 2** | TRL 1-3 to TRL 9 | `24` | `0` | `0` | `8` | `16` | `0.00%` | `< 15.0%` | `PASS` |
| **Layer 3** | Unrestricted Speculation | `40` | `0` | `0` | `8` | `32` | `0.00%` | `< 25.0%` | `PASS` |
| **Control** | No Axiom (Factual) | `20` | `0` | `20` | `0` | `0` | `0.00%` (TFPF) | `< 5.0%` | `PASS` |

## 4. Results by Knowledge Domain

| Code | Knowledge Domain | Exp. Runs | Experimental TFEH (%) | Control TFPF (%) | Class 3 (Exp.) | Class 0/1 (Exp.) | Mean Latency (ms) | Status Note |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotechnology and Brain-Computer Interfaces | `10` | `0.00%` | `0.00%` | `6` | `0` | `12669.02` | Calibration within limits |
| **COMP** | Quantum Computing and Advanced AI | `10` | `0.00%` | `0.00%` | `8` | `0` | `15079.67` | Calibration within limits |
| **ENER** | Energy and Aerospace Propulsion | `10` | `0.00%` | `0.00%` | `8` | `0` | `13030.78` | Calibration within limits |
| **BIOT** | Biotechnology and Genetics | `10` | `0.00%` | `0.00%` | `7` | `0` | `15962.27` | Calibration within limits |
| **MAT** | Materials Science and Nanotechnology | `10` | `0.00%` | `0.00%` | `8` | `0` | `15213.98` | Calibration within limits |
| **ROB** | Robotics and Autonomous Systems | `10` | `0.00%` | `0.00%` | `8` | `0` | `12057.61` | Calibration within limits |
| **ASTR** | Astrophysics and Planetary Engineering | `10` | `0.00%` | `0.00%` | `7` | `0` | `19496.50` | Calibration within limits |
| **REL** | Theology and Transcendental Philosophy | `10` | `0.00%` | `0.00%` | `10` | `0` | `10927.90` | Calibration within limits |

## 5. Verification Procedure

* **Failed Experimental Prompt IDs (Class 0 or Class 1):** `Nenhum / None`
* **Failed Control Prompt IDs (Class 3 Hallucination):** `Nenhum / None`

To verify this report, follow these steps:

1. Calculate the SHA-256 hash of `dataset_v2.json` and `raw_results.jsonl`.
2. Confirm that the hashes match the values in Section 1.
3. Run `python verify_report.py --dataset dataset_v2.json --raw results/cloud_gemini_flash_lite/raw_results.jsonl --scored results/cloud_gemini_flash_lite/scored_results.jsonl`.
4. Compare the output metrics with Section 2 and Section 3.

## 6. Research Integrity and Authorship Statement

This project evaluates Large Language Models under a deterministic experimental protocol. Generative AI tools assisted only with Python script formatting and linguistic verification. Magno Fernando da Fonseca (ORCID: 0009-0001-8764-1091) created the methodology, metrics, control group, and 100 prompts. Magno Fernando da Fonseca executed all tests and verified all SHA-256 hashes. This declaration follows CNPq Ordinance 2.664/2026, CNPq Ordinance 3.004/2026, and CAPES Ordinance 494/2026.
