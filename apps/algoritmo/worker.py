import os

from celery import Celery

broker_url = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery("algoritmo", broker=broker_url, backend=broker_url)
celery_app.conf.task_default_queue = "otimizacao"
