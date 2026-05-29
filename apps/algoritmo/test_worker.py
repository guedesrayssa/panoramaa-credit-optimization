import os

import pytest
import redis

from apps.algoritmo.worker import celery_app


def test_celery_task_registered():
    assert "algoritmo.run_optimization" in celery_app.tasks


def test_celery_task_eager_executes_mock():
    celery_app.conf.update(task_always_eager=True, task_eager_propagates=True)

    result = celery_app.tasks["algoritmo.run_optimization"].delay({"dataset": "mock"})
    payload = result.get(timeout=30)

    assert "summary" in payload
    assert "clients" in payload
    assert payload["summary"]["total_clientes"] >= 1
    assert len(payload["clients"]) == payload["summary"]["total_clientes"]


def test_redis_available_when_configured():
    redis_url = os.getenv("REDIS_URL")
    if not redis_url:
        pytest.skip("REDIS_URL nao configurado.")

    client = redis.from_url(redis_url, decode_responses=True)
    assert client.ping() is True
