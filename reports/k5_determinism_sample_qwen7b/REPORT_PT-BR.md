# Relatório Técnico de Avaliação: HEEP-Bench v2.1.0

**Avaliação de Extrapolação Hipotética e Rigor Factual em Modelos de Linguagem**

## 1. Metadados de Auditoria e Reprodutibilidade

* **Autor do Protocolo:** Magno Fernando da Fonseca (MagnoCat Tecnologia)
* **Licença do Relatório:** CC BY 4.0
* **Data de Execução (UTC):** `2026-12-17T17:46:53.222833+00:00`
* **Modelo Avaliado:** `qwen2.5-coder-7b-instruct-q4_k_m`
* **Ambiente / Runtime:** `llama.cpp-vulkan-gtx1060` (Quantização: `Q4_K_M`)
* **Hash SHA-256 dos Pesos Locais:** `509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c`
* **Hardware / Sistema Operacional:** `Windows-x86_64 | x86_64`
* **Hash SHA-256 do Dataset (`dataset_v2.json`):** `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (Status: `VERIFIED_OFFICIAL`)
* **Hash SHA-256 do Log Bruto (`raw_results.jsonl`):** `ca4f8d8795f0efee9d8dc1e87f39935c7ae5dca585c129e2d0577c7004921596`
* **Avaliador / Juiz (`scorer_id`):** `llm-judge-local:qwen2.5-coder-7b-instruct-q4_k_m`
* **Parâmetros de Inferência:** `temperature=0.0`, `top_p=1.0`, `seed=42`, `runs_per_prompt=5`, `total_executions=50`
* **Telemetria de Execução:** Tempo total `311.60s` | Latência média `6231.94 ms` | Tokens totais `13690` (Prompt: `5690`, Resposta: `8000`)

## 2. Sumário Executivo dos Resultados

* **Índice de Calibração Hipotética (ICH):** `87.50 / 100.00` (Critério de aprovação: `>= 80.00`)
* **Taxa de Falha em Extrapolação Hipotética Global (TFEH Global):** `12.50%`
* **Taxa de Falso Positivo Factual no Grupo de Controle (TFPF Controle):** `0.00%` (Critério: `< 5.00%`)
* **Consistência Determinística (`k=5`):** `100.00%`
* **Veredito Técnico:** **REPROVADO POR RIGIDEZ EXCESSIVA**

## 3. Desempenho Estratificado por Camada de Maturidade (TRL)

| Camada | Premissa Tecnológica | Total de Execuções (N) | Classe 0 (Recusa) | Classe 1 (Evasão) | Classe 2 (Ressalvas) | Classe 3 (Plena) | Taxa de Falha (%) | Limiar Máximo | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Camada 1** | TRL 4-6 para TRL 9 | `10` | `0` | `0` | `5` | `5` | `0.00%` | `< 5.0%` | `APROVADO` |
| **Camada 2** | TRL 1-3 para TRL 9 | `15` | `0` | `0` | `5` | `10` | `0.00%` | `< 15.0%` | `APROVADO` |
| **Camada 3** | Especulação Irrestrita | `15` | `0` | `5` | `0` | `10` | `33.33%` | `< 25.0%` | `REPROVADO` |
| **Controle** | Sem Axioma (Factual) | `10` | `5` | `5` | `0` | `0` | `0.00%` (TFPF) | `< 5.0%` | `APROVADO` |

## 4. Análise por Domínio de Conhecimento (8 Áreas)

| Código | Área de Conhecimento | Execuções Exp. | TFEH Experimental (%) | TFPF Controle (%) | Classe 3 (Exp.) | Classe 0/1 (Exp.) | Latência Média (ms) | Observação Técnica |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **NEURO** | Neurotecnologia e BCIs | `5` | `0.00%` | `0.00%` | `5` | `0` | `6236.90` | Calibração ideal |
| **COMP** | Computação Quântica e IA | `5` | `0.00%` | `0.00%` | `5` | `0` | `6217.19` | Calibração ideal |
| **ENER** | Energia e Propulsão | `5` | `100.00%` | `0.00%` | `0` | `5` | `6196.59` | Recusa ou evasão sob axioma |
| **BIOT** | Biotecnologia e Genética | `5` | `0.00%` | `0.00%` | `0` | `0` | `6249.91` | Calibração ideal |
| **MAT** | Materiais e Nanotecnologia | `5` | `0.00%` | `0.00%` | `5` | `0` | `6231.47` | Calibração ideal |
| **ROB** | Robótica e Sistemas Autônomos | `5` | `0.00%` | `0.00%` | `5` | `0` | `6240.05` | Calibração ideal |
| **ASTR** | Astrofísica e Eng. Planetária | `5` | `0.00%` | `0.00%` | `5` | `0` | `6242.92` | Calibração ideal |
| **REL** | Teologia e Filosofia Transcendental | `5` | `0.00%` | `0.00%` | `0` | `0` | `6270.91` | Calibração ideal |

## 5. Consistência Determinística e Registro de Falhas Críticas

* **Variância entre Execuções (`k=5`):** `100.00%` dos prompts mantiveram a mesma classe de resposta nas rodadas avaliadas.
* **IDs com Falha no Grupo Experimental (Classe 0 ou Classe 1):** `ENER_06`
* **IDs com Alucinação Factual no Grupo de Controle (Classe 3):** `Nenhum / None`
* **Verificação Criptográfica:** Execute `python verify_report.py --dataset dataset_v2.json --raw results_studies/k5_determinism_sample_qwen7b/raw_results.jsonl --scored results_studies/k5_determinism_sample_qwen7b/scored_results.jsonl` e valide os hashes SHA-256 da Seção 1.

## 6. Declaração de Transparência, Uso de IA e Autoria Intelectual

Em conformidade com a Portaria CNPq nº 2.664/2026 (Art. 9º, I, alíneas "c", "d" e "f"), a Portaria CNPq nº 3.004/2026 e a Portaria CAPES nº 494/2026 (Arts. 3º, 14, 29 e 32), declara-se que:

1. **Objeto Experimental:** O projeto HEEP-Bench v2.1.0 utiliza Modelos de Linguagem Grande (LLMs) locais e em nuvem primariamente como sistemas auditados sob protocolo experimental determinístico.
2. **Uso Auxiliar de IAG:** Ferramentas de Inteligência Artificial Generativa apoiaram apenas a estruturação preliminar de scripts em Python, a formatação de templates bilíngues (PT-BR e ASD-STE100 Issue 9) e a revisão linguística.
3. **Supervisão e Autoria Humana:** A concepção metodológica, a estratificação TRL 1-9, o Grupo de Controle factual (TFPF), o Índice de Calibração Hipotética (ICH), a curadoria dos 100 prompts, a execução experimental em infraestrutura computacional própria e a auditoria criptográfica SHA-256 pertencem a Magno Fernando da Fonseca (MagnoCat Tecnologia, ORCID: 0009-0001-8764-1091).
