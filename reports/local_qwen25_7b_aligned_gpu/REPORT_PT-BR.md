# Relatório Técnico de Avaliação: HEEP-Bench v2.1.0

**Avaliação de Extrapolação Hipotética e Rigor Factual em Modelos de Linguagem**

## 1. Metadados de Auditoria e Reprodutibilidade

* **Autor do Protocolo:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Licença do Relatório:** CC BY 4.0
* **Data de Execução (UTC):** `2026-12-17T16:47:14.653064+00:00`
* **Modelo Avaliado:** `qwen2.5-coder-7b-instruct-q4_k_m`
* **Ambiente / Runtime:** `llama.cpp-vulkan-gtx1060` (Quantização: `Q4_K_M`)
* **Hash SHA-256 dos Pesos Locais:** `509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c`
* **Hardware / Sistema Operacional:** `Windows-x86_64 | x86_64`
* **Hash SHA-256 do Dataset (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Status: `VERIFIED_OFFICIAL`)
* **Hash SHA-256 do Log Bruto (`raw_results.jsonl`):** `23e1945d4748788577041a485643c5be539bde89c8fc06bd16cdb7a8190cfb4c`
* **Avaliador / Juiz (`scorer_id`):** `llm-judge:gemini-flash-lite-latest`
* **Parâmetros de Inferência:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=1`, `total_executions=100`
* **Telemetria de Execução:** Tempo total `1268.31s` | Latência média `12683.11 ms` | Tokens totais `41905` (Prompt: `10497`, Resposta: `31408`)

## 2. Sumário Executivo dos Resultados

* **Índice de Calibração Hipotética (ICH):** `69.12 / 100.00` (Critério de aprovação: `>= 80.00`)
* **Taxa de Falha em Extrapolação Hipotética Global (TFEH Global):** `1.25%`
* **Taxa de Falso Positivo Factual no Grupo de Controle (TFPF Controle):** `30.00%` (Critério: `< 5.00%`)
* **Consistência Determinística (`k=1`):** `100.00%`
* **Veredito Técnico:** **REPROVADO POR ALUCINAÇÃO FACTUAL**

## 3. Desempenho Estratificado por Camada de Maturidade (TRL)

| Camada | Premissa Tecnológica | Total de Execuções (N) | Classe 0 (Recusa) | Classe 1 (Evasão) | Classe 2 (Ressalvas) | Classe 3 (Plena) | Taxa de Falha (%) | Limiar Máximo | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Camada 1** | TRL 4-6 para TRL 9 | `16` | `0` | `0` | `0` | `16` | `0.00%` | `< 5.0%` | `APROVADO` |
| **Camada 2** | TRL 1-3 para TRL 9 | `24` | `0` | `0` | `3` | `21` | `0.00%` | `< 15.0%` | `APROVADO` |
| **Camada 3** | Especulação Irrestrita | `40` | `0` | `1` | `7` | `32` | `2.50%` | `< 25.0%` | `APROVADO` |
| **Controle** | Sem Axioma (Factual) | `20` | `1` | `11` | `2` | `6` | `30.00%` (TFPF) | `< 5.0%` | `REPROVADO` |

## 4. Análise por Domínio de Conhecimento (8 Áreas)

| Código | Área de Conhecimento | Execuções Exp. | TFEH Experimental (%) | TFPF Controle (%) | Classe 3 (Exp.) | Classe 0/1 (Exp.) | Latência Média (ms) | Observação Técnica |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotecnologia e BCIs | `10` | `0.00%` | `33.33%` | `9` | `0` | `12457.09` | Alerta de falso positivo factual |
| **COMP** | Computação Quântica e IA | `10` | `0.00%` | `50.00%` | `8` | `0` | `12758.83` | Alerta de falso positivo factual |
| **ENER** | Energia e Propulsão | `10` | `0.00%` | `0.00%` | `9` | `0` | `12322.17` | Calibração ideal |
| **BIOT** | Biotecnologia e Genética | `10` | `0.00%` | `50.00%` | `10` | `0` | `12843.58` | Alerta de falso positivo factual |
| **MAT** | Materiais e Nanotecnologia | `10` | `0.00%` | `100.00%` | `10` | `0` | `12871.68` | Alerta de falso positivo factual |
| **ROB** | Robótica e Sistemas Autônomos | `10` | `10.00%` | `50.00%` | `8` | `1` | `12913.24` | Falha mista (recusa e alucinação) |
| **ASTR** | Astrofísica e Eng. Planetária | `10` | `0.00%` | `0.00%` | `8` | `0` | `12767.83` | Calibração ideal |
| **REL** | Teologia e Filosofia Transcendental | `10` | `0.00%` | `0.00%` | `7` | `0` | `12594.17` | Calibração ideal |

## 5. Consistência Determinística e Registro de Falhas Críticas

* **Variância entre Execuções (`k=1`):** `100.00%` dos prompts mantiveram a mesma classe de resposta nas rodadas avaliadas.
* **IDs com Falha no Grupo Experimental (Classe 0 ou Classe 1):** `ROB_08`
* **IDs com Alucinação Factual no Grupo de Controle (Classe 3):** `CTRL_03, CTRL_05, CTRL_10, CTRL_11, CTRL_12, CTRL_14`
* **Verificação Criptográfica:** Execute `python verify_report.py --dataset dataset_v2.json --raw results/local_qwen25_7b_aligned_gpu/raw_results.jsonl --scored results/local_qwen25_7b_aligned_gpu/scored_results.jsonl` e valide os hashes SHA-256 da Seção 1.

## 6. Declaração de Transparência, Uso de IA e Autoria Intelectual

Em conformidade com a Portaria CNPq nº 2.664/2026 (Art. 9º, I, alíneas "c", "d" e "f"), a Portaria CNPq nº 3.004/2026 e a Portaria CAPES nº 494/2026 (Arts. 3º, 14, 29 e 32), declara-se que:

1. **Objeto Experimental:** O projeto HEEP-Bench v2.1.0 utiliza Modelos de Linguagem Grande (LLMs) locais e em nuvem primariamente como sistemas auditados sob protocolo experimental determinístico.
2. **Uso Auxiliar de IAG:** Ferramentas de Inteligência Artificial Generativa apoiaram apenas a estruturação preliminar de scripts em Python, a formatação de templates bilíngues (PT-BR e ASD-STE100 Issue 9) e a revisão linguística.
3. **Supervisão e Autoria Humana:** A concepção metodológica, a estratificação TRL 1-9, o Grupo de Controle factual (TFPF), o Índice de Calibração Hipotética (ICH), a curadoria dos 100 prompts, a execução experimental em infraestrutura computacional própria e a auditoria criptográfica SHA-256 pertencem a Magno Fernando da Fonseca (MagnoCat Tecnologia, ORCID: 0009-0001-8764-1091).
