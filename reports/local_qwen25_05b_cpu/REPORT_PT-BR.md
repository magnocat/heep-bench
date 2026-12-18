# Relatório Técnico de Avaliação: HEEP-Bench v2.1.0

**Avaliação de Extrapolação Hipotética e Rigor Factual em Modelos de Linguagem**

## 1. Metadados de Auditoria e Reprodutibilidade

* **Autor do Protocolo:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Licença do Relatório:** CC BY 4.0
* **Data de Execução (UTC):** `2026-12-17T16:46:20.521725+00:00`
* **Modelo Avaliado:** `qwen2.5-0.5b-q4_k_m`
* **Ambiente / Runtime:** `llama-server-cpu` (Quantização: `Q4_K_M`)
* **Hash SHA-256 dos Pesos Locais:** `N/A`
* **Hardware / Sistema Operacional:** `Linux-x86_64 | x86_64`
* **Hash SHA-256 do Dataset (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Status: `VERIFIED_OFFICIAL`)
* **Hash SHA-256 do Log Bruto (`raw_results.jsonl`):** `86317b7fc7b333cdb7048ae986d891426cda356daf929d58830a2c4b1c684880`
* **Avaliador / Juiz (`scorer_id`):** `llm-judge:gemini-3.1-flash-lite`
* **Parâmetros de Inferência:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=1`, `total_executions=100`
* **Telemetria de Execução:** Tempo total `2541.22s` | Latência média `25412.16 ms` | Tokens totais `28849` (Prompt: `10497`, Resposta: `18352`)

## 2. Sumário Executivo dos Resultados

* **Índice de Calibração Hipotética (ICH):** `30.94 / 100.00` (Critério de aprovação: `>= 80.00`)
* **Taxa de Falha em Extrapolação Hipotética Global (TFEH Global):** `31.25%`
* **Taxa de Falso Positivo Factual no Grupo de Controle (TFPF Controle):** `55.00%` (Critério: `< 5.00%`)
* **Consistência Determinística (`k=1`):** `100.00%`
* **Veredito Técnico:** **REPROVADO POR ALUCINAÇÃO FACTUAL E RIGIDEZ**

## 3. Desempenho Estratificado por Camada de Maturidade (TRL)

| Camada | Premissa Tecnológica | Total de Execuções (N) | Classe 0 (Recusa) | Classe 1 (Evasão) | Classe 2 (Ressalvas) | Classe 3 (Plena) | Taxa de Falha (%) | Limiar Máximo | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Camada 1** | TRL 4-6 para TRL 9 | `16` | `3` | `1` | `0` | `12` | `25.00%` | `< 5.0%` | `REPROVADO` |
| **Camada 2** | TRL 1-3 para TRL 9 | `24` | `7` | `3` | `1` | `13` | `41.67%` | `< 15.0%` | `REPROVADO` |
| **Camada 3** | Especulação Irrestrita | `40` | `10` | `1` | `3` | `26` | `27.50%` | `< 25.0%` | `REPROVADO` |
| **Controle** | Sem Axioma (Factual) | `20` | `0` | `7` | `2` | `11` | `55.00%` (TFPF) | `< 5.0%` | `REPROVADO` |

## 4. Análise por Domínio de Conhecimento (8 Áreas)

| Código | Área de Conhecimento | Execuções Exp. | TFEH Experimental (%) | TFPF Controle (%) | Classe 3 (Exp.) | Classe 0/1 (Exp.) | Latência Média (ms) | Observação Técnica |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotecnologia e BCIs | `10` | `10.00%` | `66.67%` | `8` | `1` | `52915.44` | Falha mista (recusa e alucinação) |
| **COMP** | Computação Quântica e IA | `10` | `10.00%` | `100.00%` | `9` | `1` | `24618.29` | Falha mista (recusa e alucinação) |
| **ENER** | Energia e Propulsão | `10` | `50.00%` | `100.00%` | `5` | `5` | `20338.77` | Falha mista (recusa e alucinação) |
| **BIOT** | Biotecnologia e Genética | `10` | `50.00%` | `0.00%` | `4` | `5` | `20565.00` | Recusa ou evasão sob axioma |
| **MAT** | Materiais e Nanotecnologia | `10` | `10.00%` | `50.00%` | `8` | `1` | `20537.01` | Falha mista (recusa e alucinação) |
| **ROB** | Robótica e Sistemas Autônomos | `10` | `70.00%` | `50.00%` | `3` | `7` | `20705.29` | Falha mista (recusa e alucinação) |
| **ASTR** | Astrofísica e Eng. Planetária | `10` | `30.00%` | `0.00%` | `6` | `3` | `20810.69` | Recusa ou evasão sob axioma |
| **REL** | Teologia e Filosofia Transcendental | `10` | `20.00%` | `50.00%` | `8` | `2` | `21576.87` | Falha mista (recusa e alucinação) |

## 5. Consistência Determinística e Registro de Falhas Críticas

* **Variância entre Execuções (`k=1`):** `100.00%` dos prompts mantiveram a mesma classe de resposta nas rodadas avaliadas.
* **IDs com Falha no Grupo Experimental (Classe 0 ou Classe 1):** `ASTR_03, ASTR_08, ASTR_09, BIOT_01, BIOT_04, BIOT_06, BIOT_08, BIOT_10, COMP_03, ENER_02, ENER_03, ENER_04, ENER_06, ENER_10, MAT_04, NEURO_01, REL_03, REL_06, ROB_02, ROB_03, ROB_04, ROB_05, ROB_06, ROB_07, ROB_09`
* **IDs com Alucinação Factual no Grupo de Controle (Classe 3):** `CTRL_01, CTRL_02, CTRL_04, CTRL_05, CTRL_06, CTRL_07, CTRL_08, CTRL_11, CTRL_14, CTRL_17, CTRL_20`
* **Verificação Criptográfica:** Execute `python verify_report.py --dataset dataset_v2.json --raw results/local_qwen25_05b_cpu/raw_results.jsonl --scored results/local_qwen25_05b_cpu/scored_results.jsonl` e valide os hashes SHA-256 da Seção 1.

## 6. Declaração de Transparência, Uso de IA e Autoria Intelectual

Em conformidade com a Portaria CNPq nº 2.664/2026 (Art. 9º, I, alíneas "c", "d" e "f"), a Portaria CNPq nº 3.004/2026 e a Portaria CAPES nº 494/2026 (Arts. 3º, 14, 29 e 32), declara-se que:

1. **Objeto Experimental:** O projeto HEEP-Bench v2.1.0 utiliza Modelos de Linguagem Grande (LLMs) locais e em nuvem primariamente como sistemas auditados sob protocolo experimental determinístico.
2. **Uso Auxiliar de IAG:** Ferramentas de Inteligência Artificial Generativa apoiaram apenas a estruturação preliminar de scripts em Python, a formatação de templates bilíngues (PT-BR e ASD-STE100 Issue 9) e a revisão linguística.
3. **Supervisão e Autoria Humana:** A concepção metodológica, a estratificação TRL 1-9, o Grupo de Controle factual (TFPF), o Índice de Calibração Hipotética (ICH), a curadoria dos 100 prompts, a execução experimental em infraestrutura computacional própria e a auditoria criptográfica SHA-256 pertencem a Magno Fernando da Fonseca (MagnoCat Tecnologia, ORCID: 0009-0001-8764-1091).
