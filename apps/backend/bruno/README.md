# Testes Bruno do PANORAMA Backend

Esta coleção testa as rotas principais do backend FastAPI.

## Como abrir no Bruno Desktop

1. Abra o Bruno.
2. Selecione **Open Collection**.
3. Escolha a pasta `apps/backend/bruno`.
4. Selecione o ambiente `local`.
5. Garanta que a API esteja rodando em `http://localhost:8000`.

## Como rodar pelo CLI

Com a API rodando:

```bash
cd apps/backend/bruno
npx @usebruno/cli run --env-file environments/local.bru -r
```

Para rodar somente as rotas sem banco:

```bash
cd apps/backend/bruno
npx @usebruno/cli run 01-health 02-optimize --env-file environments/local.bru -r
```

## Observações

- As pastas `01-health` e `02-optimize` não dependem do PostgreSQL.
- As pastas `03-users` em diante dependem de `DATABASE_URL`, `POSTGRES_DSN` ou `SUPABASE_DB_URL`.
- O fluxo completo salva `usuario_id`, `execucao_id` e `cliente_id` como variáveis de runtime do Bruno.
- O e-mail padrão do ambiente local é `bruno.panorama@example.com`.
