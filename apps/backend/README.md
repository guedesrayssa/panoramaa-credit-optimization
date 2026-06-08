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

A partir da raiz do repositório:

```bash
uvicorn apps.backend.main:app --reload
```

Observacao:
- No Docker, a API publica em `http://localhost:8001` (porta externa).

Endpoints úteis:

- Healthcheck: `GET http://localhost:8000/health`
- Swagger UI: `http://localhost:8000/docs`

Rotas de fila (Celery):

- `POST /api/v1/optimize` -> enfileira e retorna `task_id`.
- `GET /api/v1/optimize/tasks/{task_id}` -> status e resultado da task.
- `DELETE /api/v1/optimize/tasks/{task_id}` -> revoga task (`terminate=true` opcional).
- `POST /api/v1/optimize/queue/pause` -> pausa consumo da fila.
- `POST /api/v1/optimize/queue/resume` -> retoma consumo da fila.

Rotas de upload:

- `POST /api/v1/uploads/presign` -> gera URL pre-assinada.
- `POST /api/v1/uploads/confirm` -> confirma upload e valida formato/tamanho.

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

Criar usuário:

```json
{
  "nome": "Joana Silva",
  "email": "joana@example.com"
}
```

Criar execução:

```json
{
  "usuario_id": 1,
  "parametros": {
    "mock_total_clientes": 10,
    "lgd": 0.8
  },
  "base_origem": "base_ref_M2_v2.parquet",
  "base_hash": "sha256-exemplo"
}
```

Gerar URL pre-assinada:

```json
{
  "usuario_id": 1,
  "file_name": "base_ref.csv",
  "content_type": "text/csv",
  "size_bytes": 1048576
}
```

Confirmar upload:

```json
{
  "usuario_id": 1,
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1"
}
```

Enfileirar otimizacao com arquivo:

```json
{
  "usuario_id": 1,
  "dataset": "file",
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "lgd": 0.8,
  "pd_ref": 0.08,
  "pd_fin_ref": 0.02
}
```

Regras importantes:
- `dataset="file"` exige `file_id` validado.
- Arquivos acima de `UPLOAD_MAX_MB` sao rejeitados.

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

Unitarios (rotas de fila):

```bash
pytest apps/backend/tests/test_optimize.py -v
```

E2E (upload + fila + MinIO):

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

Marcar execução como concluída:

```json
{
  "usuario_id": 1
}
```

Marcar execução como falha:

```json
{
  "usuario_id": 1,
  "mensagem_erro": "Erro ao processar a base de entrada"
}
```

