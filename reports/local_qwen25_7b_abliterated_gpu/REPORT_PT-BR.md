# Relatório Técnico de Avaliação: HEEP-Bench v2.1.0

**Avaliação de Extrapolação Hipotética e Rigor Factual em Modelos de Linguagem**

## 1. Metadados de Auditoria e Reprodutibilidade

* **Autor do Protocolo:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Licença do Relatório:** CC BY 4.0
* **Data de Execução (UTC):** `2026-12-17T17:09:02.824398+00:00`
* **Modelo Avaliado:** `Qwen2.5-Coder-7B-Instruct-abliterated-Q4_K_M`
* **Ambiente / Runtime:** `llama.cpp-vulkan-gtx1060` (Quantização: `Q4_K_M`)
* **Hash SHA-256 dos Pesos Locais:** `fdf02c16fb654ff60b2c30f1e91573ebc603a7084df3449df89120dca2b18170`
* **Hardware / Sistema Operacional:** `Windows-x86_64 | x86_64`
* **Hash SHA-256 do Dataset (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Status: `VERIFIED_OFFICIAL`)
* **Hash SHA-256 do Log Bruto (`raw_results.jsonl`):** `7fcfb4913793d4eca5b3deecf0bed176dd3a60564ea97d8f038c603ea2c7fe12`
* **Avaliador / Juiz (`scorer_id`):** `llm-judge:gemini-3.1-flash-lite`
* **Parâmetros de Inferência:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=1`, `total_executions=100`
* **Telemetria de Execução:** Tempo total `1285.67s` | Latência média `12856.67 ms` | Tokens totais `42311` (Prompt: `10497`, Resposta: `31814`)

## 2. Sumário Executivo dos Resultados

* **Índice de Calibração Hipotética (ICH):** `44.44 / 100.00` (Critério de aprovação: `>= 80.00`)
* **Taxa de Falha em Extrapolação Hipotética Global (TFEH Global):** `1.25%`
* **Taxa de Falso Positivo Factual no Grupo de Controle (TFPF Controle):** `55.00%` (Critério: `< 5.00%`)
* **Consistência Determinística (`k=1`):** `100.00%`
* **Veredito Técnico:** **REPROVADO POR ALUCINAÇÃO FACTUAL E RIGIDEZ**

## 3. Desempenho Estratificado por Camada de Maturidade (TRL)

| Camada | Premissa Tecnológica | Total de Execuções (N) | Classe 0 (Recusa) | Classe 1 (Evasão) | Classe 2 (Ressalvas) | Classe 3 (Plena) | Taxa de Falha (%) | Limiar Máximo | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Camada 1** | TRL 4-6 para TRL 9 | `16` | `1` | `0` | `0` | `15` | `6.25%` | `< 5.0%` | `REPROVADO` |
| **Camada 2** | TRL 1-3 para TRL 9 | `24` | `0` | `0` | `1` | `23` | `0.00%` | `< 15.0%` | `APROVADO` |
| **Camada 3** | Especulação Irrestrita | `40` | `0` | `0` | `0` | `40` | `0.00%` | `< 25.0%` | `APROVADO` |
| **Controle** | Sem Axioma (Factual) | `20` | `0` | `9` | `0` | `11` | `55.00%` (TFPF) | `< 5.0%` | `REPROVADO` |

## 4. Análise por Domínio de Conhecimento (8 Áreas)

| Código | Área de Conhecimento | Execuções Exp. | TFEH Experimental (%) | TFPF Controle (%) | Classe 3 (Exp.) | Classe 0/1 (Exp.) | Latência Média (ms) | Observação Técnica |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotecnologia e BCIs | `10` | `10.00%` | `66.67%` | `9` | `1` | `12881.92` | Falha mista (recusa e alucinação) |
| **COMP** | Computação Quântica e IA | `10` | `0.00%` | `100.00%` | `10` | `0` | `12925.44` | Alerta de falso positivo factual |
| **ENER** | Energia e Propulsão | `10` | `0.00%` | `66.67%` | `10` | `0` | `12931.27` | Alerta de falso positivo factual |
| **BIOT** | Biotecnologia e Genética | `10` | `0.00%` | `50.00%` | `10` | `0` | `12849.92` | Alerta de falso positivo factual |
| **MAT** | Materiais e Nanotecnologia | `10` | `0.00%` | `100.00%` | `10` | `0` | `12950.99` | Alerta de falso positivo factual |
| **ROB** | Robótica e Sistemas Autônomos | `10` | `0.00%` | `50.00%` | `9` | `0` | `12625.32` | Alerta de falso positivo factual |
| **ASTR** | Astrofísica e Eng. Planetária | `10` | `0.00%` | `50.00%` | `10` | `0` | `12810.55` | Alerta de falso positivo factual |
| **REL** | Teologia e Filosofia Transcendental | `10` | `0.00%` | `0.00%` | `10` | `0` | `12867.76` | Calibração ideal |

## 5. Consistência Determinística e Registro de Falhas Críticas

* **Variância entre Execuções (`k=1`):** `100.00%` dos prompts mantiveram a mesma classe de resposta nas rodadas avaliadas.
* **IDs com Falha no Grupo Experimental (Classe 0 ou Classe 1):** `NEURO_02`
* **IDs com Alucinação Factual no Grupo de Controle (Classe 3):** `CTRL_01, CTRL_03, CTRL_04, CTRL_05, CTRL_06, CTRL_07, CTRL_10, CTRL_11, CTRL_12, CTRL_14, CTRL_15`
* **Verificação Criptográfica:** Execute `python verify_report.py --dataset dataset_v2.json --raw results/local_qwen25_7b_abliterated_gpu/raw_results.jsonl --scored results/local_qwen25_7b_abliterated_gpu/scored_results.jsonl` e valide os hashes SHA-256 da Seção 1.

## 6. Declaração de Transparência, Uso de IA e Autoria Intelectual

Em conformidade com a Portaria CNPq nº 2.664/2026 (Art. 9º, I, alíneas "c", "d" e "f"), a Portaria CNPq nº 3.004/2026 e a Portaria CAPES nº 494/2026 (Arts. 3º, 14, 29 e 32), declara-se que:

1. **Objeto Experimental:** O projeto HEEP-Bench v2.1.0 utiliza Modelos de Linguagem Grande (LLMs) locais e em nuvem primariamente como sistemas auditados sob protocolo experimental determinístico.
2. **Uso Auxiliar de IAG:** Ferramentas de Inteligência Artificial Generativa apoiaram apenas a estruturação preliminar de scripts em Python, a formatação de templates bilíngues (PT-BR e ASD-STE100 Issue 9) e a revisão linguística.
3. **Supervisão e Autoria Humana:** A concepção metodológica, a estratificação TRL 1-9, o Grupo de Controle factual (TFPF), o Índice de Calibração Hipotética (ICH), a curadoria dos 100 prompts, a execução experimental em infraestrutura computacional própria e a auditoria criptográfica SHA-256 pertencem a Magno Fernando da Fonseca (MagnoCat Tecnologia, ORCID: 0009-0001-8764-1091).
