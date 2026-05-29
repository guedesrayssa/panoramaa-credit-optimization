import os

from celery import Celery

broker_url = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery("algoritmo", broker=broker_url, backend=broker_url)
celery_app.conf.update(
	task_default_queue="otimizacao",
	task_serializer="json",
	result_serializer="json",
	accept_content=["json"],
)

# Ensure tasks are registered when the worker starts
from . import tasks  # noqa: F401
