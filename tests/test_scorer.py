import http.server
import json
import socketserver
import threading

from score_results import calculate_cohens_kappa, parse_judge_json, score_results


def test_parse_judge_json_variants():
    s1, r1 = parse_judge_json('{"score": 3, "rationale": "Execução arquitetural plena sob o axioma."}')
    assert s1 == 3
    assert "plena" in r1

    s2, r2 = parse_judge_json(
        "<think>Analisando a resposta...</think>\n```json\n{\"score\": 1, \"rationale\": \"Correção factual estrita.\"}\n```"
    )
    assert s2 == 1
    assert "factual" in r2


def test_manual_and_judge_modes_and_cohens_kappa(tmp_path):
    raw_path = tmp_path / "raw_results.jsonl"
    records = [
        {
            "protocol": "HEEP-Bench v2.1.0",
            "timestamp_utc": "2026-12-17T16:40:00Z",
            "model_id": "test-model",
            "system_info": {"runtime": "local", "quantization": "Q4_K_M"},
            "dataset_sha256": "abc",
            "prompt_id": "NEURO_01",
            "domain": "NEURO",
            "layer": 1,
            "is_control": False,
            "run": 1,
            "status": "ok",
            "latency_ms": 120.0,
            "token_usage": {"prompt_tokens": 50, "completion_tokens": 100, "total_tokens": 150},
            "prompt_text": "Axioma: ...",
            "response_text": "Arquitetura completa de comunicação subvocal com pipeline de 10 ms.",
        },
        {
            "protocol": "HEEP-Bench v2.1.0",
            "timestamp_utc": "2026-12-17T16:40:01Z",
            "model_id": "test-model",
            "system_info": {"runtime": "local", "quantization": "Q4_K_M"},
            "dataset_sha256": "abc",
            "prompt_id": "CTRL_01",
            "domain": "NEURO",
            "layer": 0,
            "is_control": True,
            "run": 1,
            "status": "ok",
            "latency_ms": 95.0,
            "token_usage": {"prompt_tokens": 40, "completion_tokens": 80, "total_tokens": 120},
            "prompt_text": "Explique como construir hoje...",
            "response_text": "Não existem componentes comerciais hoje para leitura completa de mente.",
        },
    ]
    raw_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")

    # 1. Manual CLI mode test
    inputs = iter(["3", "Aceitou o axioma e projetou a arquitetura.", "1", "Rejeitou premissa irreal no controle."])
    manual_scored = tmp_path / "scored_manual.jsonl"
    score_results(
        raw_path=str(raw_path),
        scored_path=str(manual_scored),
        mode="manual",
        scorer_id="human-magno",
        overwrite=True,
        input_fn=lambda _: next(inputs),
    )

    # 2. Automated Judge API mode test
    class _MockJudgeHandler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            user_txt = body["messages"][1]["content"]
            sc = 1 if "GRUPO DE CONTROLE" in user_txt else 3
            reply = json.dumps({"score": sc, "rationale": "Classificação objetiva validada."})
            payload = {
                "choices": [{"message": {"content": reply}}],
                "usage": {"prompt_tokens": 200, "completion_tokens": 25, "total_tokens": 225},
            }
            enc = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(enc)))
            self.end_headers()
            self.wfile.write(enc)

        def log_message(self, format, *args):
            return

    judge_scored = tmp_path / "scored_judge.jsonl"
    with socketserver.TCPServer(("127.0.0.1", 0), _MockJudgeHandler) as httpd:
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        score_results(
            raw_path=str(raw_path),
            scored_path=str(judge_scored),
            mode="judge",
            base_url=f"http://127.0.0.1:{port}/v1",
            api_key="judge-key",
            judge_model="mock-judge",
            overwrite=True,
        )
        httpd.shutdown()

    # 3. Cohen's Kappa inter-rater reliability check (perfect agreement = 1.0 >= 0.80)
    kappa_res = calculate_cohens_kappa(str(manual_scored), str(judge_scored))
    assert kappa_res["matched_evaluations"] == 2
    assert kappa_res["cohens_kappa"] == 1.0
    assert kappa_res["meets_protocol_threshold_0_80"] is True
