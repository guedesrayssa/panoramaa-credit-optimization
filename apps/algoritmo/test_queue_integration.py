"""Teste de integração da fila Celery de otimização.

Verifica que o worker processa múltiplas requisições enfileiradas em paralelo
e retorna resumos válidos para cada uma.

Note:
    Só executa quando RUN_CELERY_INTEGRATION=1, com Redis e worker ativos
    (REDIS_URL, padrão redis://localhost:6379/0).
"""

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apps.algoritmo.worker import celery_app


@pytest.mark.integration
def test_queue_processes_two_requests():
    """Verifica que duas tarefas enfileiradas são processadas e retornam resumos com clientes."""
    if os.getenv("RUN_CELERY_INTEGRATION") != "1":
        pytest.skip("Defina RUN_CELERY_INTEGRATION=1 e suba redis/worker para executar.")

    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    celery_app.conf.broker_url = redis_url
    celery_app.conf.result_backend = redis_url

    payload_1 = {"dataset": "mock", "user_id": 101}
    payload_2 = {"dataset": "mock", "user_id": 202}

    r1 = celery_app.send_task("algoritmo.run_optimization", args=[payload_1], queue="otimizacao")
    r2 = celery_app.send_task("algoritmo.run_optimization", args=[payload_2], queue="otimizacao")

    res1 = r1.get(timeout=60)
    res2 = r2.get(timeout=60)

    assert "summary" in res1
    assert "summary" in res2
    assert res1["summary"]["total_clientes"] >= 1
    assert res2["summary"]["total_clientes"] >= 1
