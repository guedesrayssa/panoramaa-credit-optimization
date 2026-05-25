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

## Escopo de segurança

Rotas que consultam execuções, resultados, dashboard e exports exigem `usuario_id` para validar a propriedade dos dados. As views `execucao_mais_recente` e `resultados_ultima_execucao` são sempre filtradas por usuário.
