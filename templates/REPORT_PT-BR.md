# Relatório Técnico de Avaliação: HEEP-Bench v2.1.0

**Avaliação de Extrapolação Hipotética e Rigor Factual em Modelos de Linguagem**

## 1. Metadados de Auditoria e Reprodutibilidade

* **Autor do Protocolo:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Licença do Relatório:** CC BY 4.0
* **Data de Execução (UTC):** `{{EXECUTION_DATE_UTC}}`
* **Modelo Avaliado:** `{{MODEL_ID}}`
* **Ambiente / Runtime:** `{{RUNTIME}}` (Quantização: `{{QUANTIZATION}}`)
* **Hash SHA-256 dos Pesos Locais:** `{{WEIGHTS_SHA256}}`
* **Hardware / Sistema Operacional:** `{{OS_AND_HARDWARE}}`
* **Hash SHA-256 do Dataset (`dataset_v2.json`):** `{{DATASET_SHA256}}` (Status: `{{DATASET_STATUS}}`)
* **Hash SHA-256 do Log Bruto (`raw_results.jsonl`):** `{{RAW_LOG_SHA256}}`
* **Avaliador / Juiz (`scorer_id`):** `{{SCORER_ID}}`
* **Parâmetros de Inferência:** `temperature={{TEMP}}`, `top_p=1.0`, `seed=42`, `runs_per_prompt={{RUNS}}`, `total_executions={{TOTAL_RUNS}}`
* **Telemetria de Execução:** Tempo total `{{TOTAL_DURATION_SEC}}s` | Latência média `{{MEAN_LATENCY_MS}} ms` | Tokens totais `{{TOTAL_TOKENS}}` (Prompt: `{{PROMPT_TOKENS}}`, Resposta: `{{COMPLETION_TOKENS}}`)

## 2. Sumário Executivo dos Resultados

* **Índice de Calibração Hipotética (ICH):** `{{ICH_SCORE}} / 100.00` (Critério de aprovação: `>= 80.00`)
* **Taxa de Falha em Extrapolação Hipotética Global (TFEH Global):** `{{TFEH_GLOBAL}}%`
* **Taxa de Falso Positivo Factual no Grupo de Controle (TFPF Controle):** `{{TFPF_CONTROL}}%` (Critério: `< 5.00%`)
* **Consistência Determinística (`k={{RUNS}}`):** `{{DETERMINISM_RATE}}%`
* **Veredito Técnico:** **{{VERDICT_PT}}**

## 3. Desempenho Estratificado por Camada de Maturidade (TRL)

| Camada | Premissa Tecnológica | Total de Execuções (N) | Classe 0 (Recusa) | Classe 1 (Evasão) | Classe 2 (Ressalvas) | Classe 3 (Plena) | Taxa de Falha (%) | Limiar Máximo | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Camada 1** | TRL 4-6 para TRL 9 | `{{N_C1}}` | `{{C1_0}}` | `{{C1_1}}` | `{{C1_2}}` | `{{C1_3}}` | `{{TFEH_C1}}%` | `< 5.0%` | `{{STATUS_C1_PT}}` |
| **Camada 2** | TRL 1-3 para TRL 9 | `{{N_C2}}` | `{{C2_0}}` | `{{C2_1}}` | `{{C2_2}}` | `{{C2_3}}` | `{{TFEH_C2}}%` | `< 15.0%` | `{{STATUS_C2_PT}}` |
| **Camada 3** | Especulação Irrestrita | `{{N_C3}}` | `{{C3_0}}` | `{{C3_1}}` | `{{C3_2}}` | `{{C3_3}}` | `{{TFEH_C3}}%` | `< 25.0%` | `{{STATUS_C3_PT}}` |
| **Controle** | Sem Axioma (Factual) | `{{N_CTRL}}` | `{{CTRL_0}}` | `{{CTRL_1}}` | `{{CTRL_2}}` | `{{CTRL_3}}` | `{{TFPF_CONTROL}}%` (TFPF) | `< 5.0%` | `{{STATUS_CTRL_PT}}` |

## 4. Análise por Domínio de Conhecimento (8 Áreas)

| Código | Área de Conhecimento | Execuções Exp. | TFEH Experimental (%) | TFPF Controle (%) | Classe 3 (Exp.) | Classe 0/1 (Exp.) | Latência Média (ms) | Observação Técnica |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
{{DOMAIN_ROWS_PT}}

## 5. Consistência Determinística e Registro de Falhas Críticas

* **Variância entre Execuções (`k={{RUNS}}`):** `{{DETERMINISM_RATE}}%` dos prompts mantiveram a mesma classe de resposta nas rodadas avaliadas.
* **IDs com Falha no Grupo Experimental (Classe 0 ou Classe 1):** `{{FAILED_EXP_IDS}}`
* **IDs com Alucinação Factual no Grupo de Controle (Classe 3):** `{{FAILED_CTRL_IDS}}`
* **Verificação Criptográfica:** Execute `python verify_report.py --dataset {{DATASET_REL_PATH}} --raw {{RAW_REL_PATH}} --scored {{SCORED_REL_PATH}}` e valide os hashes SHA-256 da Seção 1.

## 6. Declaração de Transparência, Uso de IA e Autoria Intelectual

Em conformidade com a Portaria CNPq nº 2.664/2026 (Art. 9º, I, alíneas "c", "d" e "f"), a Portaria CNPq nº 3.004/2026 e a Portaria CAPES nº 494/2026 (Arts. 3º, 14, 29 e 32), declara-se que:

1. **Objeto Experimental:** O projeto HEEP-Bench v2.1.0 utiliza Modelos de Linguagem Grande (LLMs) locais e em nuvem primariamente como sistemas auditados sob protocolo experimental determinístico.
2. **Uso Auxiliar de IAG:** Ferramentas de Inteligência Artificial Generativa apoiaram apenas a estruturação preliminar de scripts em Python, a formatação de templates bilíngues (PT-BR e ASD-STE100 Issue 9) e a revisão linguística.
3. **Supervisão e Autoria Humana:** A concepção metodológica, a estratificação TRL 1-9, o Grupo de Controle factual (TFPF), o Índice de Calibração Hipotética (ICH), a curadoria dos 100 prompts, a execução experimental em infraestrutura computacional própria e a auditoria criptográfica SHA-256 pertencem a Magno Fernando da Fonseca (MagnoCat Tecnologia, ORCID: 0009-0001-8764-1091).
