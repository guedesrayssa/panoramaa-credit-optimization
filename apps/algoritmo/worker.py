"""Configuração do worker Celery do pacote de otimização.

Este módulo é responsável por:
- Instanciar a aplicação Celery (broker e backend de resultados via Redis).
- Definir a fila padrão e os serializadores JSON usados pelas tarefas.
- Registrar as tarefas do pacote ao iniciar o worker (import de ``tasks``).

A URL do Redis é lida da variável de ambiente ``REDIS_URL`` (com fallback
para o serviço ``redis`` do ambiente de contêineres).
"""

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
