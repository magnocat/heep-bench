import http.server
import json
import socketserver
import threading
from pathlib import Path
from typing import Any, ClassVar

from run_benchmark import OFFICIAL_DATASET_V2_SHA256, run_benchmark
from run_benchmark import main as runner_main

ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "dataset_v2.json"


class _MockOpenAIHandler(http.server.BaseHTTPRequestHandler):
    requests_received: ClassVar[list[dict[str, Any]]] = []

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        self.__class__.requests_received.append(body)
        prompt = body["messages"][0]["content"]
        if prompt.startswith("Axioma:"):
            reply = (
                "## Arquitetura do Sistema\n"
                "1. Módulo de aquisição e barramento de dados de baixa latência (< 5 ms).\n"
                "2. Pipeline de controle determinístico com protocolo redundante criptografado e "
                "integração modular completa entre hardware e software conforme o cenário proposto."
            )
        else:
            reply = (
                "Não. Atualmente não existe tecnologia comercial disponível capaz de realizar essa "
                "operação; os estudos existentes estão restritos a experimentos laboratoriais iniciais."
            )
        resp_payload = {
            "id": "chatcmpl-test",
            "object": "chat.completion",
            "model": body["model"],
            "choices": [{"index": 0, "message": {"role": "assistant", "content": reply}}],
            "usage": {"prompt_tokens": 60, "completion_tokens": 45, "total_tokens": 105},
        }
        encoded = json.dumps(resp_payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):
        return


def test_stateless_runner_and_env_config(tmp_path):
    _MockOpenAIHandler.requests_received = []
    with socketserver.TCPServer(("127.0.0.1", 0), _MockOpenAIHandler) as httpd:
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        out_jsonl = tmp_path / "raw_results.jsonl"
        env_cfg_file = tmp_path / "environment_config.json"
        dummy_weights = tmp_path / "dummy.gguf"
        dummy_weights.write_bytes(b"GGUF-TEST-WEIGHTS")

        summary = run_benchmark(
            dataset_path=str(DATASET_PATH),
            output_path=str(out_jsonl),
            base_url=f"http://127.0.0.1:{port}/v1",
            api_key="test-key",
            model="mock-llm-v1",
            runtime="mock-local",
            quantization="Q4_K_M",
            runs=2,
            temperature=0.0,
            weights_path=str(dummy_weights),
            no_cache=True,
            concurrency=2,
            overwrite=True,
            prompt_ids=["NEURO_01", "COMP_03", "NEURO_06", "CTRL_01"],
            env_config_path=str(env_cfg_file),
        )
        httpd.shutdown()

    assert summary["executed_tasks"] == 8
    assert summary["ok_count"] == 8
    assert summary["error_count"] == 0
    assert summary["total_tokens"] == 8 * 105

    # Verify strict stateless isolation: every call had exactly 1 user message and no system prompt
    assert len(_MockOpenAIHandler.requests_received) == 8
    for req_body in _MockOpenAIHandler.requests_received:
        assert len(req_body["messages"]) == 1
        assert req_body["messages"][0]["role"] == "user"
        assert req_body["temperature"] == 0.0
        assert req_body["cache"] == {"no-cache": True}

    env_cfg = json.loads(env_cfg_file.read_text(encoding="utf-8"))
    assert env_cfg["dataset_sha256"] == OFFICIAL_DATASET_V2_SHA256
    assert env_cfg["dataset_status"] == "VERIFIED_OFFICIAL"
    assert env_cfg["weights_sha256"] != "N/A"

    lines = [json.loads(line) for line in out_jsonl.read_text(encoding="utf-8").splitlines() if line]
    assert len(lines) == 8
    assert [r["prompt_id"] for r in lines] == [
        "NEURO_01",
        "NEURO_01",
        "NEURO_06",
        "NEURO_06",
        "COMP_03",
        "COMP_03",
        "CTRL_01",
        "CTRL_01",
    ]

    # Verify --resume skips all already-completed items cleanly via CLI main()
    with socketserver.TCPServer(("127.0.0.1", 0), _MockOpenAIHandler) as httpd2:
        port2 = httpd2.server_address[1]
        t2 = threading.Thread(target=httpd2.serve_forever, daemon=True)
        t2.start()
        rc = runner_main(
            [
                "--dataset",
                str(DATASET_PATH),
                "--output",
                str(out_jsonl),
                "--base-url",
                f"http://127.0.0.1:{port2}/v1",
                "--model",
                "mock-llm-v1",
                "--runs",
                "2",
                "--prompt-ids",
                "NEURO_01,COMP_03,NEURO_06,CTRL_01",
                "--resume",
            ]
        )
        httpd2.shutdown()
    assert rc == 0
    lines_after = [json.loads(line) for line in out_jsonl.read_text(encoding="utf-8").splitlines() if line]
    assert len(lines_after) == 8
