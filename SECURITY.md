# Política de Segurança e Integridade Criptográfica (Security Policy)

## 1. Escopo de Segurança e Verificação (PT-BR)

O **HEEP-Bench v2.1.0** foi projetado com arquitetura minimalista baseada exclusivamente na biblioteca padrão do Python 3.10+ para reduzir a superfície de ataque de cadeia de suprimentos (*supply-chain attacks*) e garantir auditoria determinística:

* **Isolamento Anti-Prompt-Injection no Juiz:** As saídas dos modelos avaliados são encapsuladas em delimitadores `<evaluated_response>` com instruções explícitas de bloqueio contra sequestro de rubrica (*judge hijacking*).
* **Sanitização Automática de Endpoints:** O runner omite endereços IPv4 de redes privadas e VPNs nos arquivos `environment_config.json` e `raw_results.jsonl`.
* **Auditoria Criptográfica SHA-256:** Qualquer adulteração no `dataset_v2.json` ou nos logs invalida a verificação em `verify_report.py`.

### Versões Suportadas

| Versão | Suporte de Segurança e Integridade |
| :--- | :---: |
| `2.1.x` | Ativo |
| `< 2.1.0` | Encerrado |

### Relato Responsável de Vulnerabilidades

Para relatar falhas de segurança, injeção no classificador ou inconsistências de verificação criptográfica, utilize o recurso **Private Vulnerability Reporting (Security Advisories)** na aba **Security** deste repositório no GitHub, evitando expor detalhes exploráveis em *Issues* públicas antes da correção.

---

## 2. Security and Verification Policy (ASD-STE100 Issue 9)

HEEP-Bench v2.1.0 uses only the Python 3.10+ standard library at runtime. This design prevents third-party dependency vulnerabilities.

1. Never commit API keys, bearer tokens, private IP addresses, or personal data to this repository.
2. Run `python verify_report.py` to validate all SHA-256 hashes before accepting external benchmark logs.
3. Report security vulnerabilities privately through GitHub Security Advisories on this repository.
