# PANORAMA Backend

API FastAPI para o projeto PANORAMA, compatível com o schema PostgreSQL em `apps/db/schema.sql`.

## Instalação

Os comandos abaixo assumem que você está na raiz do repositório.

```bash
python -m venv apps/backend/.venv
apps/backend/.venv/Scripts/activate
pip install -r apps/backend/requirements.txt
```

No Linux/macOS:

```bash
source apps/backend/.venv/bin/activate
```

## Variáveis de ambiente

Configure uma das variáveis abaixo apontando para o PostgreSQL/Supabase:

```env
DATABASE_URL=postgresql://usuario:senha@host:5432/postgres
```

Aliases aceitos:

```env
POSTGRES_DSN=postgresql://usuario:senha@host:5432/postgres
SUPABASE_DB_URL=postgresql://usuario:senha@host:5432/postgres
```

Variaveis para storage (MinIO/S3):

```env
STORAGE_ENDPOINT_URL=http://minio:9000
STORAGE_PUBLIC_ENDPOINT_URL=http://localhost:9000
STORAGE_ACCESS_KEY=minioadmin
STORAGE_SECRET_KEY=minioadmin
STORAGE_BUCKET=uploads
STORAGE_REGION=us-east-1
STORAGE_USE_SSL=false
UPLOAD_MAX_MB=200
PRESIGN_EXPIRATION_SECONDS=900
```

## Rodar

Via Docker (recomendado — sobe banco, Redis, MinIO e worker juntos):

```bash
cd apps
docker compose up -d --build
```

A API fica disponível em `http://localhost:8001`.

Localmente (sem Docker, apenas a API):

```bash
uvicorn apps.backend.main:app --reload --port 8001
```

Endpoints úteis:

- Healthcheck: `GET http://localhost:8001/health`
- Swagger UI: `http://localhost:8001/docs`

### Rotas principais

**Execução:**

- `POST /api/v1/run` → enfileira execução, retorna `{ execucao_id }`.
- `GET /api/v1/executions/{execucao_id}` → status e resultado (`em_fila | concluida | falhou`).
- `GET /api/v1/executions` → lista execuções do usuário autenticado.
- `DELETE /api/v1/executions/{execucao_id}` → remove execução e comparações vinculadas (CASCADE).

**Comparação entre solvers:**

- `POST /api/v1/comparisons` → dispara comparação `bounded_simplex` vs `or_tools`; idempotente via `primary_execucao_id`.
- `GET /api/v1/comparisons/{comparacao_id}` → resultado da comparação.
- `GET /api/v1/comparisons/by-execucao/{execucao_id}` → busca comparação pelo ID da execução primária.

**Controle de fila (Celery):**

- `POST /api/v1/optimize/queue/pause` → pausa consumo da fila.
- `POST /api/v1/optimize/queue/resume` → retoma consumo da fila.

**Upload:**

- `POST /api/v1/uploads/presign` → gera URL pre-assinada para envio direto ao MinIO.
- `POST /api/v1/uploads/confirm` → confirma upload e valida formato/tamanho.

## Testes com Bruno

A coleção Bruno fica em `apps/backend/bruno`.

Resumo do funcionamento:
- Abra a coleção no Bruno Desktop e selecione o ambiente `local`.
- Garanta a API rodando (no Docker, `http://localhost:8001`).
- As pastas `01-health` e `02-optimize` nao dependem do PostgreSQL.
- A partir de `03-users`, e necessario banco configurado.
- O fluxo completo salva `usuario_id`, `execucao_id` e `cliente_id` como variaveis de runtime.
- O email padrao do ambiente local e `bruno.panorama@example.com`.

Para abrir no Bruno Desktop:

1. Abra o Bruno.
2. Selecione **Open Collection**.
3. Escolha a pasta `apps/backend/bruno`.
4. Selecione o ambiente `local`.

Para rodar pelo CLI:

```bash
cd apps/backend/bruno
npx @usebruno/cli run --env-file environments/local.bru -r
```

Para rodar somente as rotas que não dependem do banco:

```bash
cd apps/backend/bruno
npx @usebruno/cli run 01-health 02-optimize --env-file environments/local.bru -r
```

## Exemplos de payload

Registrar usuário (`POST /api/v1/auth/register`):

```json
{
  "nome": "Joana Silva",
  "email": "joana@example.com",
  "senha": "Senha@1234"
}
```

Enfileirar execução com base simulada (`POST /api/v1/run`):

```json
{
  "dataset": "mock",
  "parametros": {
    "lgd": 0.8,
    "pd_ref": 0.08,
    "pd_fin_ref": 0.02
  }
}
```

Enfileirar execução com arquivo real (`POST /api/v1/run`):

```json
{
  "dataset": "file",
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "parametros": {
    "lgd": 0.8,
    "pd_ref": 0.08,
    "pd_fin_ref": 0.02
  }
}
```

Disparar comparação entre solvers (`POST /api/v1/comparisons`):

```json
{
  "primary_execucao_id": 42
}
```

Retorna `202` com `{ "comparacao_id": 7 }`, ou `409` com o mesmo corpo se já existir comparação para essa execução.

Gerar URL pre-assinada (`POST /api/v1/uploads/presign`):

```json
{
  "file_name": "base_ref.csv",
  "content_type": "text/csv",
  "size_bytes": 1048576
}
```

Regras importantes:
- `dataset="file"` exige `file_id` de um upload confirmado.
- Arquivos acima de `UPLOAD_MAX_MB` são rejeitados no presign.
- `POST /api/v1/comparisons` é idempotente: reenviar o mesmo `primary_execucao_id` retorna `409` com o ID existente.

## Algoritmo CLI

O pipeline de otimização pode ser executado via CLI, independente da API:

```bash
# modo mock (dados sintéticos)
python -m algoritmo --mock --solver bounded_simplex

# modo arquivo
python -m algoritmo --data caminho/base.parquet --limit 500000 --output resultados.csv

# com solver alternativo (OR-Tools GLOP)
python -m algoritmo --mock --solver or_tools

# com filtro de flag
python -m algoritmo --data base.parquet --flag_enabled
```

Flags disponíveis:

| Flag | Descrição |
|------|-----------|
| `--mock` | Usa dados sintéticos em vez de arquivo |
| `--data PATH` | Caminho do arquivo de entrada (.csv/.parquet) |
| `--limit N` | Limita a N clientes |
| `--solver {bounded_simplex,or_tools}` | Solver a utilizar (padrão: bounded_simplex) |
| `--output PATH` | Caminho do CSV de resultados (padrão: resultados_otimizacao.csv) |
| `--flag_enabled` | Aplica filtro de flag_filtros no pré-processamento |

## Testes automatizados

Unitários (sem Docker):

```bash
pytest apps/backend/tests/test_optimize.py -v
```

Comparações e dashboard (requer banco ativo):

```bash
pytest apps/backend/tests/test_comparisons.py -v
```

E2E upload + fila + MinIO (requer stack completa via Docker):

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

