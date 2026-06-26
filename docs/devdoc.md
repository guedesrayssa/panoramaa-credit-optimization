# devdoc.md — Documentação de Desenvolvimento (PANorama)

Guia para configurar o ambiente, baixar o código, executar e testar as
aplicações do projeto **PANorama** (otimizador de limites de crédito).

---

## 1. Visão geral das aplicações

O sistema é composto por três aplicações, todas em `apps/`:

| Aplicação          | Pasta            | Tecnologia              | Função                                    |
| ------------------ | ---------------- | ----------------------- | ----------------------------------------- |
| Backend            | `apps/backend`   | FastAPI (Python)        | API REST, autenticação, orquestração      |
| Worker / Algoritmo | `apps/algoritmo` | Celery + solver próprio | Executa a otimização (Simplex / OR-Tools) |
| Frontend           | `apps/frontend`  | Vite + React            | Interface web                             |

Dependências de infraestrutura (provisionadas via Docker): **PostgreSQL**
(persistência), **Redis** (fila Celery) e **MinIO** (storage S3 para uploads).

---

## 2. Pré-requisitos

| Ferramenta     | Versão mínima | Observação                                                |
| -------------- | ------------- | --------------------------------------------------------- |
| Git            | 2.30+         | Clonar o repositório                                      |
| Docker         | 24+           | Forma recomendada de rodar tudo                           |
| Docker Compose | 2.20+         | Incluído no Docker Desktop                                |
| Node.js        | 18+           | Apenas para desenvolvimento local do frontend             |
| Python         | 3.10+         | Apenas para execução/depuração local do backend ou da CLI |

---

## 3. Clonar o projeto

```bash
git clone <url-do-repositorio>
cd <repositorio>
```

---

## 4. Configurar variáveis de ambiente

Crie o arquivo `apps/.env` (não versionado — está no `.gitignore`):

```env
POSTGRES_DB=otimizador_credito
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
DATABASE_URL=postgresql://postgres:postgres@db:5432/otimizador_credito
REDIS_URL=redis://redis:6379/0
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin
STORAGE_ENDPOINT_URL=http://minio:9000
STORAGE_PUBLIC_ENDPOINT_URL=http://localhost:9000
STORAGE_ACCESS_KEY=minioadmin
STORAGE_SECRET_KEY=minioadmin
STORAGE_BUCKET=uploads
STORAGE_REGION=us-east-1
STORAGE_USE_SSL=false
UPLOAD_MAX_MB=300
PRESIGN_EXPIRATION_SECONDS=900
JWT_SECRET=super-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440
```

> Os hostnames `db`, `redis` e `minio` resolvem dentro da rede do Docker
> Compose. Para rodar uma aplicação Python fora do Docker, troque-os por
> `localhost` (as configurações de `launch.json` já fazem essa substituição).

---

## 5. Executar (forma recomendada: Docker Compose)

```bash
cd apps
docker compose up -d --build
```

Sobe backend, worker, frontend, PostgreSQL, Redis e MinIO. As migrations do
banco são aplicadas automaticamente pelo serviço `db-migrate`.

Acessos:

- Frontend: <http://localhost:5173>
- API (Swagger): <http://localhost:8001/docs>
- Healthcheck: `GET http://localhost:8001/health`
- Console do MinIO: <http://localhost:9001>

Parar a stack:

```bash
docker compose down          # mantém os dados
docker compose down -v       # reset completo (apaga volumes)
```

---

## 6. Executar pelo VS Code (botão Run)

O repositório inclui `.vscode/` pré-configurado:

- **Stack completa:** `Ctrl+Shift+B` → tarefa **Stack completa (Docker Compose up)**.
- **Aplicações individuais (F5):** painel _Run and Debug_ com as configurações
  Backend (FastAPI), Worker (Celery), Algoritmo CLI (mock), Frontend (Vite) e o compound Sistema completo.

As configurações Python (F5) exigem um interpretador com as dependências
instaladas (ver seção 7). A tarefa de Docker Compose não exige nada além do Docker.

---

## 7. Desenvolvimento local sem Docker (opcional)

### 7.1 Backend / Worker (Python)

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r apps/backend/requirements.txt

# É necessário ter PostgreSQL, Redis e MinIO acessíveis em localhost.
# Suba apenas a infra com: cd apps && docker compose up -d db redis minio minio-init

# Backend (a partir da raiz do repositório):
uvicorn apps.backend.main:app --reload --port 8000

# Worker (a partir da raiz do repositório):
celery -A apps.algoritmo.worker.celery_app worker --loglevel=info -Q otimizacao
```

### 7.2 CLI do algoritmo (sem infra)

A CLI roda de forma isolada com dados mock:

```bash
cd apps
pip install -r algoritmo/requirements.txt
python -m algoritmo --mock                          # dados simulados
python -m algoritmo --data base.parquet --limit 500 # base real
python -m algoritmo --mock --solver or_tools        # solver alternativo
python -m algoritmo --mock --output resultados.csv  # exportar CSV
```

### 7.3 Frontend

```bash
cd apps/frontend
npm install
npm run dev          # http://localhost:5173 (requer backend em :8001)
```

---

## 8. Testes

### 8.1 Backend (pytest)

```bash
# a partir da raiz do repositório
pytest apps/backend/tests -v
```

### 8.2 Algoritmo (pytest)

```bash
pytest apps/algoritmo -v
```

Os testes marcados com `@pytest.mark.integration` exigem Redis + worker ativos.

### 8.3 Frontend

```bash
cd apps/frontend
npm run test          # unitários (Vitest) — mockam a API, sem Docker
npm run test:e2e      # end-to-end (Playwright) — requer a stack completa ativa
```

---

## 9. Estrutura do código

```
apps/
├── algoritmo/      # solver (Simplex próprio + OR-Tools), preprocess, postprocess, CLI, worker Celery
│   └── solvers/    # implementações de solver (base, bounded_simplex, or_tools, factory)
├── backend/        # FastAPI: routers, services, repositories, schemas, core (auth/config/db)
├── frontend/       # React: pages, components, services
├── db/             # schema.sql e migrations
├── docker-compose.yml
├── Dockerfile.backend / Dockerfile.algoritmo / Dockerfile.frontend
├── pytest.ini      # configuração do pytest (rootdir do projeto)
└── .env            # variáveis de ambiente (não versionado)
```

O padrão de documentação de código adotado no projeto está descrito em
`DOCUMENTATION_STYLE.md` (docstrings Google Style para Python, JSDoc para o frontend).

---

## 10. Solução de problemas

| Sintoma                                              | Causa provável                   | Ação                                                                        |
| ---------------------------------------------------- | -------------------------------- | --------------------------------------------------------------------------- |
| `ModuleNotFoundError: fastapi/numpy` ao rodar via F5 | venv sem dependências            | Instale os `requirements.txt` (seção 7) ou use o Docker Compose             |
| Backend sobe mas falha ao conectar no banco          | infra não está de pé / hostnames | Suba a infra (`docker compose up -d db redis minio`) e use URLs `localhost` |
| Porta 5173/8001/9000 ocupada                         | outro processo usando a porta    | Pare o processo conflitante ou ajuste as portas no `docker-compose.yml`     |
| Imports `apps.*` marcados como erro no editor        | extraPaths não aplicados         | Confirme que `.vscode/settings.json` está ativo e recarregue a janela       |
