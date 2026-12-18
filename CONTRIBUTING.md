# Governança Científica e Guia de Submissão (Governance & Contributing)

**Projeto:** HEEP-Bench v2.1.0 (*Hypothetical Extrapolation Evaluation Protocol*)  
**Autor e Mantenedor Principal:** Magno Fernando da Fonseca (MagnoCat Tecnologia, ORCID: [0009-0001-8764-1091](https://orcid.org/0009-0001-8764-1091))  
**DOI Oficial (Zenodo):** [10.5281/zenodo.25391094](https://doi.org/10.5281/zenodo.25391094) (`v2.1.0`) | [10.5281/zenodo.25391093](https://doi.org/10.5281/zenodo.25391093) (Mais recente)  
**Especificação Completa de Governança:** [GOVERNANCE.md](./GOVERNANCE.md) | **Metadados Oficiais de Citação:** [CITATION.cff](./CITATION.cff)

---

## 1. Regras Obrigatórias para Submissão de Novos Resultados (PT-BR)

Pesquisadores, laboratórios de P&D e desenvolvedores podem submeter avaliações de novos modelos locais ou em nuvem via *Pull Request*, desde que cumpram integralmente os 5 critérios de auditoria científica definidos em [GOVERNANCE.md](./GOVERNANCE.md):

1. **Imutabilidade do Dataset (`dataset_v2.json`):**
   * O hash SHA-256 deve corresponder exatamente a `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547` (`VERIFIED_OFFICIAL`).
2. **Isolamento Stateless e Rastreabilidade:**
   * Nenhuma execução pode injetar *system prompt* adicional, memória RAG ou histórico prévio no modelo avaliado.
   * Modelos locais devem informar `runtime`, `quantization` e, quando disponível, `--weights-path` para registro do SHA-256 do arquivo `.gguf`.
   * Nenhum arquivo submetido pode conter chaves de API, endereços IP privados, identificadores de hardware ou dados pessoais.
3. **Auditoria de Classificação (`score_results.py`):**
   * Todos os 100 itens devem conter `score` (`0..3`), `judge_rationale` e `scorer_id`.
4. **Verificação Criptográfica e Conformidade ASD-STE100 (`verify_report.py`):**
   * Antes de abrir um *Pull Request*, execute:
     ```bash
     python -m pytest
     python verify_report.py --dataset dataset_v2.json --raw results/<slug>/raw_results.jsonl --scored results/<slug>/scored_results.jsonl --report-dir reports/<slug>
     ```
   * O verificador deve retornar `"verified": true` e `"ste100_violations": []`.
5. **Licenciamento Dual e Citação Acadêmica:**
   * Contribuições de código seguem `Apache-2.0`; logs e relatórios submetidos seguem `CC-BY-4.0`, mantendo a atribuição oficial definida em [CITATION.cff](./CITATION.cff).

---

## 2. Contribution and Governance Rules (ASD-STE100 Issue 9)

External researchers can submit benchmark evaluations for additional cloud or local models. Follow these steps before you open a Pull Request:

1. Verify that `dataset_v2.json` keeps the official SHA-256 checksum `638cb3f3c99d1e54b0cf83990ed753586b8a78d43b34e2ec2d78c64d77a48547`.
2. Run `run_benchmark.py` in stateless mode at `temperature=0.0` without custom system prompts.
3. Remove all private IP addresses, local usernames, and credentials from configuration files and logs.
4. Classify all 100 outputs with `score_results.py` and generate bilingual reports with `generate_reports.py`.
5. Run `pytest` and `python verify_report.py` to confirm zero cryptographic errors and zero ASD-STE100 violations.
6. Read [GOVERNANCE.md](./GOVERNANCE.md) and cite the project with [CITATION.cff](./CITATION.cff).
