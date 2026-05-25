# PANorama — Backend

Skeleton de backend em FastAPI para o projeto PANorama.

## Pré-requisitos

- Python 3.10+ (recomendado 3.12+)

## Setup

Os comandos abaixo assumem que você está na **raiz do repositório** (`g05/`).

```bash
python -m venv apps/backend/.venv
source apps/backend/.venv/bin/activate
pip install -r apps/backend/requirements.txt
```

Copie o template de variáveis de ambiente, se for usar:

```bash
cp apps/backend/.env.example apps/backend/.env
```

## Executar

```bash
uvicorn apps.backend.main:app --reload --port 8000
```

- Healthcheck: http://localhost:8000/health
- Swagger UI: http://localhost:8000/docs

## Rotas de fila (Celery)

- `POST /api/v1/optimize` -> enfileira a otimizacao (retorna `task_id`).
- `GET /api/v1/optimize/tasks/{task_id}` -> status/resultados da task.
- `DELETE /api/v1/optimize/tasks/{task_id}` -> revoga a task (parametro opcional `terminate=true`).
- `POST /api/v1/optimize/queue/pause` -> pausa o consumo da fila.
- `POST /api/v1/optimize/queue/resume` -> retoma o consumo da fila.

## Testes

```bash
pytest apps/backend/tests/ -v
```

## Estrutura

```
apps/backend/
├── main.py            # app factory + entrypoint do uvicorn
├── core/              # config (pydantic-settings) e logging
├── routers/           # endpoints
├── schemas/           # modelos pydantic de request/response
└── tests/             # testes do backend
```
