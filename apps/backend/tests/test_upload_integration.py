"""Teste de integração do fluxo de upload para MinIO e otimização.

Exercita o caminho completo contra um backend real: criação de usuário,
presign de upload, envio do CSV ao storage, confirmação/validação e disparo
de uma otimização, aguardando a conclusão da tarefa.

Note:
    Só executa quando RUN_UPLOAD_INTEGRATION=1; requer a stack rodando em
    UPLOAD_TEST_BASE_URL (padrão http://localhost:8001).
"""

import os
import time
from uuid import uuid4

import httpx
import pytest

RUN_FLAG = os.getenv("RUN_UPLOAD_INTEGRATION")
BASE_URL = os.getenv("UPLOAD_TEST_BASE_URL", "http://localhost:8001")

pytestmark = pytest.mark.skipif(RUN_FLAG != "1", reason="RUN_UPLOAD_INTEGRATION!=1")


def _build_csv(rows: int = 20) -> str:
    """Gera um corpo CSV de teste com o número de linhas informado.

    Args:
        rows (int, optional): Quantidade de linhas de clientes. Defaults to 20.

    Returns:
        str: Conteúdo CSV (com cabeçalho) pronto para upload.
    """
    header = "token,pd_produto,score_propensao_contrato,capacidade_pagamento,flag_filtros\n"
    lines = []
    for i in range(rows):
        lines.append(f"{1000+i},0.45,0.7,1000,0")
    return header + "\n".join(lines) + "\n"


def test_upload_to_minio_and_optimize():
    """Verifica o fluxo ponta a ponta de upload ao MinIO e otimização até a conclusão da tarefa."""
    email = f"bruno.upload.{uuid4().hex[:8]}@example.com"

    with httpx.Client(timeout=60.0) as client:
        user_resp = client.post(
            f"{BASE_URL}/api/v1/users",
            json={"nome": "Upload Test", "email": email},
        )
        assert user_resp.status_code in {200, 201}
        usuario_id = user_resp.json()["usuario_id"]

        csv_body = _build_csv()
        size_bytes = len(csv_body.encode("utf-8"))
        presign_resp = client.post(
            f"{BASE_URL}/api/v1/uploads/presign",
            json={
                "usuario_id": usuario_id,
                "file_name": "upload.csv",
                "content_type": "text/csv",
                "size_bytes": size_bytes,
            },
        )
        assert presign_resp.status_code == 201
        presign = presign_resp.json()

        put_resp = client.put(
            presign["upload_url"],
            content=csv_body.encode("utf-8"),
            headers={"Content-Type": "text/csv"},
        )
        assert put_resp.status_code in {200, 204}

        confirm_resp = client.post(
            f"{BASE_URL}/api/v1/uploads/confirm",
            json={"usuario_id": usuario_id, "file_id": presign["file_id"]},
        )
        assert confirm_resp.status_code == 200
        assert confirm_resp.json()["status"] == "validated"

        optimize_resp = client.post(
            f"{BASE_URL}/api/v1/optimize",
            json={
                "usuario_id": usuario_id,
                "dataset": "file",
                "file_id": presign["file_id"],
                "lgd": 0.8,
                "pd_ref": 0.08,
                "pd_fin_ref": 0.02,
            },
        )
        assert optimize_resp.status_code in {202, 409}
        task_id = optimize_resp.json()["task_id"]

        status = None
        for _ in range(20):
            status_resp = client.get(f"{BASE_URL}/api/v1/optimize/tasks/{task_id}")
            assert status_resp.status_code == 200
            status = status_resp.json()["status"]
            if status == "SUCCESS":
                result = status_resp.json()["result"]
                assert result and "summary" in result
                return
            if status in {"FAILURE", "REVOKED"}:
                pytest.fail(f"Task falhou com status {status}")
            time.sleep(1)

        pytest.fail(f"Timeout aguardando task: {status}")
