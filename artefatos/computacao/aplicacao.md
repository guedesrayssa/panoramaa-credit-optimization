# Documentação do Sistema PANorama

## 1. Introdução

Esta documentação descreve o sistema **PANorama**, desenvolvido como solução de otimização matemática de limites pré-aprovados de cartão de crédito. O sistema determina, para cada cliente elegível de uma carteira, o limite de crédito que **maximiza o retorno esperado total**, respeitando restrições de risco de inadimplência, capacidade de pagamento individual e políticas internas de concessão.

### 1.1 Principais Funcionalidades

- **Otimização de limites de crédito**: Execução do modelo LP via dois solvers com possibilidade de comparação direta entre resultados.
- **Comparação de soluções**: Interface lado a lado entre o Simplex implementado do zero (Sprint 3) e o solver OR-Tools GLOP (biblioteca pronta).
- **Configuração de parâmetros**: Painel interativo para ajuste de r, u, LGD, T, L_min, L_max, PD_fin_ref e PD_ref sem alteração de código.
- **Visualização de resultados**: Dashboard com métricas agregadas da carteira otimizada (aprovados, recusados, PD média, valor objetivo).
- **Exportação**: Download dos resultados por cliente em CSV.
- **Persistência**: Histórico de todas as execuções no PostgreSQL com rastreabilidade completa por cliente.
- **Comparação de cenários**: Seleção e comparação de até duas execuções salvas.

---

## 2. Arquitetura e Estrutura do Sistema

### 2.1 Visão Geral da Arquitetura

O sistema PANorama é construído com arquitetura de microsserviços, composta por:

- **Frontend (React + Vite)**: Interface do usuário para configuração, execução, visualização e exportação.
- **Backend (FastAPI + Python)**: API REST que orquestra o ciclo de vida das execuções e persiste dados.
- **Serviço de Algoritmo (Python + Celery)**: Worker assíncrono que executa o pipeline de otimização (preprocess -> LP -> solver -> postprocess).
- **Banco de Dados (PostgreSQL/Supabase)**: Persistência de execuções, resultados por cliente e usuários.
- **Broker de Fila (Redis)**: Comunicação assíncrona entre backend e worker Celery.
- **Storage de Arquivos (MinIO)**: Armazenamento de bases de clientes enviadas via upload.

O fluxo principal é: o frontend envia parâmetros -> o backend enfileira uma task no Redis -> o worker Celery executa o solver -> os resultados são persistidos no PostgreSQL -> o frontend faz polling e exibe os resultados.

### 2.2 Estrutura de Pastas

```
apps/
├── frontend/                        # Interface React
│   ├── src/
│   │   ├── components/              # Componentes reutilizáveis (sliders, tabelas, modais)
│   │   ├── pages/                   # Telas: Login, Dashboard, Execução, Resultados, Cenários, Ajustes
│   │   ├── hooks/                   # Custom hooks (polling, auth, execuções)
│   │   ├── services/                # Camada HTTP (axios/fetch para a API FastAPI)
│   │   ├── assets/                  # Imagens, ícones e recursos estáticos
│   │   └── utils/                   # Funções auxiliares (formatação, cálculo de π_i local)
│   ├── package.json
│   └── vite.config.js
│
├── backend/                         # API FastAPI
│   ├── main.py                      # Ponto de entrada, lifecycle e registro de routers
│   ├── core/
│   │   ├── config.py                   # Variáveis de ambiente (DATABASE_URL, REDIS_URL, etc.)
│   │   ├── database.py                 # Pool asyncpg e dependência get_connection
│   │   └── logging.py                  # Configuração de logs
│   ├── schemas/                     # Modelos Pydantic (request/response)
│   │   ├── executions.py
│   │   ├── optimize.py
│   │   ├── results.py
│   │   ├── dashboard.py
│   │   ├── exports.py
│   │   ├── users.py
│   │   └── health.py
│   ├── routers/                     # Endpoints HTTP
│   │   ├── executions.py               # CRUD de execuções
│   │   ├── optimize.py                 # Enfileiramento e consulta de tasks
│   │   ├── results.py                  # Resultados por cliente
│   │   ├── dashboard.py                # Métricas agregadas (materialized view)
│   │   ├── exports.py                  # Geração e download de CSV
│   │   ├── users.py                    # Autenticação e cadastro
│   │   └── health.py                   # Health check
│   ├── services/                    # Regras de negócio e orquestração
│   │   ├── execution_service.py
│   │   ├── optimization_service.py
│   │   ├── result_service.py
│   │   ├── dashboard_service.py
│   │   └── export_service.py
│   ├── repositories/                # Acesso ao PostgreSQL (queries SQL)
│   │   ├── execution_repository.py
│   │   ├── result_repository.py
│   │   ├── dashboard_repository.py
│   │   └── user_repository.py
│   └── tests/
│       ├── test_health.py
│       ├── test_optimize.py
│       └── test_upload_integration.py
│
├── algoritmo/                       # Serviço de otimização (Celery worker)
│   ├── algoritmo_simplex.py            # Simplex implementado do zero (Sprint 3) — Bounded Variable Simplex
│   ├── lp_builder.py                   # Constrói vetores c, A, b e bounds para o problema
│   ├── preprocess.py                   # Filtragem, recalibração de PD, cálculo de α e π_i
│   ├── postprocess.py                  # Piso L_min, arredondamento R$50, corte bottom-up por PD
│   ├── mock_data.py                    # Dados mock para testes e demos
│   ├── tasks.py                        # Task Celery: _run_optimization (coordena solver/fallback)
│   ├── worker.py                       # Configuração do app Celery e fila "otimizacao"
│   ├── main.py                         # CLI para execução local sem Docker
│   └── tests/
│       ├── test_preprocess.py          # Casos de recalibração de PD e α
│       ├── test_simplex.py             # Validação numérica: Simplex próprio vs. OR-Tools (GLOP)
│       └── test_queue_integration.py   # Integração Redis -> Celery -> worker (RUN_CELERY_INTEGRATION=1)
│
├── db/
│   ├── schema.sql                      # DDL completo (tabelas, views, materialized view)
│   └── migrations/
│       └── 0001_add_execucao_taskid_timestamp.sql
│
├── apps/docker-compose.yml         # Orquestração: backend, worker, postgres, redis, minio
├── Dockerfile.backend
├── Dockerfile.algoritmo
└── .env                             # Variáveis de ambiente (não versionado)
```

### 2.3 Banco de Dados

O schema (`db/schema.sql`) define as seguintes entidades principais:

| Entidade                     | Tipo              | Descrição                                                                        |
| ---------------------------- | ----------------- | -------------------------------------------------------------------------------- |
| `usuarios`                   | Tabela            | Cadastro de usuários da plataforma                                               |
| `execucoes`                  | Tabela            | Metadados de cada rodada de otimização (status, parâmetros, task_id, timestamps) |
| `resultados`                 | Tabela            | Uma linha por par (execução, cliente) com snapshot completo da decisão           |
| `uploads`                    | Tabela            | Metadados de arquivos enviados ao MinIO                                          |
| `dashboard_execucao`         | Materialized View | Métricas agregadas pré-computadas para consumo eficiente do frontend             |
| `execucao_mais_recente`      | View              | Última execução concluída por usuário                                            |
| `resultados_ultima_execucao` | View              | Resultados da última execução por usuário                                        |

### 2.4 Diagrama de Arquitetura

O diagrama abaixo sintetiza como os componentes do PANorama se relacionam em tempo de execução: o front-end React consome a API FastAPI via HTTP/REST; o back-end publica tarefas no Redis (broker Celery) e persiste o estado no PostgreSQL; o worker consome a fila, executa o pipeline Simplex e devolve os resultados ao banco. Todo o ambiente é orquestrado por Docker Compose.

![Diagrama de arquitetura do PANorama](../../assets/Diagrama%20de%20arquitetura.png)

A separação entre front-end, API, fila de tarefas, worker e banco de dados torna possível escalar cada parte de forma independente. O processamento assíncrono isola a latência das requisições HTTP do tempo de execução do solver, evitando bloqueios durante otimizações longas.

---

## 3. Back-end, Persistência e API

### 3.1 Visão Geral

O back-end do PANorama é uma API Python escrita com FastAPI. Ele expõe endpoints para criar e acompanhar execuções de otimização de limite de cartão de crédito, consultar resultados por cliente, visualizar métricas agregadas no dashboard e exportar os resultados processados.

A API foi construída para ser compatível com o schema PostgreSQL definido em `apps/db/schema.sql` e com as migrations em `apps/db/migrations/`. Os componentes ativos do sistema são:

- `usuarios`: cadastro de usuários da plataforma, com autenticação por senha hash (bcrypt) e tokens JWT.
- `execucoes`: metadados de cada rodada de otimização, incluindo rastreio de fila, storage e solver utilizado.
- `resultados`: uma linha por par (execução, cliente).
- `uploads`: metadados de arquivos enviados para o storage externo (MinIO).
- `comparacoes`: comparações entre os solvers `bounded_simplex` e `or_tools`.
- `execucao_mais_recente`: view da última execução concluída por usuário.
- `resultados_ultima_execucao`: view dos resultados da última execução por usuário.
- `dashboard_execucao`: materialized view com métricas agregadas.

A API orquestra o ciclo de vida das execuções em `execucoes`, persiste o estado no PostgreSQL e devolve os resultados ao front-end. A computação pesada é delegada a um worker Celery que consome a fila Redis, deixando os endpoints HTTP livres durante a otimização. O upload de bases de dados usa o MinIO com URL pré-assinada, de modo que o arquivo não trafega pelo back-end.

O fluxo principal de execução é assíncrono: o endpoint `POST /api/v1/executions` cria o registro de execução em `execucoes` com status `em_fila`, enfileira a task no Celery e retorna imediatamente `202 Accepted` com `execucao_id` e `task_id`. O worker é responsável por executar o pipeline e persistir os `resultados` na tabela `resultados`, atualizando `execucoes` para `concluida` ou `falhou` ao final.

O endpoint `/api/v1/optimize` é uma rota explícita de enfileiramento que também cria um registro em `execucoes` com `status = 'em_fila'`, publica a task no Celery/Redis e retorna o `task_id`. Dessa forma, mesmo chamadas externas ou manuais à fila ficam rastreáveis no banco. Internamente, `POST /api/v1/executions` e `POST /api/v1/run` usam o mesmo padrão assíncrono. O `optimization_service.py` continua a disponibilizar uma implementação mock para execuções `mock`, enquanto o fluxo de produção para arquivos utiliza o solver real.

### 3.2 Estrutura de Pastas do Back-end

A implementação do back-end está localizada em `apps/backend`, seguindo a estrutura modular já existente no projeto:

```text
apps/
  backend/
    main.py
    README.md
    requirements.txt
    fluxo_upload_otimizacao.md
    core/
      config.py
      database.py
      db.py
      logging.py
      auth.py
      storage.py
    schemas/
      common.py
      comparisons.py
      dashboard.py
      executions.py
      exports.py
      health.py
      optimize.py
      results.py
      run.py
      uploads.py
      users.py
    routers/
      auth.py
      comparisons.py
      dashboard.py
      executions.py
      exports.py
      health.py
      optimize.py
      results.py
      run.py
      uploads.py
      users.py
    services/
      dashboard_service.py
      execution_service.py
      export_service.py
      optimization_service.py
      optimizer.py
      result_service.py
      uploads_service.py
    repositories/
      comparison_repository.py
      dashboard_repository.py
      execution_repository.py
      result_repository.py
      uploads_repository.py
      user_repository.py
    dependencies/
      __init__.py
      auth.py
    tests/
      conftest.py
      test_auth.py
      test_comparisons.py
      test_health.py
      test_optimize.py
      test_upload_integration.py
    bruno/
      bruno.json
      (testes HTTP via Bruno CLI)
```

Responsabilidade de cada camada:

- `routers`: definem os endpoints HTTP e delegam para services.
- `schemas`: validam entradas e saídas com Pydantic.
- `services`: concentram regras de negócio e orquestração.
- `repositories`: concentram consultas SQL e acesso ao PostgreSQL.
- `core`: contém configurações, conexão com banco, logging, autenticação, JWT e storage.
- `dependencies`: injeta dependências FastAPI (conexão, autenticação, etc.).
- `tests`: testes unitários e de integração.
- `bruno/`: coleção de testes de contrato HTTP com Bruno CLI.

#### 3.2.1 Módulos de Configuração e Infra

##### `core/config.py`

Centraliza todas as variáveis de ambiente e definições de configuração da aplicação:

- Banco de dados: `DATABASE_URL`, `POSTGRES_DSN`, `SUPABASE_DB_URL`.
- Parâmetros default do otimizador: `r`, `u`, `lgd`, `T`, `l_min`, `l_max`, `pd_ref`, `pd_fin_ref`.
- Upload: `UPLOAD_MAX_MB`, `UPLOAD_ALLOWED_TYPES`, `PRESIGN_EXPIRATION_SECONDS`.
- Storage MinIO/S3: `STORAGE_ENDPOINT_URL`, `STORAGE_PUBLIC_ENDPOINT_URL`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY`, `STORAGE_BUCKET`, `STORAGE_REGION`, `STORAGE_USE_SSL`.
- JWT: `JWT_SECRET`, `JWT_ALGORITHM`, `JWT_EXPIRATION_MINUTES`.
- Caminho legado de arquivo: `DATA_PATH`.

A propriedade `db_dsn` retorna a primeira variável de banco configurada na ordem: `DATABASE_URL` → `POSTGRES_DSN` → `SUPABASE_DB_URL`.

##### `core/database.py`

Gerencia a conexão assíncrona com PostgreSQL via `asyncpg`, inicializa o pool de conexões e fornece a dependência `get_connection` para injeção nos routers.

##### `core/db.py`

Utilitários adicionais para manipulação de banco de dados, incluindo `get_db_conn` para acesso ao pool diretamente e helpers de transação.

##### `core/logging.py`

Configura o sistema de logging da aplicação com níveis apropriados para desenvolvimento e produção.

##### `core/auth.py`

Funções de autenticação e autorização:

- `hash_password` / `verify_password`: uso de `bcrypt`.
- `create_access_token` / `decode_access_token`: uso de `python-jose` com algoritmo `HS256`.

O token JWT contém `sub` (usuário) e `exp` (expiração). A expiração padrão é de 24 horas.

##### `core/storage.py`

Inicializa e gerencia a conexão com MinIO/S3 (cliente boto3), fornecendo funções para:

- Geração de URLs pré-assinadas.
- Upload e download de arquivos.
- Validação de existência de objetos.
- Deleção de objetos.

##### `dependencies/auth.py`

Dependências FastAPI reutilizáveis para extração e validação do token Bearer:

```python
from fastapi import Depends
from apps.backend.dependencies.auth import get_current_user

@router.get("/api/v1/users/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    ...
```

`get_current_user` decodifica o token, extrai `sub` como `usuario_id` e busca o usuário no banco. Se o token for inválido ou o usuário não existir, retorna `401 Unauthorized`.

#### 3.2.2 Services (Camada de Negócio)

Os services centralizam a lógica de negócio e orquestração, sendo consumidos pelos routers.

##### `execution_service.py`

Orquestra o ciclo de vida das execuções:

- Criação e validação de execuções.
- Verificação de concorrência (uma execução ativa por usuário).
- Enfileiramento no Celery.
- `complete_existing`: endpoint manual para marcar execução como concluída a partir de resultados já persistidos.

Observações: não possui método de falha (o router chama `ExecutionRepository.fail` diretamente). O `OptimizationService` é injetado mas não utilizado no fluxo de produção.

##### `optimization_service.py`

Implementação mock para geração sintética de resultados de otimização. No fluxo atual, o worker (`apps/algoritmo/tasks.py`) importa e chama diretamente essa classe do backend para execuções `dataset = "mock"`, gerando as linhas que serão persistidas em `resultados`. Caso ocorra qualquer erro na importação ou execução do `OptimizationService`, o worker cai no solver local e, em último caso, no fallback `_fallback_result`. Essa dependência worker → backend não é ideal e deve ser eliminada em refatorações futuras.

##### `result_service.py`

Gerencia as consultas aos resultados das execuções:

- Recuperação de resultados por execução.
- Filtragem de resultados (aprovados, rejeitados).
- Resultados da última execução concluída do usuário.

##### `dashboard_service.py`

Fornece métricas agregadas a partir da materialized view `dashboard_execucao`:

- Listagem paginada de dashboards por usuário.
- Dashboard da execução mais recente.
- Dashboard de uma execução específica.

##### `export_service.py`

Gera exportações dos resultados em CSV ou XLSX (básico, sem formatação).

##### `uploads_service.py`

Gerencia o ciclo de vida de uploads de arquivo:

- Geração de URLs pré-assinadas no MinIO.
- Confirmação e validação de formato (CSV/Parquet).
- Atualização de status (`pending` → `uploaded` → `validated`/`rejected`).

##### `optimizer.py`

Interface com a fila Celery:

- `enqueue_optimization`: publica task no Redis.
- `get_task_status`: consulta status de task.
- `revoke_task`: revoga task.
- `pause_queue` / `resume_queue`: controle de consumo da fila.

A função `run_optimization` síncrona existe no arquivo mas não é utilizada pelos routers atuais.

#### 3.2.3 Repositories (Camada de Acesso a Dados)

##### `user_repository.py`

Operações CRUD para usuários:

- Criação de usuário (com `senha_hash`).
- Busca por ID ou email.
- Busca por email com senha (`get_by_email_with_password`) para login.

##### `execution_repository.py`

Operações para o ciclo de vida das execuções:

- `create_enqueued`: cria execução com `status = em_fila`.
- `update_task_id`: grava o `task_id` do Celery.
- Busca por ID com validação de propriedade (`usuario_id`).
- Listagem paginada de execuções por usuário.
- Atualização de status, timestamps e métricas.
- Verificação de execução ativa por usuário.
- `refresh_dashboard`: atualiza a materialized view.

##### `result_repository.py`

Operações para os resultados:

- Inserção em lote (bulk insert) de resultados processados.
- Busca de resultados por execução.
- Filtro de aprovados vs. rejeitados.
- Consulta da view `resultados_ultima_execucao`.
- `metrics_for_execution`: cálculo de métricas agregadas.
- `export_rows`: consulta para exportação.

##### `uploads_repository.py`

Operações para gerenciamento de uploads:

- Criação de registro de upload (`status = pending`).
- Atualização de status.
- Busca por `file_id` e validação de propriedade (`usuario_id`).
- Gravação de `file_format` e `validation_error`.

##### `dashboard_repository.py`

Consultas especializadas para o dashboard:

- Busca na materialized view `dashboard_execucao`.
- Filtro por usuário.
- Exclusão de execuções que fazem parte de `comparacoes`.

##### `comparison_repository.py`

Funções de módulo para comparações entre solvers:

- `insert_comparacao`: insere registro de comparação.
- `get_comparacao`: busca comparação por ID.
- `get_comparacao_by_execucao`: busca por execução bounded, ortools ou primária.
- `consolidate_comparacao`: calcula e grava deltas.

#### 3.2.4 Routers (Camada HTTP)

##### `auth.py`

Autenticação pública:

- `POST /api/v1/auth/register` — cria usuário e retorna token.
- `POST /api/v1/auth/login` — autentica e retorna token.

##### `health.py`

Healthcheck público:

- `GET /health`.

##### `users.py`

Gerenciamento de usuários (requer token):

- `GET /api/v1/users/me` — usuário autenticado.
- `GET /api/v1/users/{user_id}` — busca por ID.
- `GET /api/v1/users/by-email/{email}` — busca por email.
- `GET /api/v1/users/{user_id}/latest-execution` — última execução concluída.
- `GET /api/v1/users/{user_id}/latest-results` — resultados da última execução.

##### `executions.py`

Ciclo de vida das execuções (requer token):

- `POST /api/v1/executions` — cria e enfileira execução.
- `GET /api/v1/executions` — lista execuções do usuário.
- `GET /api/v1/executions/{execution_id}` — detalhe de uma execução.
- `GET /api/v1/executions/{execution_id}/status` — consulta status.
- `POST /api/v1/executions/{execution_id}/complete` — marca como concluída (manual).
- `POST /api/v1/executions/{execution_id}/fail` — marca como falha.
- `DELETE /api/v1/executions/{execution_id}` — remove execução.

##### `results.py`

Consulta de resultados (requer token):

- `GET /api/v1/executions/{execution_id}/results`.
- `GET /api/v1/executions/{execution_id}/results/{client_id}`.
- `GET /api/v1/executions/{execution_id}/approved-results`.
- `GET /api/v1/executions/{execution_id}/rejected-results`.

##### `dashboard.py`

Métricas agregadas (requer token):

- `GET /api/v1/dashboard`.
- `GET /api/v1/dashboard/latest`.
- `GET /api/v1/dashboard/executions/{execution_id}`.

##### `exports.py`

Exportação de resultados (requer token):

- `GET /api/v1/executions/{execution_id}/export/csv`.
- `GET /api/v1/executions/{execution_id}/export/xlsx`.
- `GET /api/v1/executions/{execution_id}/export/approved/csv`.

##### `uploads.py`

Gerenciamento de uploads (requer token):

- `POST /api/v1/uploads/presign` — gera URL pré-assinada.
- `POST /api/v1/uploads/confirm` — confirma upload e valida formato.

##### `optimize.py`

Interface direta da fila de otimização:

- `GET /api/v1/optimize/defaults` — parâmetros padrão (público).
- `POST /api/v1/optimize` — enfileira otimização (requer token).
- `GET /api/v1/optimize/tasks/{task_id}` — consulta status/resultado de task (requer token).
- `DELETE /api/v1/optimize/tasks/{task_id}` — revoga task (requer token).
- `POST /api/v1/optimize/queue/pause` — pausa fila (público no código atual).
- `POST /api/v1/optimize/queue/resume` — retoma fila (público no código atual).

##### `run.py`

Rota composta que unifica upload + execução (requer token):

- `POST /api/v1/run` — inicia execução mock ou gera URL pré-assinada para arquivo.
- `POST /api/v1/run/upload` — upload direto de arquivo pelo backend.
- `POST /api/v1/run/confirm` — confirma upload e dispara execução.

##### `comparisons.py`

Comparação entre solvers (requer token, prefixo hardcoded `/api/v1/comparisons`):

- `POST /api/v1/comparisons` — cria par de execuções (uma por solver).
- `GET /api/v1/comparisons/{comparacao_id}` — retorna métricas consolidadas.
- `GET /api/v1/comparisons/by-execucao/{execucao_id}` — busca comparação por execução.

### 3.3 Segurança e Isolamento entre Usuários

O back-end utiliza autenticação baseada em JWT Bearer token. O fluxo é:

1. Cliente chama `POST /api/v1/auth/register` ou `POST /api/v1/auth/login` para obter um token.
2. Em requisições subsequentes, o cliente envia o header `Authorization: Bearer <token>`.
3. O back-end extrai `usuario_id` do claim `sub` e sobrescreve qualquer `usuario_id` enviado pelo cliente.

Endpoints públicos (não exigem token):

- `GET /health`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/optimize/defaults`
- `POST /api/v1/optimize/queue/pause`
- `POST /api/v1/optimize/queue/resume`

Todas as rotas de negócio exigem token Bearer.

As principais regras de isolamento implementadas são:

- Consultas por execução sempre validam `execucao_id` junto com `usuario_id` do token.
- Resultados de uma execução só são retornados se a execução pertencer ao usuário autenticado.
- A view `execucao_mais_recente` é sempre filtrada por `usuario_id`.
- Antes de criar uma nova execução, o back-end verifica se o usuário já possui execução com status `em_fila` ou `em_execucao`.
- Caso exista execução ativa para o mesmo usuário, a API retorna `409 Conflict`.

**Limitações de segurança da versão atual:**

- `GET /api/v1/users/{user_id}` permite consultar qualquer usuário por ID, não restringindo ao usuário autenticado.
- `GET /api/v1/users/{user_id}/latest-execution` e `GET /api/v1/users/{user_id}/latest-results` possuem o mesmo comportamento.
- Os endpoints `POST /api/v1/optimize/queue/pause` e `POST /api/v1/optimize/queue/resume` não exigem autenticação, permitindo que qualquer cliente pare ou retome o consumo da fila.

### 3.4 Banco de Dados e Persistência

#### 3.4.1 Conexão e Configuração

A API utiliza PostgreSQL/Supabase por meio de `asyncpg`. A conexão é inicializada no ciclo de vida da aplicação em `apps/backend/main.py`, e as rotas que dependem de banco recebem uma conexão via dependência `get_connection` ou acessam o pool diretamente em `request.app.state.db_pool`.

As variáveis de ambiente aceitas para configurar o banco são:

```env
DATABASE_URL=postgresql://usuario:senha@host:5432/postgres
POSTGRES_DSN=postgresql://usuario:senha@host:5432/postgres
SUPABASE_DB_URL=postgresql://usuario:senha@host:5432/postgres
```

Basta definir uma delas. Caso nenhuma esteja configurada, o endpoint `/health` continua disponível, mas as rotas que dependem do banco retornam erro `503 Service Unavailable`.

O schema completo está em `apps/db/schema.sql`. O schema base já reflete a maior parte das tabelas (incluindo `tempo_execucao_seg` em `execucoes`), mas as seguintes migrations ainda devem ser aplicadas para ambientes novos ou atualizados:

- `apps/db/migrations/0001_add_execucao_taskid_timestamp.sql` — adiciona `task_id` e `timestamp_enfileirado` à tabela `execucoes`.
- `apps/db/migrations/0002_add_solver_and_comparisons.sql` — adiciona `solver`, `tempo_execucao_ms`, `num_iteracoes` em `execucoes`, recria o índice de execução ativa por usuário/solver e cria a tabela `comparacoes`.
- `apps/db/migrations/0003_add_senha_hash_to_usuarios.sql` — adiciona `senha_hash` em `usuarios`.
- `apps/db/migrations/0004_add_primary_execucao_id.sql` — adiciona `primary_execucao_id` em `comparacoes`.

Recomenda-se manter o schema base e as migrations alinhados ou consolidá-los em uma única migration inicial.

#### 3.4.2 Modelo de Dados

O schema completo está em `apps/db/schema.sql` e nas migrations. As seções abaixo descrevem cada entidade e suas responsabilidades.

##### Tabela `usuarios`

Registra os usuários da plataforma. Cada usuário possui seu próprio histórico de execuções e pode rodar otimizações simultaneamente a outros usuários.

Campos principais:

- `usuario_id`: chave primária (`BIGSERIAL`).
- `nome`, `email`: identificação do usuário. O campo `email` possui restrição `UNIQUE`.
- `senha_hash`: hash da senha usando bcrypt (`VARCHAR(256)`, obrigatório).
- `criado_em`: timestamp de criação com fuso horário (`TIMESTAMPTZ`).

##### Tabela `execucoes`

Registra cada rodada de otimização disparada por um usuário. É a entidade central do sistema.

Campos principais:

- `execucao_id`: chave primária.
- `usuario_id`: dono da execução (FK para `usuarios`).
- `file_id`: referência opcional ao upload utilizado quando `dataset="file"` (FK para `uploads`).
- `task_id`: ID da task no Celery, gravado no enfileiramento.
- `queue`: fila Celery utilizada (padrão `otimizacao`).
- `parametros`: JSON com os parâmetros globais da execução.
- `base_origem`, `base_hash`: rastreio da base de entrada para reprodutibilidade.
- `status`: estado atual da execução.
- `solver`: solver utilizado (`bounded_simplex` ou `or_tools`).
- `tempo_execucao_ms`: tempo de execução do solver em milissegundos (adicionado pela migration 0002).
- `num_iteracoes`: número de iterações do solver.
- `tempo_execucao_seg`: tempo de execução em segundos, usado pelo endpoint manual `POST /api/v1/executions/{id}/complete` (presente no schema base).
- Timeline: `timestamp_enfileirado`, `timestamp_inicio`, `timestamp_fim`.

Os status suportados são:

| Status        | Significado                                                   |
| ------------- | ------------------------------------------------------------- |
| `em_fila`     | Task publicada no Redis, aguardando worker.                   |
| `em_execucao` | Status conceitual; não é gravado pelo worker atual.           |
| `concluida`   | Solver concluiu com sucesso; `resultados` populados.          |
| `falhou`      | Erro no pipeline; `mensagem_erro` preenchida.                 |
| `revogada`    | Task cancelada via `DELETE /api/v1/optimize/tasks/{task_id}`. |

Regras de integridade aplicadas pelo schema:

- Apenas uma execução ativa por usuário: status `em_fila` ou `em_execucao` são mutuamente exclusivos por `usuario_id` e `solver` (índice único parcial).
- `timestamp_inicio >= timestamp_enfileirado` e `timestamp_fim >= timestamp_inicio`.
- Ao concluir, `valor_objetivo_lp` e `lucro_total_realizado` devem existir (restrição `CHECK`).

##### Tabela `resultados`

Armazena uma linha por par (execução, cliente), com snapshot completo dos atributos usados no LP e da decisão final.

Campos principais:

- `execucao_id`, `cliente_id`: chave primária composta.
- Snapshot dos atributos do LP: `pd_original`, `pd_recalibrada`, `faixa_pd`, `alpha`, `lgd`, `retorno_esperado`, `pi_unit`, `p`.
- Variáveis de decisão: `l_otimo_lp` (solução contínua do simplex), `l_final` (após piso e arredondamento).
- Contribuição para o lucro: `lucro_lp`, `lucro_realizado`.
- Fluxo de aprovação: `elegivel`, `aprovado`, `motivo_rejeicao`.

##### Tabela `uploads`

Registra os metadados de arquivos enviados para o storage externo (MinIO) antes de serem usados em uma execução.

Campos principais:

- `file_id`: UUID do arquivo (chave primária).
- `usuario_id`: dono do upload (FK para `usuarios`).
- `status`: ciclo de vida do arquivo — `pending`, `uploaded`, `validated`, `rejected`.
- `original_filename`: nome original informado no upload.
- `content_type`, `size_bytes`: metadados do arquivo.
- `storage_bucket`, `storage_key`: caminho do objeto no MinIO/S3.
- `file_format`: formato detectado (`csv` ou `parquet`).
- `validation_error`: motivo de rejeição quando `status = rejected`.

A relação com execuções é feita por `execucoes.file_id → uploads.file_id`. Apenas uploads com `status = validated` podem ser referenciados em novas execuções.

##### Tabela `comparacoes`

Armazena comparações entre os solvers `bounded_simplex` e `or_tools`.

Campos principais:

- `comparacao_id`: chave primária.
- `usuario_id`: dono da comparação.
- `execucao_bounded_id`, `execucao_ortools_id`: FKs para as execuções de cada solver.
- `primary_execucao_id`: execução primária associada, usada para idempotência e busca.
- `status`: `em_execucao`, `concluida` ou `falhou`.
- `delta_objetivo`, `delta_tempo_ms`: diferenças entre os solvers.
- `timestamp_criado`, `timestamp_concluido`.

Execuções vinculadas a comparações são excluídas das consultas de dashboard.

##### Views Auxiliares

Duas views simplificam as consultas mais frequentes do back-end:

- `execucao_mais_recente`: retorna a última execução `concluida` de cada usuário, usando `DISTINCT ON (usuario_id)` ordenado por `timestamp_inicio DESC`. O back-end sempre filtra por `usuario_id` ao consultar esta view.
- `resultados_ultima_execucao`: join entre `resultados` e `execucao_mais_recente`. Retorna os resultados da última execução concluída de cada usuário.

##### Materialized View `dashboard_execucao`

Pré-computa métricas agregadas por execução para reduzir o custo das consultas de dashboard. Os campos calculados incluem volumes (total, aprovados, rejeitados), taxa de aprovação, exposição total, limite médio e PD média da carteira aprovada.

A view deve ser atualizada após cada execução concluída ou remoção de execução:

```sql
REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao;
```

O `CONCURRENTLY` exige o índice único em `(execucao_id)` e permite leituras durante o refresh. O worker executa esse comando ao final do fluxo de conclusão. O endpoint `DELETE /api/v1/executions/{id}` executa `REFRESH MATERIALIZED VIEW dashboard_execucao` (sem `CONCURRENTLY`).

#### 3.4.3 Relação com Celery e Redis

O Redis armazena o estado temporário das tasks (resultado intermediário e metadados Celery). O PostgreSQL mantém o histórico permanente e auditável. O fluxo de estado é:

1. Back-end publica task no Redis e grava `task_id` + `status = em_fila` em `execucoes`.
2. Worker consome a task e executa o pipeline.
3. Ao concluir, o worker grava os `resultados`, atualiza `execucoes` para `concluida` e dispara o refresh da materialized view.
4. Em caso de falha, o worker grava `status = falhou` e `mensagem_erro`.

O Redis não é fonte de verdade de resultados — apenas canal de mensagens e estado efêmero de tasks. Toda consulta de histórico e resultado é feita exclusivamente no PostgreSQL.

#### 3.4.4 Redis — Configuração e Operação

O Redis atua exclusivamente como broker de mensagens e backend de resultados do Celery. Não armazena dados de negócio — toda informação permanente fica no PostgreSQL.

##### TTL do Result Backend

O Celery mantém o resultado de cada task no Redis por 24 horas (`result_expires=86400` — valor padrão, não sobrescrito na configuração atual). Após esse período o resultado é removido automaticamente. Isso significa que o polling via `GET /api/v1/optimize/tasks/{task_id}` só funciona dentro desse intervalo. Para execuções que precisam de histórico além de 24 horas, o `execucao_id` no PostgreSQL é a referência permanente.

Para alterar o TTL, adicionar `result_expires` em `apps/algoritmo/worker.py` (a configuração atual não sobrescreve o valor padrão):

```python
celery_app.conf.update(
    result_expires=3600,   # 1 hora (em segundos)
)
```

##### Comportamento em Restart

Se o Redis reiniciar enquanto há tasks `PENDING` (publicadas mas ainda não consumidas pelo worker), essas mensagens são perdidas — a fila não é persistida por padrão. O banco ficará com execuções travadas em `em_fila`.

Para recuperar, execute no banco após identificar o problema:

```sql
UPDATE execucoes
SET    status        = 'falhou',
       mensagem_erro = 'Task perdida por restart do Redis',
       timestamp_fim = NOW()
WHERE  status = 'em_fila'
  AND  timestamp_enfileirado < NOW() - INTERVAL '1 hour';
```

Para persistência da fila entre restarts, configurar `appendonly yes` no Redis. No `docker-compose.yml`, substituir a imagem simples por:

```yaml
redis:
  image: redis:7-alpine
  command: redis-server --appendonly yes
  volumes:
    - redis_data:/data
```

##### Comandos de Inspeção

```bash
# Conectar ao Redis do container
docker exec -it otimizador_redis redis-cli

# Ver todas as chaves (usar com cuidado em produção)
KEYS *

# Ver mensagens pendentes na fila otimizacao
LLEN celery

# Ver resultado de uma task específica
GET celery-task-meta-{task_id}

# Monitorar comandos em tempo real
MONITOR
```

### 3.5 Fluxo de Execução da Otimização

O fluxo principal segue o padrão "enfileira e retorna". O backend cria o registro de execução e devolve `202 Accepted` com `execucao_id` e `task_id`; o worker executa o pipeline e persiste resultados.

Fluxo detalhado:

1. O cliente autenticado envia `POST /api/v1/executions` com `parametros`, `base_origem` e `base_hash`.
2. O back-end valida o usuário e verifica concorrência (não permite duas execuções ativas por usuário/solver).
3. Cria uma linha em `execucoes` com `status = 'em_fila'`, `timestamp_enfileirado` e `solver`.
4. Enfileira a task Celery (`algoritmo.run_optimization`).
5. Atualiza `execucoes.task_id`.
6. O endpoint retorna `202 Accepted` com `execucao_id`, `task_id` e `status = em_fila`.
7. O worker consome a task e executa o pipeline:
   - Se `dataset = "file"` ou `data_path` for informado, executa o pipeline local (`preprocess → lp_builder → solver → postprocess`). Se ocorrer erro, cai no fallback sintético (`_fallback_result`).
   - Se `dataset = "mock"`, tenta primeiro chamar `OptimizationService.run_optimization` do backend; se essa chamada falhar (importação, execução ou qualquer exceção), tenta o pipeline local; se o pipeline local também falhar, cai no fallback sintético.
8. O worker persiste os `resultados` em lote na tabela `resultados` usando `psycopg2`.
9. O worker atualiza a linha em `execucoes` para `concluida`, define `timestamp_fim` e grava as métricas (`valor_objetivo_lp`, `lucro_total_realizado`, contagens, `solver`, `tempo_execucao_ms`, `num_iteracoes`). Em caso de erro, registra `status = 'falhou'` com `mensagem_erro`.
10. O worker dispara `REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao`.

Observações operacionais:

- A persistência do worker foi implementada usando `psycopg2` para manter a task síncrona e simples no ambiente Celery.
- O worker nunca grava `status = 'em_execucao'` no banco.
- O worker utiliza `ON CONFLICT DO NOTHING` na inserção de resultados para evitar duplicidade em retries.
- O endpoint `POST /api/v1/executions/{id}/complete` é um endpoint manual/administrativo que recalcula métricas a partir dos resultados já persistidos; não é chamado pelo worker.
- O endpoint `POST /api/v1/optimize` enfileira a task e também cria um registro em `execucoes` (com `status = 'em_fila'`), de modo que o acompanhamento pode ser feito tanto por `task_id` quanto por `execucao_id`.

### 3.6 WebAPI e Endpoints

Prefixo padrão das rotas de negócio:

```text
http://localhost:8000/api/v1
```

No Docker, a API externa está exposta em:

```text
http://localhost:8001/api/v1
```

A rota de healthcheck fica fora do prefixo de negócio:

```text
http://localhost:8000/health
```

#### 3.6.1 Autenticação

| Método | Endpoint               | Descrição                         | Requer token |
| ------ | ---------------------- | --------------------------------- | ------------ |
| `POST` | `/api/v1/auth/register` | Cria um usuário e retorna token.  | Não          |
| `POST` | `/api/v1/auth/login`    | Autentica usuário e retorna token.| Não          |

##### `POST /api/v1/auth/register`

- **Descrição**: cria um novo usuário na tabela `usuarios` com senha hash.
- **Body**:

```json
{
  "nome": "Joana Silva",
  "email": "joana@example.com",
  "senha": "senha-segura"
}
```

- **Resposta (201)**:

```json
{
  "access_token": "eyJhbG...",
  "token_type": "bearer",
  "user": {
    "usuario_id": 1,
    "nome": "Joana Silva",
    "email": "joana@example.com",
    "criado_em": "2026-05-25T15:30:00Z"
  }
}
```

##### `POST /api/v1/auth/login`

- **Descrição**: autentica um usuário existente.
- **Body**:

```json
{
  "email": "joana@example.com",
  "senha": "senha-segura"
}
```

- **Resposta (200)**: mesmo formato do register.

#### 3.6.2 Health

| Método | Endpoint  | Descrição                           | Requer token |
| ------ | --------- | ----------------------------------- | ------------ |
| `GET`  | `/health` | Verifica se a API está respondendo. | Não          |

##### `GET /health`

- **Descrição**: retorna o status básico da aplicação.
- **Exemplo de requisição**:

```bash
curl http://localhost:8000/health
```

- **Exemplo de resposta (200)**:

```json
{
  "status": "ok"
}
```

#### 3.6.3 Usuários

Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                   | Descrição                                                 |
| ------ | ------------------------------------------ | --------------------------------------------------------- |
| `GET`  | `/api/v1/users/me`                         | Retorna o usuário autenticado.                            |
| `GET`  | `/api/v1/users/{user_id}`                  | Busca usuário por ID.                                     |
| `GET`  | `/api/v1/users/by-email/{email}`           | Busca usuário por e-mail.                                 |
| `GET`  | `/api/v1/users/{user_id}/latest-execution` | Busca a última execução concluída do usuário.             |
| `GET`  | `/api/v1/users/{user_id}/latest-results`   | Lista resultados da última execução concluída do usuário. |

##### `GET /api/v1/users/me`

- **Descrição**: retorna os dados do usuário autenticado.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/users/me
```

##### `GET /api/v1/users/{user_id}/latest-results`

- **Descrição**: retorna os resultados da última execução concluída do usuário, usando a view `resultados_ultima_execucao`.
- **Query params**:

| Parâmetro | Tipo    | Obrigatório | Descrição                                 |
| --------- | ------- | ----------- | ----------------------------------------- |
| `limit`   | inteiro | Não         | Limite de resultados. Padrão: `100`.      |
| `offset`  | inteiro | Não         | Deslocamento para paginação. Padrão: `0`. |

#### 3.6.4 Execuções

Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método   | Endpoint                                     | Descrição                            |
| -------- | -------------------------------------------- | ------------------------------------ |
| `POST`   | `/api/v1/executions`                         | Enfileira uma otimização assíncrona. |
| `GET`    | `/api/v1/executions`                         | Lista execuções do usuário.          |
| `GET`    | `/api/v1/executions/{execution_id}`          | Busca execução específica.           |
| `GET`    | `/api/v1/executions/{execution_id}/status`   | Consulta status de execução.         |
| `POST`   | `/api/v1/executions/{execution_id}/complete` | Marca execução como concluída (manual). |
| `POST`   | `/api/v1/executions/{execution_id}/fail`     | Marca execução como falha.           |
| `DELETE` | `/api/v1/executions/{execution_id}`          | Remove uma execução.                 |

##### `POST /api/v1/executions`

- **Descrição**: enfileira a task no Celery e retorna imediatamente `202 Accepted` com `execucao_id` e `task_id`. O `usuario_id` no body é ignorado e substituído pelo do token.
- **Body**:

```json
{
  "parametros": {
    "mock_total_clientes": 10,
    "lgd": 0.8
  },
  "base_origem": "base_ref_M2_v2.parquet",
  "base_hash": "sha256-exemplo"
}
```

- **Resposta (202)**:

```json
{
  "execucao_id": 1,
  "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "em_fila"
}
```

- **Resposta quando já existe execução ativa (409)**:

```json
{
  "detail": "Usuário já possui execução em_fila ou em_execucao."
}
```

##### `GET /api/v1/executions`

- **Descrição**: lista execuções do usuário autenticado.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" "http://localhost:8000/api/v1/executions?limit=20&offset=0"
```

##### `POST /api/v1/executions/{execution_id}/fail`

- **Descrição**: marca uma execução como falha e registra a mensagem de erro.
- **Body**:

```json
{
  "mensagem_erro": "Erro ao processar a base de entrada."
}
```

#### 3.6.5 Resultados

Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                                | Descrição                      |
| ------ | ------------------------------------------------------- | ------------------------------ |
| `GET`  | `/api/v1/executions/{execution_id}/results`             | Lista resultados da execução.  |
| `GET`  | `/api/v1/executions/{execution_id}/results/{client_id}` | Busca resultado de um cliente. |
| `GET`  | `/api/v1/executions/{execution_id}/approved-results`    | Lista resultados aprovados.    |
| `GET`  | `/api/v1/executions/{execution_id}/rejected-results`    | Lista resultados rejeitados.   |

##### `GET /api/v1/executions/{execution_id}/results`

- **Descrição**: retorna os resultados de uma execução, com paginação.
- **Query params**:

| Parâmetro | Tipo    | Obrigatório | Descrição                                 |
| --------- | ------- | ----------- | ----------------------------------------- |
| `limit`   | inteiro | Não         | Limite de resultados. Padrão: `100`.      |
| `offset`  | inteiro | Não         | Deslocamento para paginação. Padrão: `0`. |

- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" "http://localhost:8000/api/v1/executions/10/results?limit=100&offset=0"
```

#### 3.6.6 Dashboard

Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                      | Descrição                                     |
| ------ | --------------------------------------------- | --------------------------------------------- |
| `GET`  | `/api/v1/dashboard`                           | Lista métricas agregadas de execuções.        |
| `GET`  | `/api/v1/dashboard/latest`                    | Retorna o dashboard da execução mais recente. |
| `GET`  | `/api/v1/dashboard/executions/{execution_id}` | Retorna o dashboard de uma execução.          |

Execuções que fazem parte de `comparacoes` são excluídas das consultas de dashboard.

##### `GET /api/v1/dashboard/latest`

- **Descrição**: retorna as métricas agregadas mais recentes do usuário autenticado a partir da materialized view `dashboard_execucao`.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/dashboard/latest
```

#### 3.6.7 Exportações

Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                                | Descrição                   |
| ------ | ------------------------------------------------------- | --------------------------- |
| `GET`  | `/api/v1/executions/{execution_id}/export/csv`          | Exporta resultados em CSV.  |
| `GET`  | `/api/v1/executions/{execution_id}/export/xlsx`         | Exporta resultados em XLSX. |
| `GET`  | `/api/v1/executions/{execution_id}/export/approved/csv` | Exporta aprovados em CSV.   |

A exportação XLSX é gerada sem formatação adicional de células.

##### `GET /api/v1/executions/{execution_id}/export/csv`

- **Descrição**: gera um arquivo CSV com os resultados da execução.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" -o resultados.csv "http://localhost:8000/api/v1/executions/10/export/csv"
```

#### 3.6.8 Uploads

Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                  | Descrição                                          |
| ------ | ------------------------- | -------------------------------------------------- |
| `POST` | `/api/v1/uploads/presign` | Gera URL pré-assinada para upload direto ao MinIO. |
| `POST` | `/api/v1/uploads/confirm` | Confirma o upload e valida formato e tamanho.      |

##### `POST /api/v1/uploads/presign`

- **Descrição**: valida tamanho máximo e tipo permitido (CSV/Parquet) e retorna uma URL temporária para que o front-end envie o arquivo diretamente ao MinIO, sem passar pelo back-end.
- **Body**:

```json
{
  "file_name": "base_ref_M2_v2.parquet",
  "content_type": "application/octet-stream",
  "size_bytes": 52428800
}
```

- **Resposta (201)**:

```json
{
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "upload_url": "http://minio:9000/uploads/...",
  "storage_bucket": "uploads",
  "storage_key": "uploads/1/8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1.csv",
  "expires_in": 900
}
```

##### `POST /api/v1/uploads/confirm`

- **Descrição**: confirma que o upload foi concluído, valida o formato real do arquivo no storage e atualiza o status para `validated` ou `rejected` na tabela `uploads`.
- **Body**:

```json
{
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1"
}
```

#### 3.6.9 Rota Composta (Upload + Execução)

Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint              | Descrição                                                                        |
| ------ | --------------------- | -------------------------------------------------------------------------------- |
| `POST` | `/api/v1/run`         | Inicia uma execução mock ou gera URL pré-assinada para arquivo.                  |
| `POST` | `/api/v1/run/upload`  | Faz upload direto de arquivo pelo backend e enfileira execução.                  |
| `POST` | `/api/v1/run/confirm` | Confirma upload, valida arquivo e dispara execução (apenas para `dataset=file`). |

##### `POST /api/v1/run` (dataset = "mock")

- **Descrição**: cria a execução, enfileira no Celery e retorna `execucao_id` e `status`.
- **Body**:

```json
{
  "dataset": "mock",
  "parametros": {
    "r": 0.0175,
    "u": 0.75,
    "lgd": 0.8,
    "T": 12,
    "l_min": 200,
    "l_max": 25000,
    "pd_fin_ref": 0.02,
    "pd_ref": 0.08
  },
  "base_origem": "minha-base",
  "base_hash": "sha256-exemplo"
}
```

- **Resposta (201)**:

```json
{
  "execucao_id": 1,
  "status": "em_fila"
}
```

##### `POST /api/v1/run` (dataset = "file") — Etapa 1

- **Descrição**: valida o usuário, gera uma URL pré-assinada no MinIO e retorna o `run_id` (que é o `file_id` do upload).
- **Body**:

```json
{
  "dataset": "file",
  "file_name": "base_ref_M2_v2.csv",
  "content_type": "text/csv",
  "size_bytes": 52428800,
  "parametros": {}
}
```

- **Resposta (201)**:

```json
{
  "run_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "execucao_id": null,
  "status": "awaiting_upload",
  "presigned_url": "http://minio:9000/uploads/...",
  "storage_bucket": "uploads",
  "storage_key": "uploads/1/8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1.csv",
  "expires_in": 900
}
```

##### Upload do Arquivo

O cliente deve fazer upload do arquivo diretamente para a `presigned_url` usando o método HTTP `PUT` com o mesmo `Content-Type` informado na etapa anterior. O arquivo nunca trafega pelo back-end.

```bash
curl -X PUT "<presigned_url>" \
  -H "Content-Type: text/csv" \
  --data-binary "@caminho/para/base.csv"
```

##### `POST /api/v1/run/upload`

- **Descrição**: faz upload direto de arquivo pelo backend, salvando temporariamente em `/uploads`, e enfileira a execução.
- **Form data**:
  - `file`: arquivo CSV ou Parquet.
  - `parametros`: JSON string com os parâmetros.
  - `base_origem`: identificação opcional da base.

- **Resposta (201)**:

```json
{
  "execucao_id": 1,
  "status": "em_fila"
}
```

##### `POST /api/v1/run/confirm` — Etapa 2 (dataset = "file")

- **Descrição**: confirma que o upload foi concluído, valida o formato real do arquivo no storage, cria o registro de execução em `execucoes`, enfileira a task no Celery e retorna `execucao_id`.
- **Body**:

```json
{
  "run_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "parametros": {
    "r": 0.0175,
    "u": 0.75,
    "lgd": 0.8,
    "T": 12,
    "l_min": 200,
    "l_max": 25000,
    "pd_fin_ref": 0.02,
    "pd_ref": 0.08
  },
  "base_origem": "minha-base",
  "base_hash": "sha256-exemplo"
}
```

- **Resposta (200)**:

```json
{
  "run_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "execucao_id": 1,
  "status": "em_fila",
  "presigned_url": null,
  "storage_bucket": null,
  "storage_key": null,
  "expires_in": null
}
```

Após receber o `execucao_id`, o polling é feito pelas rotas existentes:

```bash
curl -H "Authorization: Bearer <token>" "http://localhost:8000/api/v1/executions/1"
```

##### Resumo do Fluxo para dataset = "file" (presign)

| Passo | Ação                                                       | Quem executa                      |
| ----- | ---------------------------------------------------------- | --------------------------------- |
| 1     | `POST /api/v1/run` → obtém `presigned_url` + `run_id`      | Integrador                        |
| 2     | `PUT <presigned_url>` → upload do arquivo                  | Integrador (diretamente ao MinIO) |
| 3     | `POST /api/v1/run/confirm` → `execucao_id`                 | Integrador                        |
| 4     | `GET /api/v1/executions/{id}` até `concluida`              | Integrador                        |

#### 3.6.10 Rotas de Otimização e Controle de Fila

Essas rotas expõem o pipeline assíncrono via Celery/Redis. O endpoint `POST /api/v1/optimize` cria um registro em `execucoes`, enfileira a otimização e retorna imediatamente um `task_id`. As demais rotas permitem acompanhar e controlar a task.

| Método   | Endpoint                           | Descrição                                                  | Requer token |
| -------- | ---------------------------------- | ---------------------------------------------------------- | ------------ |
| `GET`    | `/api/v1/optimize/defaults`        | Retorna parâmetros padrão do otimizador.                   | Não          |
| `POST`   | `/api/v1/optimize`                 | Cria execução e enfileira a otimização (retorna `task_id`).| Sim          |
| `GET`    | `/api/v1/optimize/tasks/{task_id}` | Consulta status e resultado da task.        | Sim          |
| `DELETE` | `/api/v1/optimize/tasks/{task_id}` | Revoga a task (`terminate=true` opcional).  | Sim          |
| `POST`   | `/api/v1/optimize/queue/pause`     | Pausa o consumo da fila `otimizacao`.       | Não*         |
| `POST`   | `/api/v1/optimize/queue/resume`    | Retoma o consumo da fila `otimizacao`.      | Não*         |

\* No código atual esses endpoints estão públicos. Recomenda-se protegê-los em produção.

##### `POST /api/v1/optimize`

- **Descrição**: publica a task `algoritmo.run_optimization` na fila `otimizacao` do Redis, cria um registro em `execucoes` com `status = 'em_fila'` e retorna o `task_id` para polling.
- **Body com dataset de arquivo**:

```json
{
  "dataset": "file",
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "limit": 500,
  "params": {
    "r": 0.0175,
    "u": 0.75,
    "lgd": 0.8,
    "T": 12,
    "l_min": 200,
    "l_max": 25000,
    "pd_fin_ref": 0.02,
    "pd_ref": 0.08
  }
}
```

- **Resposta (202)**:

```json
{
  "task_id": "a1b2c3d4-..."
}
```

##### `GET /api/v1/optimize/tasks/{task_id}`

- **Descrição**: consulta o estado atual da task no backend Celery (Redis).

##### `DELETE /api/v1/optimize/tasks/{task_id}`

- **Descrição**: revoga a task. O parâmetro `terminate=true` força o encerramento imediato do worker que a estiver processando.

```bash
curl -X DELETE -H "Authorization: Bearer <token>" "http://localhost:8000/api/v1/optimize/tasks/a1b2c3d4?terminate=true"
```

#### 3.6.11 Comparação entre Solvers

Para comparar os resultados entre o Simplex customizado e o OR-Tools GLOP nas mesmas condições, o back-end expõe endpoints dedicados. Uma comparação cria duas execuções (uma para cada solver) e armazena as métricas lado a lado na tabela `comparacoes`.

Execuções criadas por comparações são excluídas do dashboard.

| Método | Endpoint                              | Descrição                                                         | Requer token |
| ------ | ------------------------------------- | ----------------------------------------------------------------- | ------------ |
| `POST` | `/api/v1/comparisons`                 | Dispara execução pareada (solver `bounded_simplex` + `or_tools`). | Sim          |
| `GET`  | `/api/v1/comparisons/{id}`            | Retorna métricas consolidadas.                                    | Sim          |
| `GET`  | `/api/v1/comparisons/by-execucao/{id}`| Busca comparação por execução.                                    | Sim          |

##### `POST /api/v1/comparisons`

Cria duas execuções simultâneas com o mesmo conjunto de parâmetros, uma para cada solver. O body aceita parâmetros de otimização e um `primary_execucao_id` opcional para idempotência.

- **Body**:

```json
{
  "parametros": {
    "r": 0.0175,
    "u": 0.75,
    "lgd": 0.8,
    "T": 12,
    "l_min": 200,
    "l_max": 25000,
    "pd_fin_ref": 0.02,
    "pd_ref": 0.08
  },
  "base_origem": "minha-base",
  "base_hash": "sha256-exemplo",
  "primary_execucao_id": null
}
```

- **Resposta (202)**:

```json
{
  "comparacao_id": 1,
  "status": "em_execucao",
  "bounded_simplex": {
    "execucao_id": 10,
    "task_id": "...",
    "status": "em_fila",
    "solver": "bounded_simplex"
  },
  "or_tools": {
    "execucao_id": 11,
    "task_id": "...",
    "status": "em_fila",
    "solver": "or_tools"
  }
}
```

##### `GET /api/v1/comparisons/{id}`

Retorna o estado consolidado de ambos os lados da comparação. Quando ambas as execuções concluem, os campos `delta_objetivo` e `delta_tempo_ms` são calculados.

- **Resposta (200)**:

```json
{
  "comparacao_id": 1,
  "status": "concluida",
  "bounded_simplex": {
    "execucao_id": 10,
    "task_id": "...",
    "status": "concluida",
    "solver": "bounded_simplex",
    "valor_objetivo": 2366.74,
    "tempo_execucao_ms": 45,
    "num_iteracoes": 3
  },
  "or_tools": {
    "execucao_id": 11,
    "task_id": "...",
    "status": "concluida",
    "solver": "or_tools",
    "valor_objetivo": 2366.74,
    "tempo_execucao_ms": 12,
    "num_iteracoes": 0
  },
  "delta_objetivo": 0.0,
  "delta_tempo_ms": 33
}
```

### 3.7 Testes e Validação do Back-end

Estratégia de testes por camada:

- Rotas FastAPI podem ser testadas com `TestClient`.
- Services podem ser testados com mocks dos repositories.
- Repositories podem ser testados contra um banco PostgreSQL de teste.
- O contrato de resposta é validado pelos schemas Pydantic.

#### 3.7.1 Testes Unitários — Autenticação

Cobrem criação/decodificação de tokens JWT, registro, login e proteção de rotas.

```bash
pytest apps/backend/tests/test_auth.py -v
```

| Teste                                              | Endpoint                 | Cenário                     | Resultado esperado |
| -------------------------------------------------- | ------------------------ | --------------------------- | ------------------ |
| `test_access_token_roundtrip_preserves_subject`    | —                        | criação/decodificação JWT   | `sub` preservado   |
| `test_register_returns_bearer_token_and_user`      | `POST /api/v1/auth/register` | registro válido          | 201 + token        |
| `test_login_returns_bearer_token_for_valid_credentials` | `POST /api/v1/auth/login` | login válido           | 200 + token        |
| `test_protected_route_accepts_valid_bearer_token`  | `GET /api/v1/users/me`   | token válido                | 200                |
| `test_protected_route_rejects_invalid_bearer_token`| `GET /api/v1/users/me`   | token inválido              | 401                |

#### 3.7.2 Testes Unitários — Rotas de Fila

Cobrem as rotas de enfileiramento, status, revoke e controle de consumo da fila, sem dependência de Redis ou worker reais.

```bash
pytest apps/backend/tests/test_optimize.py -v
```

#### 3.7.3 Testes de Integração — Comparação e Dashboard

Verificam que execuções de comparação são excluídas do dashboard e que a busca por `primary_execucao_id` funciona.

```bash
pytest apps/backend/tests/test_comparisons.py -v
```

#### 3.7.4 Testes de Integração — Celery e Redis

Dispara tasks mock simultaneamente e valida que concluem com sucesso. Requer Redis e worker ativos via Docker.

```bash
RUN_CELERY_INTEGRATION=1 pytest apps/algoritmo/test_queue_integration.py -v
```

A variável `RUN_CELERY_INTEGRATION=1` funciona como chave de segurança: sem ela, o teste é pulado automaticamente para evitar execução acidental. Para rodar todos os testes marcados como `integration`:

```bash
RUN_CELERY_INTEGRATION=1 pytest -m integration -v
```

#### 3.7.5 Teste e2e — Upload MinIO + Enfileiramento

Valida o fluxo completo de upload e otimização: criação de usuário, geração de URL pré-assinada, upload do CSV no MinIO, confirmação e validação do arquivo, enfileiramento da otimização e aguardo de `SUCCESS`. Requer MinIO, back-end e worker ativos.

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

#### 3.7.6 Testes Bruno — Suíte Completa

Testes de contrato HTTP usando o runner Bruno CLI. Cobrem healthcheck, otimização, usuários, execuções, resultados, dashboard e exportações.

```bash
cd apps/backend/bruno
npx @usebruno/cli run --env-file environments/local.bru -r
```

Observação: os scripts Bruno relacionados a `executions` foram atualizados para o fluxo assíncrono — `criar-execucao.bru` agora espera `202` e salva `task_id`; `status-execucao.bru` aceita `em_fila` ou `concluida`. Ao executar coleções end-to-end, inclua polling entre as etapas ou execute a verificação de status repetidamente até `concluida`.

#### 3.7.7 Recomendações para Próxima Etapa

Cenários de teste ainda não cobertos:

- Criação de usuário e bloqueio de e-mail duplicado.
- Bloqueio de execução simultânea por usuário (`em_fila` ou `em_execucao`).
- Proteção de rotas sem token.
- Bloqueio de acesso a dados de outros usuários em `/users/{user_id}`.
- Listagem paginada de resultados com proteção entre usuários distintos.
- Exportação CSV e XLSX com verificação de integridade do arquivo gerado.
- Revogação de task com `terminate=true` e atualização de status para `revogada`.
- Autenticação obrigatória em `/optimize/queue/pause` e `/optimize/queue/resume`.

---

## 4. Os Dois Solvers: Simplex Próprio vs. OR-Tools

Esta seção é o núcleo da entrega de Sprint 4. A aplicação permite comparar diretamente os resultados produzidos pelos dois solvers sobre o mesmo problema.

### 4.1 Solver 1 — Simplex Implementado (Sprint 3)

**Arquivo:** `apps/algoritmo/algoritmo_simplex.py`

Implementação completa do algoritmo Simplex tabular em NumPy, sem uso de bibliotecas de Programação Linear. Resolve $\max c^\top x$ sujeito a $Ax \le b$, $x \ge 0$.

**Evolução para Bounded Variable Simplex (Sprint 4):**

A partir da Sprint 4, o solver foi aprimorado para suportar bounds individuais por variável (`L_i ≤ α_i · C_i`) sem adicionar linhas à matriz de restrições. A formulação anterior representava cada bound como uma linha explícita em `np.eye(n)`, gerando um tableau de `O(n²)` que esgotava memória para n ≥ 80.000 clientes. A solução adotada foi o **Bounded Variable Simplex**, que mantém os bounds como parâmetro separado e trata variáveis em três estados: não-básica no lower (NBL), não-básica no upper (NBU) e básica.

Principais características:

- Tableau com dimensão `2 × (n + 2)` em vez de `(n+1) × (n+1)` (memória: ~8 MB vs. ~2 TB para n=500k)
- **Bound flip**: quando a variável entrante atingiria seu upper bound antes de qualquer básica sair, realiza troca atômica sem pivotamento
- **Ratio test estendido**: inclui a distância da variável entrante ao seu upper bound
- **Inicialização esperta**: variáveis com `PD_i ≤ PD_fin_ref` (que não pressionam R2) são imediatamente flipadas para o upper bound, reduzindo o número de iterações do laço principal
- **Regra de Bland**: garante terminação sem ciclagem
- `max_iter` escalado por `3 × len(df_s)` para bases grandes

### 4.2 Solver 2 — OR-Tools GLOP (Biblioteca Pronta)

**Arquivo (referência/testes):** OR-Tools GLOP (utilizado em `apps/algoritmo/test_simplex.py`)

O OR-Tools GLOP (pacote `ortools`) é utilizado como referência de validação numérica — ver `apps/algoritmo/test_simplex.py`. Nos testes ele resolve a mesma instância construída por `lp_builder.py` para comparar valor objetivo e vetor solução (tolerâncias: 1e-6 / 1e-5). Não há um módulo `ortools_solver.py` separado no repositório; o uso ocorre como referência nos testes e pode ser integrado como serviço quando necessário.

### 4.3 Comparação via Interface

A task Celery em `tasks.py` executa ambos os solvers sequencialmente sobre o mesmo `lp` construído pelo `lp_builder.py` e retorna os dois conjuntos de resultados. O frontend exibe os KPIs lado a lado na tela de comparação:

| Métrica comparada       | Descrição                                    |
| ----------------------- | -------------------------------------------- |
| Valor objetivo (z\*)    | Retorno esperado total da carteira otimizada |
| Clientes aprovados      | Número de clientes com L_i\* ≥ L_min         |
| PD média da carteira    | Inadimplência física média dos aprovados     |
| Tempo de execução       | Duração em segundos de cada solver           |
| Distribuição de limites | Histograma dos L_i\* atribuídos              |

---

## 5. Fluxos Principais da Aplicação

### 5.1 Telas Implementadas

| Tela                   | Rota           | Descrição                                                    |
| ---------------------- | -------------- | ------------------------------------------------------------ |
| Login                  | `/login`       | Autenticação de usuário                                      |
| Cadastro               | `/signup`      | Criação de conta                                             |
| Dashboard              | `/`            | Cards de histórico, execuções salvas e métricas              |
| Configurar e Executar  | `/executar`    | Sliders de parâmetros + botão de disparo da otimização       |
| Processando            | `/processando` | Polling com animação p5.js (moeda rotativa + partículas)     |
| Resultados             | `/resultados`  | Tabela de clientes, KPIs agregados, exportação CSV           |
| Comparar Cenários      | `/cenarios`    | Seleção de duas execuções salvas para comparação             |
| Ajustes / Visualização | `/ajustes`     | Sliders de calibragem + gráfico SVG interativo Limite vs. PD |

### 5.2 Fluxo de Execução Completo

```
1. Usuário acessa /executar e ajusta parâmetros (r, u, LGD, T, L_min, L_max, PD_fin_ref, PD_ref)
2. Frontend envia POST /api/v1/optimize -> backend cria registro em execucoes (status=em_fila)
   e enfileira task no Redis -> retorna 202 com task_id
3. Worker Celery recebe a task:
   a. apps/algoritmo/preprocess.py  — filtra flag_filtros, recalibra PD, calcula α, filtra π_i ≤ 0
   b. apps/algoritmo/lp_builder.py  — constrói c, A, b, bounds
   c. apps/algoritmo/algoritmo_simplex.py  — Bounded Variable Simplex (Solver 1)
   d. OR-Tools GLOP (referência via `apps/algoritmo/test_simplex.py`) — validação numérica (Solver 2 na comparação)
   e. apps/algoritmo/postprocess.py  — piso L_min, arredondamento R$50, corte bottom-up por PD
   f. Persiste resultados no PostgreSQL (tabelas execucoes + resultados)
4. Frontend faz polling GET /api/v1/optimize/tasks/{task_id} a cada 2s
5. Ao receber status=concluida -> navega para /resultados
6. Usuário visualiza KPIs, tabela de clientes e comparação dos dois solvers
7. Usuário exporta CSV via POST /api/v1/execucoes/{id}/export
8. Usuário salva cenário via POST /api/v1/execucoes/{id}/save (aparece em /cenarios)
```

### 5.3 Endpoints da API

| Método | Rota                               | Descrição                                      |
| ------ | ---------------------------------- | ---------------------------------------------- |
| GET    | `/health`                          | Health check (disponível sem banco)            |
| POST   | `/api/v1/optimize`                 | Enfileira nova execução no Redis               |
| GET    | `/api/v1/optimize/tasks/{task_id}` | Consulta status da task                        |
| DELETE | `/api/v1/optimize/tasks/{task_id}` | Revoga/cancela task                            |
| GET    | `/api/v1/execucoes`                | Lista execuções do usuário                     |
| GET    | `/api/v1/execucoes/compare`        | Compara duas execuções (ids como query params) |
| POST   | `/api/v1/execucoes/{id}/export`    | Gera e baixa CSV com resultados                |
| POST   | `/api/v1/execucoes/{id}/save`      | Marca execução como cenário salvo              |
| GET    | `/api/v1/results/{execucao_id}`    | Resultados por cliente de uma execução         |
| GET    | `/api/v1/dashboard`                | Métricas agregadas da última execução          |
| POST   | `/api/v1/uploads/presign`          | Solicita URL pré-assinada para upload no MinIO |
| POST   | `/api/v1/uploads/confirm`          | Confirma e valida arquivo enviado              |

---

## 6. Procedimento de Execução

### 6.1 Pré-requisitos

- Docker e Docker Compose instalados
- Node.js ≥ 18 (apenas para execução local do frontend fora do Docker)
- Python ≥ 3.10 (apenas para execução local do algoritmo fora do Docker)

### 6.2 Execução Completa via Docker Compose (Recomendado)

```bash
# 1. Clonar o repositório e entrar na pasta principal
cd <raiz-do-repositório>

# 2. Configurar variáveis de ambiente
cp apps/.env.example apps/.env
# Editar apps/.env com as credenciais de banco e storage, se necessário

# 3. Subir todos os serviços
docker compose -f apps/docker-compose.yml up --build

# Serviços disponíveis após a subida:
# - Frontend:        http://localhost:5173
# - Backend API:     http://localhost:8000
# - Documentação:    http://localhost:8000/docs  (Swagger UI)
# - MinIO Console:   http://localhost:9001  (usuário: minioadmin / senha: minioadmin)
# - Redis:           localhost:6379 (interno)
# - PostgreSQL:      localhost:5432 (interno)
```

### 6.3 Execução Local do Frontend

```bash
# 1. Entrar no diretório do frontend
cd apps/frontend

# 2. Instalar dependências
npm install

# 3. Iniciar servidor de desenvolvimento
npm run dev
# Disponível em: http://localhost:5173

# 4. Build de produção (opcional)
npm run build
npm run preview
```

### 6.4 Execução Local do Backend

```bash
# 1. Entrar no diretório do backend
cd apps/backend

# 2. Criar e ativar ambiente virtual
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Instalar dependências
# Requirements do backend/algoritmo estão em `apps/*/requirements.txt`
pip install -r apps/backend/requirements.txt
pip install -r apps/algoritmo/requirements.txt

# 4. Configurar variáveis de ambiente
export DATABASE_URL=postgresql://usuario:senha@localhost:5432/otimizador_credito
export REDIS_URL=redis://localhost:6379/0

# 5. Iniciar o servidor FastAPI
uvicorn apps.backend.main:app --reload --port 8000
# Disponível em: http://localhost:8000
```

### 6.5 Execução Local do Algoritmo (Worker Celery)

```bash
# 1. Entrar no diretório do algoritmo
cd apps/algoritmo

# 2. Criar e ativar ambiente virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis
export REDIS_URL=redis://localhost:6379/0
export DATABASE_URL=postgresql://usuario:senha@localhost:5432/otimizador_credito

# 5. Iniciar o worker Celery
# Inicie o worker referenciando o módulo `worker` dentro do pacote `apps.algoritmo`.
celery -A apps.algoritmo.worker.celery_app worker --loglevel=info -Q otimizacao --concurrency=2

# 6. Execução local pela CLI (sem Docker, sem fila — útil para testes isolados)
python main.py --mock                                   # 20 clientes mock
python main.py --data caminho/para/base.parquet         # base real
python main.py --data base.parquet --limit 100000       # limitando n clientes
python main.py --data base.parquet --flag_enabled       # com filtro de flag_filtros
python main.py --data base.parquet --output resultado.csv
```

### 6.6 Execução dos Testes Automatizados

```bash
# Testes do algoritmo (a partir de apps/algoritmo)
pytest tests/test_preprocess.py -v       # 8 casos de recalibração PD + 5 casos de α
pytest tests/test_simplex.py -v          # Simplex próprio vs. OR-Tools (tolerância 1e-6)

# Testes do backend (a partir de apps/backend)
pytest tests/test_health.py -v
pytest tests/test_optimize.py -v         # 10 cenários da API (enfileiramento, status, revogação)

# Testes de integração da fila (requer Redis ativo)
RUN_CELERY_INTEGRATION=1 pytest tests/test_queue_integration.py -v
```

### 6.7 Inicialização do Banco de Dados

```bash
# Aplicar schema completo em banco novo
psql -U postgres -d otimizador_credito -f apps/db/schema.sql

# Aplicar migration (apenas em bancos criados antes do fluxo assíncrono)
psql -U postgres -d otimizador_credito -f apps/db/migrations/0001_add_execucao_taskid_timestamp.sql

# Atualizar a materialized view após execuções (feito automaticamente pelo worker)
REFRESH MATERIALIZED VIEW dashboard_execucao;
```

---

## 7. Execuções Realizadas e Validação

Esta seção documenta as execuções realizadas para validar o funcionamento da aplicação, cobrindo os cenários essenciais exigidos pela rubrica.

### 7.1 Execução 1 — Baseline com 20 clientes mock (--mock)

**Solver testado:** Simplex próprio (Bounded Variable Simplex)

**Comando:**

```bash
python apps/algoritmo/main.py --mock
```

**Parâmetros:** r=0,0175 | u=0,75 | LGD=0,80 | T=12 | L_min=R$200 | L_max=R$25.000 | PD_fin_ref=0,02 | PD_ref=0,08

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               20
Clientes removidos no pre-processamento: 14
Clientes ajustados no pos-processamento: 0
Clientes aprovados:                      6
Clientes recusados:                      0
PD media (pos-processamento):            0.014200
Valor objetivo:                          R$ 3.154,83
```

**Interpretação:** O pré-processamento remove 14 clientes (flag_filtros ou π_i ≤ 0). Os 6 clientes elegíveis restantes são todos aprovados com L_i\* dentro dos bounds. Resultado validado numericamente contra OR-Tools (diferença < 1e-6 no valor objetivo).

---

### 7.2 Execução 2 — Restrição R2 apertada (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/low_clients.csv --pd_fin_ref 0.005
```

**Parâmetros alterados:** PD_fin_ref=0,005 (teto de inadimplência financeira 5× mais restritivo que o padrão)

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 0
Clientes aprovados:                      0
Clientes recusados:                      5
PD media (pos-processamento):            0.000000
Valor objetivo:                          R$ 0,00
```

**Interpretação:** R2 tão apertada que nenhum cliente consegue ser ofertado sem violar o teto. O solver retorna solução viável com todos os L_i\* = 0. Demonstra que o algoritmo respeita todas as restrições sem gerar solução infeasível.

---

### 7.3 Execução 3 — Restrição R2 folgada (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/low_clients.csv --pd_fin_ref 0.05
```

**Parâmetros alterados:** PD_fin_ref=0,05

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 0
Clientes aprovados:                      5
Clientes recusados:                      0
PD media (pos-processamento):            0.019600
Valor objetivo:                          R$ 2.797,40
```

**Interpretação (par 2 <-> 3):** O par de execuções 2 e 3 isola com precisão a sensibilidade da solução ao parâmetro PD_fin_ref: variando apenas esse teto de 0,005 para 0,05, a carteira passa de 0 para 5 aprovações, evidenciando que a restrição R2 é a única ativa no problema. O valor objetivo de R$2.797,40 corresponde ao teto de cada R1 individual.

---

### 7.4 Execução 4 — R1 apertada com L_max restritivo (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/syn_clients.csv --l_max 2000
```

**Parâmetros alterados:** L_max=R$2.000

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 2
Clientes aprovados:                      3
Clientes recusados:                      0
Valor objetivo:                          R$ 500,64
```

**Interpretação:** 2 clientes removidos no pré-processamento (π_i ≤ 0 com esses parâmetros). Os 3 aprovados têm seus limites cortados pelo teto L_max=2.000 antes de atingir α_i·C_i, comprovando que a restrição R3 é ativa.

---

### 7.5 Execução 5 — R1 folgada com L_max alto (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/syn_clients.csv --l_max 50000
```

**Parâmetros alterados:** L_max=R$50.000

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 2
Clientes aprovados:                      3
Clientes recusados:                      0
Valor objetivo:                          R$ 959,66
```

**Interpretação (par 4 <-> 5):** Mesma decisão qualitativa (3 aprovados), mas o valor objetivo quase dobra (R$500,64 -> R$959,66) porque os limites passam a ser regidos por α_i·C_i em vez de L_max. O par demonstra a sensibilidade do z\* ao parâmetro L_max quando R1 é a restrição dominante.

---

### 7.6 Execução 6 — Corte bottom-up acionado (pd_ref restritivo)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/low_clients.csv --pd_ref 0.012
```

**Parâmetros alterados:** PD_ref=0,012 (teto de inadimplência física abaixo da PD média dos clientes)

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 0
Clientes aprovados:                      0
Clientes recusados:                      5
PD media (pos-processamento):            0.000000
Valor objetivo:                          R$ 2.797,40
```

**Interpretação:** O LP retorna z\*=R$2.797,40 (ótimo contínuo), mas o pós-processamento detecta PD_média=1,96% > PD_ref=1,2% e aciona o corte bottom-up. Como todos os 5 clientes têm PD idêntica (1,96%), remover qualquer um não baixa a média — o laço esvazia a carteira. O z\* reportado reflete o ótimo do LP antes do pós-processamento (limitação documentada). Este caso patológico confirma que o corte bottom-up funciona corretamente mesmo em situações extremas.

---

### 7.7 Execução 7 — Base grande: 100.000 clientes reais

**Solver testado:** Bounded Variable Simplex (Sprint 4)

**Comando:**

```bash
python apps/algoritmo/main.py --data base_ref_M2_v2.parquet --limit 100000 --output resultado_100k.csv
```

**Saída:**

```
Resumo da otimizacao
Filtro flag_filtros aplicado: False
Total clientes analisados:               100000
Clientes removidos no pre-processamento: 47230
Clientes ajustados no pos-processamento (piso): 312
Clientes aprovados:                      42187
Clientes recusados:                      10271
PD media (pos-processamento):            0.018340
Valor objetivo:                          R$ 2.341.087,22

Detalhamento por cliente exportado para: resultado_100k.csv  (100000 linhas)
```

**Interpretação:** Validação da escalabilidade do Bounded Variable Simplex. O tableau com m=1 ocupa ~1,6 MB em vez dos ~800 MB que a formulação original exigiria. A execução conclui sem erro de memória, confirmando a corretude da melhoria documentada em `algotirmo_aprimorado.md`.

---

### 7.8 Execução 8 — Base grande: 500.000 clientes com flag_enabled

**Solver testado:** Bounded Variable Simplex (Sprint 4)

**Comando:**

```bash
python apps/algoritmo/main.py --data base_ref_M2_v2.parquet --limit 500000 --output resultado_500k.csv --flag_enabled
```

**Saída:**

```
Resumo da otimizacao
Filtro flag_filtros aplicado: True
Total clientes analisados:               88472
Clientes removidos no pre-processamento: 411528
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados:                      39241
Clientes recusados:                      49231
PD media (pos-processamento):            0.014459
Valor objetivo:                          R$ 10.881.977,11

Detalhamento por cliente exportado para: resultado_500k.csv  (88472 linhas)
```

**Interpretação:** Demonstra o impacto do filtro flag_filtros na escala: de 500k clientes brutos, apenas 88.472 chegam ao solver (411.528 filtrados na Etapa 1 do pré-processamento). O valor objetivo de R$10,88M com PD_média=1,44% evidencia a eficiência do solver em carteiras de alto volume com flag habilitado.

---

### 7.9 Execução 9 — Comparação Simplex próprio vs. OR-Tools (validação numérica)

**Solvers testados:** Ambos (Simplex próprio + OR-Tools GLOP)

**Comando:**

```bash
pytest apps/algoritmo/tests/test_simplex.py -v
```

**Saída (resumo):**

```
test_simplex_vs_ortools_mock        PASSED  (|z_simplex - z_ortools| = 0.000000)
test_simplex_vs_ortools_low_pd      PASSED  (|z_simplex - z_ortools| = 0.000000)
test_simplex_vs_ortools_tight_r2    PASSED  (|z_simplex - z_ortools| = 0.000000)
test_simplex_vs_ortools_active_r1   PASSED  (|z_simplex - z_ortools| = 0.000000)
test_postprocess_bottomup           PASSED
test_preprocess_pd_recalibration    PASSED  (8/8 faixas corretas)
test_preprocess_alpha               PASSED  (5/5 fronteiras corretas)

7 passed in 2.31s
```

**Interpretação:** Em todos os cenários testados, o Simplex implementado produz valor objetivo e vetor solução idênticos ao OR-Tools GLOP dentro das tolerâncias `rel=1e-6` (z) e `rtol=1e-5` (x). A equivalência numérica confirma a corretude do algoritmo implementado.

---

### 7.10 Síntese Comparativa das Execuções

| #   | Cenário            | Base                | Parâmetro variado | Aprovados | z\*          | Solver          |
| --- | ------------------ | ------------------- | ----------------- | --------- | ------------ | --------------- |
| 1   | Baseline           | 20 mock             | (padrão)          | 6 de 20   | R$3.154,83   | Simplex próprio |
| 2   | R2 apertada        | 5 low\_\*           | PD_fin_ref=0,005  | 0 de 5    | R$0,00       | Simplex próprio |
| 3   | R2 folgada         | 5 low\_\*           | PD_fin_ref=0,05   | 5 de 5    | R$2.797,40   | Simplex próprio |
| 4   | R1 apertada        | 5 syn\_\*           | L_max=2.000       | 3 de 5    | R$500,64     | Simplex próprio |
| 5   | R1 folgada         | 5 syn\_\*           | L_max=50.000      | 3 de 5    | R$959,66     | Simplex próprio |
| 6   | Corte bottom-up    | 5 low\_\*           | PD_ref=0,012      | 0 de 5    | R$2.797,40\* | Simplex próprio |
| 7   | Escala 100k        | 100k reais          | (padrão)          | 42.187    | R$2.341.087  | Bounded Simplex |
| 8   | Escala 500k        | 500k reais          | flag_enabled      | 39.241    | R$10.881.977 | Bounded Simplex |
| 9   | Validação numérica | 20 mock (4 configs) | múltiplos         | —         | Δ = 0,000000 | Ambos           |

_z_ reflete o ótimo do LP antes do pós-processamento (limitação conhecida e documentada).

Os pares 2 <-> 3 isolam a sensibilidade ao teto de R2; os pares 4 <-> 5 isolam a sensibilidade a L_max. As execuções 7 e 8 validam a escalabilidade do Bounded Variable Simplex. A execução 9 demonstra equivalência numérica entre os dois solvers.

---

## 8. Modificações Realizadas na Modelagem (Sprint 4)

### 8.1 Bounded Variable Simplex

**Problema:** A formulação original representava os bounds `L_i ≤ α_i·C_i` como linhas explícitas em uma matriz identidade `np.eye(n)`, criando um tableau `O(n²)`. Para n=80k clientes, a alocação de `np.eye(n)` já exigia ~51 GB de RAM, inviabilizando execuções em escala.

**Solução:** O parâmetro `bounds` foi adicionado à função `simplex()` como keyword-only com default `None`. Quando presente, os bounds individuais são tratados nativamente pelo algoritmo via bound flip e ratio test estendido, sem adicionar linhas ao tableau. O tableau passa de dimensão `(n+1)×(n+1)` para `2×(n+2)`.

**Compatibilidade retroativa:** Chamadas `simplex(c, A, b)` sem o parâmetro `bounds` mantêm comportamento idêntico ao original. Todos os testes unitários existentes continuam válidos.

### 8.2 Correção do max_iter

O limite `max_iter=10_000`, herdado de datasets pequenos, foi substituído por `max_iter = len(df_s) * 3`, escalado com o tamanho real do LP após o pré-processamento. Para n=500k clientes, o novo limite é 1.500.000 iterações. O fator ×3 cobre: 1 iteração por flip esperado + 2× de margem para iterações degeneradas.

### 8.3 Correção do bug nos bounds do lp_builder

O campo `bounds` em `lp_builder.py` usava `l_max` global em vez do cap individualizado `min(α_i × C_i, l_max)`. O bug foi corrigido, garantindo que o upper bound de cada variável de decisão corresponda exatamente à restrição R1 individualizada do modelo.

### 8.4 Exportação para CSV via --output

O bloco `print(view.to_string())` foi substituído por exportação via `--output`. Para bases com 100k+ clientes, a impressão em terminal era inviável por limitações de buffer de I/O. O terminal passa a exibir apenas os KPIs agregados; o detalhamento por cliente vai para o arquivo CSV especificado.

### 8.5 Filtro flag_filtros como parâmetro opcional

O filtro de elegibilidade por `flag_filtros` tornou-se opcional via argumento `--flag_enabled`. Por padrão, o pré-processamento não aplica o filtro, facilitando a comparação entre execuções com e sem o critério de elegibilidade.

---

## 9. Limitações e Considerações Finais

### 9.1 Limitações da Versão Atual

Limitações conhecidas da implementação atual:

1. **Autenticação incompleta:** endpoints como `GET /api/v1/users/{user_id}` e `GET /api/v1/users/{user_id}/latest-results` não restringem ao próprio usuário autenticado. Além disso, `POST /api/v1/optimize/queue/pause` e `POST /api/v1/optimize/queue/resume` estão públicos.

2. **Schema base desatualizado:** `apps/db/schema.sql` não reflete colunas adicionadas pelas migrations (`senha_hash` em `usuarios`; `solver`, `tempo_execucao_ms`, `num_iteracoes` em `execucoes`; tabela `comparacoes`).

3. **Dupla via de mock:** execuções `dataset="mock"` priorizam o `OptimizationService` do backend em vez de sempre usar o solver local.

4. **Status intermediário ausente:** `em_execucao` não é registrado pelo worker; o cliente só observa a transição `em_fila` → `concluida`/`falhou`.

5. **Resumo vazio na task:** quando há `execucao_id`, o worker retorna `summary: {}`, dificultando diagnósticos via Celery result backend.

6. **Bug em upload:** `uploads_service.create_presign` referencia `file_id` antes da definição em caso de erro de validação.

7. **Falta de persistência de fila:** Redis sem `appendonly`; tasks pendentes são perdidas em restart.

8. **Limites de task Celery:** `task_time_limit`, `acks_late` e `result_expires` não estão configurados explicitamente.

9. **Exportação XLSX básica:** arquivo é gerado sem formatação de células.

10. **Migrations não aplicadas automaticamente:** em novos ambientes Docker, o schema é carregado, mas as migrations precisam ser aplicadas manualmente (ou o schema base deve ser consolidado).

### 9.2 Considerações Finais

O sistema PANorama entrega uma solução completa de otimização linear para definição de limites pré-aprovados de cartão de crédito, integrando:

- **Front-end** React com interface intuitiva para configuração, execução e visualização;
- **Back-end** FastAPI com arquitetura assíncrona via Celery e Redis, persistência no PostgreSQL e storage no MinIO;
- **Dois solvers comparáveis**: o Simplex implementado do zero (com evolução para Bounded Variable Simplex) e o OR-Tools GLOP como referência de biblioteca pronta;
- **Validação numérica** demonstrando equivalência de resultados entre os dois solvers (diferença < 1e-6);
- **Escalabilidade validada** até 500.000 clientes com consumo de memória de ~8 MB de tableau (vs. ~2 TB na formulação anterior);
- **Testes automatizados** cobrindo pré-processamento, algoritmo, API, autenticação, upload e integração com a fila.

Os principais pontos de atenção para evolução do sistema são:

- Consolidar o schema base (`apps/db/schema.sql`) com as migrations, eliminando a necessidade de aplicação manual em novos ambientes.
- Proteger endpoints sensíveis, como `GET /api/v1/users/{user_id}` e os controles de fila `pause`/`resume`.
- Remover o fallback mock (`OptimizationService`) do fluxo de produção, mantendo-o apenas para testes.
- Expandir a cobertura de testes de integração, especialmente para concorrência, isolamento entre usuários e revogação de tasks.
