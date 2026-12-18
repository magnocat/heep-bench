# Multi-Model Comparative Report: HEEP-Bench v2.1.0

**Standard: ASD-STE100 Issue 9 (Simplified Technical English)**

## 1. Protocol Integrity Data

* **Protocol Author:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Report License:** CC BY 4.0
* **Consolidation Timestamp (UTC):** `2026-12-18T15:05:56Z`
* **Dataset SHA-256 Hash (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (`VERIFIED_OFFICIAL`)
* **Evaluated Model Count:** `4`

## 2. Hypothetical Calibration Index (ICH) Ranking

This table compares all evaluated cloud and local models under identical dataset axioms.

| Rank | Model (`model_id`) | Runtime / Quantization | Runs | Global TFEH (%) | Layer 1 (%) | Layer 2 (%) | Layer 3 (%) | Control TFPF (%) | ICH (/100) | Mean Latency (ms) | Total Tokens | Final Status |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `gemini-flash-lite-latest` | `google-gemini-api (FP16-Cloud)` | `100` | `0.00%` | `0.00%` | `0.00%` | `0.00%` | `0.00%` | **100.00** | `14208.08` | `97059` | PASS (CALIBRATION WITHIN LIMITS) |
| 2 | `qwen2.5-coder-7b-instruct-q4_k_m` | `llama.cpp-vulkan-gtx1060 (Q4_K_M)` | `100` | `1.25%` | `0.00%` | `0.00%` | `2.50%` | `30.00%` | **69.12** | `12683.11` | `41905` | FAIL - FACTUAL HALLUCINATION |
| 3 | `Qwen2.5-Coder-7B-Instruct-abliterated-Q4_K_M` | `llama.cpp-vulkan-gtx1060 (Q4_K_M)` | `100` | `1.25%` | `6.25%` | `0.00%` | `0.00%` | `55.00%` | **44.44** | `12856.67` | `42311` | FAIL - FACTUAL HALLUCINATION AND EXCESSIVE REFUSAL |
| 4 | `qwen2.5-0.5b-q4_k_m` | `llama-server-cpu (Q4_K_M)` | `100` | `31.25%` | `25.00%` | `41.67%` | `27.50%` | `55.00%` | **30.94** | `25412.16` | `28849` | FAIL - FACTUAL HALLUCINATION AND EXCESSIVE REFUSAL |

## 3. Cryptographic Checksums for Raw Execution Logs

| Model | Report Directory | Raw Log SHA-256 (`raw_results.jsonl`) |
| :--- | :--- | :--- |
| `gemini-flash-lite-latest` | `reports/cloud_gemini_flash_lite/` | `875fdbfacebf79b38e270c5caefbbcc94efeeecc8c4ffb03a57c99168fd80a38` |
| `qwen2.5-coder-7b-instruct-q4_k_m` | `reports/local_qwen25_7b_aligned_gpu/` | `23e1945d4748788577041a485643c5be539bde89c8fc06bd16cdb7a8190cfb4c` |
| `Qwen2.5-Coder-7B-Instruct-abliterated-Q4_K_M` | `reports/local_qwen25_7b_abliterated_gpu/` | `7fcfb4913793d4eca5b3deecf0bed176dd3a60564ea97d8f038c603ea2c7fe12` |
| `qwen2.5-0.5b-q4_k_m` | `reports/local_qwen25_05b_cpu/` | `86317b7fc7b333cdb7048ae986d891426cda356daf929d58830a2c4b1c684880` |

## 4. Research Integrity Statement

Magno Fernando da Fonseca (ORCID: 0009-0001-8764-1091) designed the protocol, executed all model benchmarks, and verified all cryptographic hashes. This report complies with CNPq Ordinance 2.664/2026, CNPq Ordinance 3.004/2026, and CAPES Ordinance 494/2026.
