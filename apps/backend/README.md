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

## Rodar

A partir da raiz do repositório:

```bash
uvicorn apps.backend.main:app --reload
```

Endpoints úteis:

- Healthcheck: `GET http://localhost:8000/health`
- Swagger UI: `http://localhost:8000/docs`

Rotas de fila (Celery):

- `POST /api/v1/optimize` -> enfileira e retorna `task_id`.
- `GET /api/v1/optimize/tasks/{task_id}` -> status e resultado da task.
- `DELETE /api/v1/optimize/tasks/{task_id}` -> revoga task (`terminate=true` opcional).
- `POST /api/v1/optimize/queue/pause` -> pausa consumo da fila.
- `POST /api/v1/optimize/queue/resume` -> retoma consumo da fila.

## Testes com Bruno

A coleção Bruno fica em `apps/backend/bruno`.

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

