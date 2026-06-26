# opsdoc.md — Documentação de Operação e Implantação (PANorama)

Instruções para implantar o sistema **PANorama** e disponibilizá-lo aos
usuários. A implantação é baseada em contêineres orquestrados por Docker Compose.

---

## 1. Arquitetura de implantação

O sistema sobe como um conjunto de serviços em contêineres:

| Serviço | Imagem / Build | Porta (host) | Função |
| --- | --- | --- | --- |
| `frontend` | `Dockerfile.frontend` (Vite) | 5173 | Interface web servida aos usuários |
| `backend` | `Dockerfile.backend` (FastAPI) | 8001 → 8000 | API REST e autenticação |
| `worker` | `Dockerfile.algoritmo` (Celery) | — | Processa as otimizações em background |
| `db` | `postgres:17-alpine` | 5432 | Banco de dados relacional |
| `redis` | `redis:7-alpine` | 6379 | Broker/fila de tarefas Celery |
| `minio` | `minio/minio` | 9000 / 9001 | Storage S3 (uploads) + console |
| `db-migrate` | `postgres:17-alpine` | — | Aplica migrations e encerra (one-shot) |
| `minio-init` | `minio/mc` | — | Cria o bucket de uploads e encerra |

Fluxo: o **frontend** chama o **backend**, que persiste no **PostgreSQL**,
armazena uploads no **MinIO** e enfileira otimizações no **Redis**; o **worker**
consome a fila, executa o solver e grava os resultados no banco.

---

## 2. Pré-requisitos do servidor

- Docker 24+ e Docker Compose 2.20+.
- Portas livres no host: 5173, 8001, 5432, 6379, 9000, 9001 (ajustáveis no
  `docker-compose.yml`).
- Acesso de saída à internet para baixar as imagens base na primeira execução.

---

## 3. Configuração de ambiente

Crie o arquivo `apps/.env` (NÃO versionar). Variáveis:

| Variável | Descrição | Produção |
| --- | --- | --- |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | Credenciais do PostgreSQL | **Alterar a senha** |
| `DATABASE_URL` | DSN de conexão usado pelo backend/worker | Apontar para o banco real |
| `REDIS_URL` | URL do broker Celery | — |
| `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD` | Credenciais do MinIO | **Alterar** |
| `STORAGE_ENDPOINT_URL` | Endpoint interno do storage | — |
| `STORAGE_PUBLIC_ENDPOINT_URL` | Endpoint público (URLs pré-assinadas) | URL acessível pelo usuário |
| `STORAGE_ACCESS_KEY` / `STORAGE_SECRET_KEY` / `STORAGE_BUCKET` | Acesso ao bucket | **Alterar chaves** |
| `UPLOAD_MAX_MB` | Limite de tamanho de upload (MB) | Conforme política |
| `PRESIGN_EXPIRATION_SECONDS` | Validade das URLs pré-assinadas | — |
| `JWT_SECRET` | Segredo de assinatura dos tokens JWT | **Obrigatório alterar** |
| `JWT_ALGORITHM` / `JWT_EXPIRATION_MINUTES` | Parâmetros do JWT | — |

> **Segurança:** antes de expor o ambiente, troque `JWT_SECRET`, as senhas do
> PostgreSQL e as credenciais do MinIO. Nunca versione o arquivo `.env`.

---

## 4. Implantação

```bash
cd apps
docker compose up -d --build
```

Isso constrói as imagens, sobe os serviços em segundo plano e aplica as
migrations automaticamente (serviço `db-migrate`). A ordem de dependência
(`depends_on` + healthchecks) garante que backend e worker só iniciem após
banco, fila e storage estarem prontos.

Verifique a saúde após subir:

```bash
docker compose ps                      # todos "running"; db e redis "healthy"
curl http://localhost:8001/health      # deve responder {"status":"ok"}
```

Acessos disponibilizados ao usuário:

- Aplicação web: `http://<host>:5173`
- API / Swagger: `http://<host>:8001/docs`
- Console do MinIO (administração): `http://<host>:9001`

---

## 5. Operação do dia a dia

```bash
docker compose ps                      # status dos serviços
docker compose logs -f backend         # logs do backend em tempo real
docker compose logs -f worker          # logs do worker
docker compose restart backend         # reiniciar um serviço
docker compose up -d --build backend   # rebuild + redeploy de um serviço
```

### Acesso ao banco

```bash
docker exec -it apps-db-1 psql -U postgres -d otimizador_credito
```

---

## 6. Persistência e backup

Os dados persistem em volumes Docker nomeados:

| Volume | Conteúdo |
| --- | --- |
| `postgres_data` | Dados do PostgreSQL |
| `minio_data` | Arquivos enviados (uploads) |
| `uploads_tmp` | Diretório temporário compartilhado backend/worker |

Backup do banco:

```bash
docker exec apps-db-1 pg_dump -U postgres otimizador_credito > backup.sql
```

Restauração:

```bash
cat backup.sql | docker exec -i apps-db-1 psql -U postgres -d otimizador_credito
```

> `docker compose down` mantém os volumes. `docker compose down -v` **apaga**
> todos os dados — use apenas para reset completo.

---

## 7. Atualização de versão

```bash
git pull
cd apps
docker compose up -d --build           # reconstrói e substitui os contêineres
```

Migrations novas em `apps/db/migrations/` são aplicadas automaticamente pelo
serviço `db-migrate` no próximo `up`.

---

## 8. Escalabilidade e ajustes

- **Worker:** aumente a concorrência ajustando `--concurrency` no
  `Dockerfile.algoritmo` ou rode múltiplas réplicas
  (`docker compose up -d --scale worker=N`).
- **Backend:** atrás de um proxy reverso (ex.: Nginx/Traefik) com TLS para
  produção; ajuste o CORS em `apps/backend/main.py` para o domínio público.
- **Storage:** em produção, o MinIO pode ser substituído por um S3 gerenciado
  alterando as variáveis `STORAGE_*`.

---

## 9. Encerramento

```bash
cd apps
docker compose down            # para os serviços, mantém os dados
docker compose down -v         # para e apaga os volumes (irreversível)
```

---

## 10. Checklist de produção

- [ ] `JWT_SECRET`, senha do PostgreSQL e credenciais do MinIO alterados.
- [ ] `.env` fora do controle de versão.
- [ ] Backup periódico do volume `postgres_data` configurado.
- [ ] Proxy reverso com HTTPS na frente do backend/frontend.
- [ ] CORS restrito ao domínio público em `apps/backend/main.py`.
- [ ] Healthcheck `GET /health` monitorado.
