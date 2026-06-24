# Back-end e Otimizador da aplicação

## 1. Visão geral

&ensp;O back-end do PANORAMA é uma API Python escrita com FastAPI. Ele expõe endpoints para criar e acompanhar execuções de otimização de limite de cartão de crédito, consultar resultados por cliente, visualizar métricas agregadas no dashboard e exportar os resultados processados.

&ensp;A API foi construída para ser compatível com o schema PostgreSQL definido em `apps/db/schema.sql` e com as migrations em `apps/db/migrations/`. Os componentes ativos do sistema são:

- `usuarios`: cadastro de usuários da plataforma, com autenticação por senha hash (bcrypt) e tokens JWT.
- `execucoes`: metadados de cada rodada de otimização, incluindo rastreio de fila, storage e solver utilizado.
- `resultados`: uma linha por par (execução, cliente).
- `uploads`: metadados de arquivos enviados para o storage externo (MinIO).
- `comparacoes`: comparações entre os solvers `bounded_simplex` e `or_tools`.
- `execucao_mais_recente`: view da última execução concluída por usuário.
- `resultados_ultima_execucao`: view dos resultados da última execução por usuário.
- `dashboard_execucao`: materialized view com métricas agregadas.

&ensp;A API orquestra o ciclo de vida das execuções em `execucoes`, persiste o estado no PostgreSQL e devolve os resultados ao front-end. A computação pesada é delegada a um worker Celery que consome a fila Redis, deixando os endpoints HTTP livres durante a otimização. O upload de bases de dados usa o MinIO com URL pré-assinada, de modo que o arquivo não trafega pelo back-end.

&ensp;O fluxo principal de execução é assíncrono: o endpoint `POST /api/v1/executions` cria o registro de execução em `execucoes` com status `em_fila`, enfileira a task no Celery e retorna imediatamente `202 Accepted` com `execucao_id` e `task_id`. O worker é responsável por executar o pipeline e persistir os `resultados` na tabela `resultados`, atualizando `execucoes` para `concluida` ou `falhou` ao final.

&ensp;O endpoint `/api/v1/optimize` é uma rota explícita de enfileiramento que também cria um registro em `execucoes` com `status = 'em_fila'`, publica a task no Celery/Redis e retorna o `task_id`. Dessa forma, mesmo chamadas externas ou manuais à fila ficam rastreáveis no banco. Internamente, `POST /api/v1/executions` e `POST /api/v1/run` usam o mesmo padrão assíncrono. O `optimization_service.py` continua a disponibilizar uma implementação mock para execuções `mock`, enquanto o fluxo de produção para arquivos utiliza o solver real.

## 2. Estrutura de pastas

&ensp;A implementação do back-end está localizada em `apps/backend`, seguindo a estrutura modular já existente no projeto:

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

&ensp;Responsabilidade de cada camada:

- `routers`: definem os endpoints HTTP e delegam para services.
- `schemas`: validam entradas e saídas com Pydantic.
- `services`: concentram regras de negócio e orquestração.
- `repositories`: concentram consultas SQL e acesso ao PostgreSQL.
- `core`: contém configurações, conexão com banco, logging, autenticação, JWT e storage.
- `dependencies`: injeta dependências FastAPI (conexão, autenticação, etc.).
- `tests`: testes unitários e de integração.
- `bruno/`: testes de contrato HTTP com Bruno CLI.

### 2.1 Detalhes dos módulos de configuração e infra

#### `core/config.py`

&ensp;Centraliza todas as variáveis de ambiente e definições de configuração da aplicação:

- Banco de dados: `DATABASE_URL`, `POSTGRES_DSN`, `SUPABASE_DB_URL`.
- Parâmetros default do otimizador: `r`, `u`, `lgd`, `T`, `l_min`, `l_max`, `pd_ref`, `pd_fin_ref`.
- Upload: `UPLOAD_MAX_MB`, `UPLOAD_ALLOWED_TYPES`, `PRESIGN_EXPIRATION_SECONDS`.
- Storage MinIO/S3: `STORAGE_ENDPOINT_URL`, `STORAGE_PUBLIC_ENDPOINT_URL`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY`, `STORAGE_BUCKET`, `STORAGE_REGION`, `STORAGE_USE_SSL`.
- JWT: `JWT_SECRET`, `JWT_ALGORITHM`, `JWT_EXPIRATION_MINUTES`.
- Caminho legado de arquivo: `DATA_PATH`.

&ensp;A propriedade `db_dsn` retorna a primeira variável de banco configurada na ordem: `DATABASE_URL` → `POSTGRES_DSN` → `SUPABASE_DB_URL`.

#### `core/database.py`

&ensp;Gerencia a conexão assíncrona com PostgreSQL via `asyncpg`, inicializa o pool de conexões e fornece a dependência `get_connection` para injeção nos routers.

#### `core/db.py`

&ensp;Utilitários adicionais para manipulação de banco de dados, incluindo `get_db_conn` para acesso ao pool diretamente e helpers de transação.

#### `core/logging.py`

&ensp;Configura o sistema de logging da aplicação com níveis apropriados para desenvolvimento e produção.

#### `core/auth.py`

&ensp;Funções de autenticação e autorização:

- `hash_password` / `verify_password`: uso de `bcrypt`.
- `create_access_token` / `decode_access_token`: uso de `python-jose` com algoritmo `HS256`.

&ensp;O token JWT contém `sub` (usuário) e `exp` (expiração). A expiração padrão é de 24 horas.

#### `core/storage.py`

&ensp;Inicializa e gerencia a conexão com MinIO/S3 (cliente boto3), fornecendo funções para:

- Geração de URLs pré-assinadas.
- Upload e download de arquivos.
- Validação de existência de objetos.
- Deleção de objetos.

#### `dependencies/auth.py`

&ensp;Dependências FastAPI reutilizáveis para extração e validação do token Bearer:

```python
from fastapi import Depends
from apps.backend.dependencies.auth import get_current_user

@router.get("/api/v1/users/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    ...
```

&ensp;`get_current_user` decodifica o token, extrai `sub` como `usuario_id` e busca o usuário no banco. Se o token for inválido ou o usuário não existir, retorna `401 Unauthorized`.

#### `tests/conftest.py`

&ensp;Fixtures e configuração comum para testes (client FastAPI, banco de teste, mock de Redis, etc.).

#### `tests/test_auth.py`

&ensp;Testes de autenticação JWT: criação/decodificação de token, registro, login e proteção de rotas.

#### `tests/test_comparisons.py`

&ensp;Testes de comparação entre solvers e filtro do dashboard: exclusão de execuções de comparação e idempotência por `primary_execucao_id`.

#### `bruno/`

&ensp;Coleção de testes de contrato HTTP usando o runner Bruno CLI. Inclui casos de teste para todos os endpoints agrupados em diretórios por feature.

#### `README.md` e `fluxo_upload_otimizacao.md`

&ensp;Documentação adicional do módulo backend e fluxos específicos de upload.

### 2.2 Detalhes dos services (camada de negócio)

&ensp;Os services centralizam a lógica de negócio e orquestração, sendo consumidos pelos routers.

#### `execution_service.py`

&ensp;Orquestra o ciclo de vida das execuções:

- Criação e validação de execuções.
- Verificação de concorrência (uma execução ativa por usuário).
- Enfileiramento no Celery.
- `complete_existing`: endpoint manual para marcar execução como concluída a partir de resultados já persistidos.

&ensp;Observações: não possui método de falha (o router chama `ExecutionRepository.fail` diretamente). O `OptimizationService` é injetado mas não utilizado no fluxo de produção.

#### `optimization_service.py`

&ensp;Implementação mock para geração sintética de resultados de otimização. No fluxo atual, o worker (`apps/algoritmo/tasks.py`) importa e chama diretamente essa classe do backend para execuções `dataset = "mock"`, gerando as linhas que serão persistidas em `resultados`. Caso ocorra qualquer erro na importação ou execução do `OptimizationService`, o worker cai no solver local e, em último caso, no fallback `_fallback_result`. Essa dependência worker → backend não é ideal e deve ser eliminada em refatorações futuras.

#### `result_service.py`

&ensp;Gerencia as consultas aos resultados das execuções:

- Recuperação de resultados por execução.
- Filtragem de resultados (aprovados, rejeitados).
- Resultados da última execução concluída do usuário.

#### `dashboard_service.py`

&ensp;Fornece métricas agregadas a partir da materialized view `dashboard_execucao`:

- Listagem paginada de dashboards por usuário.
- Dashboard da execução mais recente.
- Dashboard de uma execução específica.

#### `export_service.py`

&ensp;Gera exportações dos resultados em CSV ou XLSX (básico, sem formatação).

#### `uploads_service.py`

&ensp;Gerencia o ciclo de vida de uploads de arquivo:

- Geração de URLs pré-assinadas no MinIO.
- Confirmação e validação de formato (CSV/Parquet).
- Atualização de status (`pending` → `uploaded` → `validated`/`rejected`).

#### `optimizer.py`

&ensp;Interface com a fila Celery:

- `enqueue_optimization`: publica task no Redis.
- `get_task_status`: consulta status de task.
- `revoke_task`: revoga task.
- `pause_queue` / `resume_queue`: controle de consumo da fila.

&ensp;A função `run_optimization` síncrona existe no arquivo mas não é utilizada pelos routers atuais.

### 2.3 Detalhes dos repositories (camada de acesso a dados)

#### `user_repository.py`

&ensp;Operações CRUD para usuários:

- Criação de usuário (com `senha_hash`).
- Busca por ID ou email.
- Busca por email com senha (`get_by_email_with_password`) para login.

#### `execution_repository.py`

&ensp;Operações para o ciclo de vida das execuções:

- `create_enqueued`: cria execução com `status = em_fila`.
- `update_task_id`: grava o `task_id` do Celery.
- Busca por ID com validação de propriedade (`usuario_id`).
- Listagem paginada de execuções por usuário.
- Atualização de status, timestamps e métricas.
- Verificação de execução ativa por usuário.
- `refresh_dashboard`: atualiza a materialized view.

#### `result_repository.py`

&ensp;Operações para os resultados:

- Inserção em lote (bulk insert) de resultados processados.
- Busca de resultados por execução.
- Filtro de aprovados vs. rejeitados.
- Consulta da view `resultados_ultima_execucao`.
- `metrics_for_execution`: cálculo de métricas agregadas.
- `export_rows`: consulta para exportação.

#### `uploads_repository.py`

&ensp;Operações para gerenciamento de uploads:

- Criação de registro de upload (`status = pending`).
- Atualização de status.
- Busca por `file_id` e validação de propriedade (`usuario_id`).
- Gravação de `file_format` e `validation_error`.

#### `dashboard_repository.py`

&ensp;Consultas especializadas para o dashboard:

- Busca na materialized view `dashboard_execucao`.
- Filtro por usuário.
- Exclusão de execuções que fazem parte de `comparacoes`.

#### `comparison_repository.py`

&ensp;Funções de módulo para comparações entre solvers:

- `insert_comparacao`: insere registro de comparação.
- `get_comparacao`: busca comparação por ID.
- `get_comparacao_by_execucao`: busca por execução bounded, ortools ou primária.
- `consolidate_comparacao`: calcula e grava deltas.

### 2.4 Detalhes dos routers (camada HTTP)

#### `auth.py`

&ensp;Autenticação pública:

- `POST /api/v1/auth/register` — cria usuário e retorna token.
- `POST /api/v1/auth/login` — autentica e retorna token.

#### `health.py`

&ensp;Healthcheck público:

- `GET /health`.

#### `users.py`

&ensp;Gerenciamento de usuários (requer token):

- `GET /api/v1/users/me` — usuário autenticado.
- `GET /api/v1/users/{user_id}` — busca por ID.
- `GET /api/v1/users/by-email/{email}` — busca por email.
- `GET /api/v1/users/{user_id}/latest-execution` — última execução concluída.
- `GET /api/v1/users/{user_id}/latest-results` — resultados da última execução.

#### `executions.py`

&ensp;Ciclo de vida das execuções (requer token):

- `POST /api/v1/executions` — cria e enfileira execução.
- `GET /api/v1/executions` — lista execuções do usuário.
- `GET /api/v1/executions/{execution_id}` — detalhe de uma execução.
- `GET /api/v1/executions/{execution_id}/status` — consulta status.
- `POST /api/v1/executions/{execution_id}/complete` — marca como concluída (manual).
- `POST /api/v1/executions/{execution_id}/fail` — marca como falha.
- `DELETE /api/v1/executions/{execution_id}` — remove execução.

#### `results.py`

&ensp;Consulta de resultados (requer token):

- `GET /api/v1/executions/{execution_id}/results`.
- `GET /api/v1/executions/{execution_id}/results/{client_id}`.
- `GET /api/v1/executions/{execution_id}/approved-results`.
- `GET /api/v1/executions/{execution_id}/rejected-results`.

#### `dashboard.py`

&ensp;Métricas agregadas (requer token):

- `GET /api/v1/dashboard`.
- `GET /api/v1/dashboard/latest`.
- `GET /api/v1/dashboard/executions/{execution_id}`.

#### `exports.py`

&ensp;Exportação de resultados (requer token):

- `GET /api/v1/executions/{execution_id}/export/csv`.
- `GET /api/v1/executions/{execution_id}/export/xlsx`.
- `GET /api/v1/executions/{execution_id}/export/approved/csv`.

#### `uploads.py`

&ensp;Gerenciamento de uploads (requer token):

- `POST /api/v1/uploads/presign` — gera URL pré-assinada.
- `POST /api/v1/uploads/confirm` — confirma upload e valida formato.

#### `optimize.py`

&ensp;Interface direta da fila de otimização:

- `GET /api/v1/optimize/defaults` — parâmetros padrão (público).
- `POST /api/v1/optimize` — enfileira otimização (requer token).
- `GET /api/v1/optimize/tasks/{task_id}` — consulta status/resultado de task (requer token).
- `DELETE /api/v1/optimize/tasks/{task_id}` — revoga task (requer token).
- `POST /api/v1/optimize/queue/pause` — pausa fila (público no código atual).
- `POST /api/v1/optimize/queue/resume` — retoma fila (público no código atual).

#### `run.py`

&ensp;Rota composta que unifica upload + execução (requer token):

- `POST /api/v1/run` — inicia execução mock ou gera URL pré-assinada para arquivo.
- `POST /api/v1/run/upload` — upload direto de arquivo pelo backend.
- `POST /api/v1/run/confirm` — confirma upload e dispara execução.

#### `comparisons.py`

&ensp;Comparação entre solvers (requer token, prefixo hardcoded `/api/v1/comparisons`):

- `POST /api/v1/comparisons` — cria par de execuções (uma por solver).
- `GET /api/v1/comparisons/{comparacao_id}` — retorna métricas consolidadas.
- `GET /api/v1/comparisons/by-execucao/{execucao_id}` — busca comparação por execução.

## 3. Segurança e isolamento entre usuários

&ensp;O back-end utiliza autenticação baseada em JWT Bearer token. O fluxo é:

1. Cliente chama `POST /api/v1/auth/register` ou `POST /api/v1/auth/login` para obter um token.
2. Em requisições subsequentes, o cliente envia o header `Authorization: Bearer <token>`.
3. O back-end extrai `usuario_id` do claim `sub` e sobrescreve qualquer `usuario_id` enviado pelo cliente.

&ensp;Endpoints públicos (não exigem token):

- `GET /health`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/optimize/defaults`
- `POST /api/v1/optimize/queue/pause`
- `POST /api/v1/optimize/queue/resume`

&ensp;Todas as rotas de negócio exigem token Bearer.

&ensp;As principais regras de isolamento implementadas são:

- Consultas por execução sempre validam `execucao_id` junto com `usuario_id` do token.
- Resultados de uma execução só são retornados se a execução pertencer ao usuário autenticado.
- A view `execucao_mais_recente` é sempre filtrada por `usuario_id`.
- Antes de criar uma nova execução, o back-end verifica se o usuário já possui execução com status `em_fila` ou `em_execução`.
- Caso exista execução ativa para o mesmo usuário, a API retorna `409 Conflict`.

&ensp;**Limitações de segurança da versão atual:**

- `GET /api/v1/users/{user_id}` permite consultar qualquer usuário por ID, não restringindo ao usuário autenticado.
- `GET /api/v1/users/{user_id}/latest-execution` e `GET /api/v1/users/{user_id}/latest-results` possuem o mesmo comportamento.
- Os endpoints `POST /api/v1/optimize/queue/pause` e `POST /api/v1/optimize/queue/resume` não exigem autenticação, permitindo que qualquer cliente pare ou retome o consumo da fila.

## 4. Banco de dados e persistência

### 4.1 Conexão e configuração

&ensp;A API utiliza PostgreSQL/Supabase por meio de `asyncpg`. A conexão é inicializada no ciclo de vida da aplicação em `apps/backend/main.py`, e as rotas que dependem de banco recebem uma conexão via dependência `get_connection` ou acessam o pool diretamente em `request.app.state.db_pool`.

&ensp;As variáveis de ambiente aceitas para configurar o banco são:

```env
DATABASE_URL=postgresql://usuario:senha@host:5432/postgres
POSTGRES_DSN=postgresql://usuario:senha@host:5432/postgres
SUPABASE_DB_URL=postgresql://usuario:senha@host:5432/postgres
```

&ensp;Basta definir uma delas. Caso nenhuma esteja configurada, o endpoint `/health` continua disponível, mas as rotas que dependem do banco retornam erro `503 Service Unavailable`.

&ensp;O schema completo está em `apps/db/schema.sql`. O schema base já reflete a maior parte das tabelas (incluindo `tempo_execucao_seg` em `execucoes`), mas as seguintes migrations ainda devem ser aplicadas para ambientes novos ou atualizados:

- `apps/db/migrations/0001_add_execucao_taskid_timestamp.sql` — adiciona `task_id` e `timestamp_enfileirado` à tabela `execucoes`.
- `apps/db/migrations/0002_add_solver_and_comparisons.sql` — adiciona `solver`, `tempo_execucao_ms`, `num_iteracoes` em `execucoes`, recria o índice de execução ativa por usuário/solver e cria a tabela `comparacoes`.
- `apps/db/migrations/0003_add_senha_hash_to_usuarios.sql` — adiciona `senha_hash` em `usuarios`.
- `apps/db/migrations/0004_add_primary_execucao_id.sql` — adiciona `primary_execucao_id` em `comparacoes`.

&ensp;Recomenda-se manter o schema base e as migrations alinhados ou consolidá-los em uma única migration inicial.

### 4.2 Modelo de dados

&ensp;O schema completo está em `apps/db/schema.sql` e nas migrations. As seções abaixo descrevem cada entidade e suas responsabilidades.

#### Tabela `usuarios`

&ensp;Registra os usuários da plataforma. Cada usuário possui seu próprio histórico de execuções e pode rodar otimizações simultaneamente a outros usuários.

Campos principais:

- `usuario_id`: chave primária (`BIGSERIAL`).
- `nome`, `email`: identificação do usuário. O campo `email` possui restrição `UNIQUE`.
- `senha_hash`: hash da senha usando bcrypt (`VARCHAR(256)`, obrigatório).
- `criado_em`: timestamp de criação com fuso horário (`TIMESTAMPTZ`).

#### Tabela `execucoes`

&ensp;Registra cada rodada de otimização disparada por um usuário. É a entidade central do sistema.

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

&ensp;Os status suportados são:

| Status        | Significado                                                   |
| ------------- | ------------------------------------------------------------- |
| `em_fila`     | Task publicada no Redis, aguardando worker.                   |
| `em_execucao` | Status conceitual; não é gravado pelo worker atual.           |
| `concluida`   | Solver concluiu com sucesso; `resultados` populados.          |
| `falhou`      | Erro no pipeline; `mensagem_erro` preenchida.                 |
| `revogada`    | Task cancelada via `DELETE /api/v1/optimize/tasks/{task_id}`. |

&ensp;Regras de integridade aplicadas pelo schema:

- Apenas uma execução ativa por usuário: status `em_fila` ou `em_execucao` são mutuamente exclusivos por `usuario_id` e `solver` (índice único parcial).
- `timestamp_inicio >= timestamp_enfileirado` e `timestamp_fim >= timestamp_inicio`.
- Ao concluir, `valor_objetivo_lp` e `lucro_total_realizado` devem existir (restrição `CHECK`).

#### Tabela `resultados`

&ensp;Armazena uma linha por par (execução, cliente), com snapshot completo dos atributos usados no LP e da decisão final.

Campos principais:

- `execucao_id`, `cliente_id`: chave primária composta.
- Snapshot dos atributos do LP: `pd_original`, `pd_recalibrada`, `faixa_pd`, `alpha`, `lgd`, `retorno_esperado`, `pi_unit`, `p`.
- Variáveis de decisão: `l_otimo_lp` (solução contínua do simplex), `l_final` (após piso e arredondamento).
- Contribuição para o lucro: `lucro_lp`, `lucro_realizado`.
- Fluxo de aprovação: `elegivel`, `aprovado`, `motivo_rejeicao`.

#### Tabela `uploads`

&ensp;Registra os metadados de arquivos enviados para o storage externo (MinIO) antes de serem usados em uma execução.

Campos principais:

- `file_id`: UUID do arquivo (chave primária).
- `usuario_id`: dono do upload (FK para `usuarios`).
- `status`: ciclo de vida do arquivo — `pending`, `uploaded`, `validated`, `rejected`.
- `original_filename`: nome original informado no upload.
- `content_type`, `size_bytes`: metadados do arquivo.
- `storage_bucket`, `storage_key`: caminho do objeto no MinIO/S3.
- `file_format`: formato detectado (`csv` ou `parquet`).
- `validation_error`: motivo de rejeição quando `status = rejected`.

&ensp;A relação com execuções é feita por `execucoes.file_id → uploads.file_id`. Apenas uploads com `status = validated` podem ser referenciados em novas execuções.

#### Tabela `comparacoes`

&ensp;Armazena comparações entre os solvers `bounded_simplex` e `or_tools`.

Campos principais:

- `comparacao_id`: chave primária.
- `usuario_id`: dono da comparação.
- `execucao_bounded_id`, `execucao_ortools_id`: FKs para as execuções de cada solver.
- `primary_execucao_id`: execução primária associada, usada para idempotência e busca.
- `status`: `em_execucao`, `concluida` ou `falhou`.
- `delta_objetivo`, `delta_tempo_ms`: diferenças entre os solvers.
- `timestamp_criado`, `timestamp_concluido`.

&ensp;Execuções vinculadas a comparações são excluídas das consultas de dashboard.

#### Views auxiliares

&ensp;Duas views simplificam as consultas mais frequentes do back-end:

- `execucao_mais_recente`: retorna a última execução `concluida` de cada usuário, usando `DISTINCT ON (usuario_id)` ordenado por `timestamp_inicio DESC`. O back-end sempre filtra por `usuario_id` ao consultar esta view.
- `resultados_ultima_execucao`: join entre `resultados` e `execucao_mais_recente`. Retorna os resultados da última execução concluída de cada usuário.

#### Materialized view `dashboard_execucao`

&ensp;Pré-computa métricas agregadas por execução para reduzir o custo das consultas de dashboard. Os campos calculados incluem volumes (total, aprovados, rejeitados), taxa de aprovação, exposição total, limite médio e PD média da carteira aprovada.

&ensp;A view deve ser atualizada após cada execução concluída ou remoção de execução:

```sql
REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao;
```

&ensp;O `CONCURRENTLY` exige o índice único em `(execucao_id)` e permite leituras durante o refresh. O worker executa esse comando ao final do fluxo de conclusão. O endpoint `DELETE /api/v1/executions/{id}` executa `REFRESH MATERIALIZED VIEW dashboard_execucao` (sem `CONCURRENTLY`).

### 4.3 Relação com Celery e Redis

&ensp;O Redis armazena o estado temporário das tasks (resultado intermediário e metadados Celery). O PostgreSQL mantém o histórico permanente e auditável. O fluxo de estado é:

1. Back-end publica task no Redis e grava `task_id` + `status = em_fila` em `execucoes`.
2. Worker consome a task e executa o pipeline.
3. Ao concluir, o worker grava os `resultados`, atualiza `execucoes` para `concluida` e dispara o refresh da materialized view.
4. Em caso de falha, o worker grava `status = falhou` e `mensagem_erro`.

&ensp;O Redis não é fonte de verdade de resultados — apenas canal de mensagens e estado efêmero de tasks. Toda consulta de histórico e resultado é feita exclusivamente no PostgreSQL.

### 4.4 Redis — configuração e operação

&ensp;O Redis atua exclusivamente como broker de mensagens e backend de resultados do Celery. Não armazena dados de negócio — toda informação permanente fica no PostgreSQL.

#### TTL do result backend

&ensp;O Celery mantém o resultado de cada task no Redis por 24 horas (`result_expires=86400` — valor padrão, não sobrescrito na configuração atual). Após esse período o resultado é removido automaticamente. Isso significa que o polling via `GET /api/v1/optimize/tasks/{task_id}` só funciona dentro desse intervalo. Para execuções que precisam de histórico além de 24 horas, o `execucao_id` no PostgreSQL é a referência permanente.

&ensp;Para alterar o TTL, adicionar `result_expires` em `apps/algoritmo/worker.py` (a configuração atual não sobrescreve o valor padrão):

```python
celery_app.conf.update(
    result_expires=3600,   # 1 hora (em segundos)
)
```

#### Comportamento em restart

&ensp;Se o Redis reiniciar enquanto há tasks `PENDING` (publicadas mas ainda não consumidas pelo worker), essas mensagens são perdidas — a fila não é persistida por padrão. O banco ficará com execuções travadas em `em_fila`.

&ensp;Para recuperar, execute no banco após identificar o problema:

```sql
UPDATE execucoes
SET    status        = 'falhou',
       mensagem_erro = 'Task perdida por restart do Redis',
       timestamp_fim = NOW()
WHERE  status = 'em_fila'
  AND  timestamp_enfileirado < NOW() - INTERVAL '1 hour';
```

&ensp;Para persistência da fila entre restarts, configurar `appendonly yes` no Redis. No `docker-compose.yml`, substituir a imagem simples por:

```yaml
redis:
  image: redis:7-alpine
  command: redis-server --appendonly yes
  volumes:
    - redis_data:/data
```

#### Comandos de inspeção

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

## 5. Fluxo de execução da otimização

&ensp;O fluxo principal segue o padrão "enfileira e retorna". O backend cria o registro de execução e devolve `202 Accepted` com `execucao_id` e `task_id`; o worker executa o pipeline e persiste resultados.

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

&ensp;Observações operacionais:

- A persistência do worker foi implementada usando `psycopg2` para manter a task síncrona e simples no ambiente Celery.
- O worker nunca grava `status = 'em_execucao'` no banco.
- O worker utiliza `ON CONFLICT DO NOTHING` na inserção de resultados para evitar duplicidade em retries.
- O endpoint `POST /api/v1/executions/{id}/complete` é um endpoint manual/administrativo que recalcula métricas a partir dos resultados já persistidos; não é chamado pelo worker.
- O endpoint `POST /api/v1/optimize` enfileira a task e também cria um registro em `execucoes` (com `status = 'em_fila'`), de modo que o acompanhamento pode ser feito tanto por `task_id` quanto por `execucao_id`.

## 6. WebAPI e endpoints

&ensp;Prefixo padrão das rotas de negócio:

```text
http://localhost:8000/api/v1
```

&ensp;No Docker, a API externa está exposta em:

```text
http://localhost:8001/api/v1
```

&ensp;A rota de healthcheck fica fora do prefixo de negócio:

```text
http://localhost:8000/health
```

### 6.1 Autenticação

| Método | Endpoint               | Descrição                         | Requer token |
| ------ | ---------------------- | --------------------------------- | ------------ |
| `POST` | `/api/v1/auth/register` | Cria um usuário e retorna token.  | Não          |
| `POST` | `/api/v1/auth/login`    | Autentica usuário e retorna token.| Não          |

#### `POST /api/v1/auth/register`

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

#### `POST /api/v1/auth/login`

- **Descrição**: autentica um usuário existente.
- **Body**:

```json
{
  "email": "joana@example.com",
  "senha": "senha-segura"
}
```

- **Resposta (200)**: mesmo formato do register.

### 6.2 Health

| Método | Endpoint  | Descrição                           | Requer token |
| ------ | --------- | ----------------------------------- | ------------ |
| `GET`  | `/health` | Verifica se a API está respondendo. | Não          |

#### `GET /health`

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

### 6.3 Usuários

&ensp;Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                   | Descrição                                                 |
| ------ | ------------------------------------------ | --------------------------------------------------------- |
| `GET`  | `/api/v1/users/me`                         | Retorna o usuário autenticado.                            |
| `GET`  | `/api/v1/users/{user_id}`                  | Busca usuário por ID.                                     |
| `GET`  | `/api/v1/users/by-email/{email}`           | Busca usuário por e-mail.                                 |
| `GET`  | `/api/v1/users/{user_id}/latest-execution` | Busca a última execução concluída do usuário.             |
| `GET`  | `/api/v1/users/{user_id}/latest-results`   | Lista resultados da última execução concluída do usuário. |

#### `GET /api/v1/users/me`

- **Descrição**: retorna os dados do usuário autenticado.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/users/me
```

#### `GET /api/v1/users/{user_id}/latest-results`

- **Descrição**: retorna os resultados da última execução concluída do usuário, usando a view `resultados_ultima_execucao`.
- **Query params**:

| Parâmetro | Tipo    | Obrigatório | Descrição                                 |
| --------- | ------- | ----------- | ----------------------------------------- |
| `limit`   | inteiro | Não         | Limite de resultados. Padrão: `100`.      |
| `offset`  | inteiro | Não         | Deslocamento para paginação. Padrão: `0`. |

### 6.4 Execuções

&ensp;Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método   | Endpoint                                     | Descrição                            |
| -------- | -------------------------------------------- | ------------------------------------ |
| `POST`   | `/api/v1/executions`                         | Enfileira uma otimização assíncrona. |
| `GET`    | `/api/v1/executions`                         | Lista execuções do usuário.          |
| `GET`    | `/api/v1/executions/{execution_id}`          | Busca execução específica.           |
| `GET`    | `/api/v1/executions/{execution_id}/status`   | Consulta status de execução.         |
| `POST`   | `/api/v1/executions/{execution_id}/complete` | Marca execução como concluída (manual). |
| `POST`   | `/api/v1/executions/{execution_id}/fail`     | Marca execução como falha.           |
| `DELETE` | `/api/v1/executions/{execution_id}`          | Remove uma execução.                 |

#### `POST /api/v1/executions`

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

#### `GET /api/v1/executions`

- **Descrição**: lista execuções do usuário autenticado.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" "http://localhost:8000/api/v1/executions?limit=20&offset=0"
```

#### `POST /api/v1/executions/{execution_id}/fail`

- **Descrição**: marca uma execução como falha e registra a mensagem de erro.
- **Body**:

```json
{
  "mensagem_erro": "Erro ao processar a base de entrada."
}
```

### 6.5 Resultados

&ensp;Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                                | Descrição                      |
| ------ | ------------------------------------------------------- | ------------------------------ |
| `GET`  | `/api/v1/executions/{execution_id}/results`             | Lista resultados da execução.  |
| `GET`  | `/api/v1/executions/{execution_id}/results/{client_id}` | Busca resultado de um cliente. |
| `GET`  | `/api/v1/executions/{execution_id}/approved-results`    | Lista resultados aprovados.    |
| `GET`  | `/api/v1/executions/{execution_id}/rejected-results`    | Lista resultados rejeitados.   |

#### `GET /api/v1/executions/{execution_id}/results`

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

### 6.6 Dashboard

&ensp;Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                      | Descrição                                     |
| ------ | --------------------------------------------- | --------------------------------------------- |
| `GET`  | `/api/v1/dashboard`                           | Lista métricas agregadas de execuções.        |
| `GET`  | `/api/v1/dashboard/latest`                    | Retorna o dashboard da execução mais recente. |
| `GET`  | `/api/v1/dashboard/executions/{execution_id}` | Retorna o dashboard de uma execução.          |

&ensp;Execuções que fazem parte de `comparacoes` são excluídas das consultas de dashboard.

#### `GET /api/v1/dashboard/latest`

- **Descrição**: retorna as métricas agregadas mais recentes do usuário autenticado a partir da materialized view `dashboard_execucao`.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/dashboard/latest
```

### 6.7 Exportações

&ensp;Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                                                | Descrição                   |
| ------ | ------------------------------------------------------- | --------------------------- |
| `GET`  | `/api/v1/executions/{execution_id}/export/csv`          | Exporta resultados em CSV.  |
| `GET`  | `/api/v1/executions/{execution_id}/export/xlsx`         | Exporta resultados em XLSX. |
| `GET`  | `/api/v1/executions/{execution_id}/export/approved/csv` | Exporta aprovados em CSV.   |

&ensp;A exportação XLSX é gerada sem formatação adicional de células.

#### `GET /api/v1/executions/{execution_id}/export/csv`

- **Descrição**: gera um arquivo CSV com os resultados da execução.
- **Exemplo**:

```bash
curl -H "Authorization: Bearer <token>" -o resultados.csv "http://localhost:8000/api/v1/executions/10/export/csv"
```

### 6.8 Uploads

&ensp;Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint                  | Descrição                                          |
| ------ | ------------------------- | -------------------------------------------------- |
| `POST` | `/api/v1/uploads/presign` | Gera URL pré-assinada para upload direto ao MinIO. |
| `POST` | `/api/v1/uploads/confirm` | Confirma o upload e valida formato e tamanho.      |

#### `POST /api/v1/uploads/presign`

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

#### `POST /api/v1/uploads/confirm`

- **Descrição**: confirma que o upload foi concluído, valida o formato real do arquivo no storage e atualiza o status para `validated` ou `rejected` na tabela `uploads`.
- **Body**:

```json
{
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1"
}
```

### 6.9 Rota composta (upload + execução)

&ensp;Todos os endpoints abaixo exigem `Authorization: Bearer <token>`.

| Método | Endpoint              | Descrição                                                                        |
| ------ | --------------------- | -------------------------------------------------------------------------------- |
| `POST` | `/api/v1/run`         | Inicia uma execução mock ou gera URL pré-assinada para arquivo.                  |
| `POST` | `/api/v1/run/upload`  | Faz upload direto de arquivo pelo backend e enfileira execução.                  |
| `POST` | `/api/v1/run/confirm` | Confirma upload, valida arquivo e dispara execução (apenas para `dataset=file`). |

#### `POST /api/v1/run` (dataset = "mock")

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

#### `POST /api/v1/run` (dataset = "file") — etapa 1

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

#### Upload do arquivo

&ensp;O cliente deve fazer upload do arquivo diretamente para a `presigned_url` usando o método HTTP `PUT` com o mesmo `Content-Type` informado na etapa anterior. O arquivo nunca trafega pelo back-end.

```bash
curl -X PUT "<presigned_url>" \
  -H "Content-Type: text/csv" \
  --data-binary "@caminho/para/base.csv"
```

#### `POST /api/v1/run/upload`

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

#### `POST /api/v1/run/confirm` — etapa 2 (dataset = "file")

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

&ensp;Após receber o `execucao_id`, o polling é feito pelas rotas existentes:

```bash
curl -H "Authorization: Bearer <token>" "http://localhost:8000/api/v1/executions/1"
```

#### Resumo do fluxo para dataset = "file" (presign)

| Passo | Ação                                                       | Quem executa                      |
| ----- | ---------------------------------------------------------- | --------------------------------- |
| 1     | `POST /api/v1/run` → obtém `presigned_url` + `run_id`      | Integrador                        |
| 2     | `PUT <presigned_url>` → upload do arquivo                  | Integrador (diretamente ao MinIO) |
| 3     | `POST /api/v1/run/confirm` → `execucao_id`                 | Integrador                        |
| 4     | `GET /api/v1/executions/{id}` até `concluida`              | Integrador                        |

### 6.10 Rotas de otimização e controle de fila

&ensp;Essas rotas expõem o pipeline assíncrono via Celery/Redis. O endpoint `POST /api/v1/optimize` cria um registro em `execucoes`, enfileira a otimização e retorna imediatamente um `task_id`. As demais rotas permitem acompanhar e controlar a task.

| Método   | Endpoint                           | Descrição                                                  | Requer token |
| -------- | ---------------------------------- | ---------------------------------------------------------- | ------------ |
| `GET`    | `/api/v1/optimize/defaults`        | Retorna parâmetros padrão do otimizador.                   | Não          |
| `POST`   | `/api/v1/optimize`                 | Cria execução e enfileira a otimização (retorna `task_id`).| Sim          |
| `GET`    | `/api/v1/optimize/tasks/{task_id}` | Consulta status e resultado da task.        | Sim          |
| `DELETE` | `/api/v1/optimize/tasks/{task_id}` | Revoga a task (`terminate=true` opcional).  | Sim          |
| `POST`   | `/api/v1/optimize/queue/pause`     | Pausa o consumo da fila `otimizacao`.       | Não*         |
| `POST`   | `/api/v1/optimize/queue/resume`    | Retoma o consumo da fila `otimizacao`.      | Não*         |

\* No código atual esses endpoints estão públicos. Recomenda-se protegê-los em produção.

#### `POST /api/v1/optimize`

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

#### `GET /api/v1/optimize/tasks/{task_id}`

- **Descrição**: consulta o estado atual da task no backend Celery (Redis).

#### `DELETE /api/v1/optimize/tasks/{task_id}`

- **Descrição**: revoga a task. O parâmetro `terminate=true` força o encerramento imediato do worker que a estiver processando.

```bash
curl -X DELETE -H "Authorization: Bearer <token>" "http://localhost:8000/api/v1/optimize/tasks/a1b2c3d4?terminate=true"
```

### 6.11 Comparação entre solvers

&ensp;Para comparar os resultados entre o Simplex customizado e o OR-Tools GLOP nas mesmas condições, o back-end expõe endpoints dedicados. Uma comparação cria duas execuções (uma para cada solver) e armazena as métricas lado a lado na tabela `comparacoes`.

&ensp;Execuções criadas por comparações são excluídas do dashboard.

| Método | Endpoint                              | Descrição                                                         | Requer token |
| ------ | ------------------------------------- | ----------------------------------------------------------------- | ------------ |
| `POST` | `/api/v1/comparisons`                 | Dispara execução pareada (solver `bounded_simplex` + `or_tools`). | Sim          |
| `GET`  | `/api/v1/comparisons/{id}`            | Retorna métricas consolidadas.                                    | Sim          |
| `GET`  | `/api/v1/comparisons/by-execucao/{id}`| Busca comparação por execução.                                    | Sim          |

#### `POST /api/v1/comparisons`

&ensp;Cria duas execuções simultâneas com o mesmo conjunto de parâmetros, uma para cada solver. O body aceita parâmetros de otimização e um `primary_execucao_id` opcional para idempotência.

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

#### `GET /api/v1/comparisons/{id}`

&ensp;Retorna o estado consolidado de ambos os lados da comparação. Quando ambas as execuções concluem, os campos `delta_objetivo` e `delta_tempo_ms` são calculados.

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

## 7. Diagrama de arquitetura

&ensp;O diagrama abaixo sintetiza como os componentes do PANORAMA se relacionam em tempo de execução: o front-end React consome a API FastAPI via HTTP/REST; o back-end publica tarefas no Redis (broker Celery) e persiste o estado no PostgreSQL; o Worker consome a fila, executa o pipeline Simplex e devolve os resultados ao banco. Todo o ambiente é orquestrado por Docker Compose.

![Diagrama de arquitetura do PANORAMA](../../assets/Diagrama%20de%20arquitetura.png)

&ensp;A separação entre front-end, API, fila de tarefas, worker e banco de dados torna possível escalar cada parte de forma independente. O processamento assíncrono isola a latência das requisições HTTP do tempo de execução do solver, evitando bloqueios durante otimizações longas.

## 8. Procedimento para executar a aplicação

### 8.1 Instalação local

&ensp;A partir da raiz do repositório:

```bash
python -m venv apps/backend/.venv
source apps/backend/.venv/bin/activate
pip install -r apps/backend/requirements.txt
```

&ensp;No Windows:

```bash
apps/backend/.venv/Scripts/activate
```

### 8.2 Subir o ambiente completo com Docker

&ensp;O projeto possui um `docker-compose.yml` em `apps/`, com PostgreSQL, Redis, MinIO, back-end e worker. Para subir todos os serviços:

```bash
cd apps
docker compose up --build
```

&ensp;O schema inicial é carregado automaticamente na primeira inicialização do container de banco a partir de:

```text
apps/db/schema.sql
```

&ensp;Como o schema base não reflete todas as alterações do código atual, é necessário garantir que as migrations em `apps/db/migrations/` também sejam aplicadas. Em ambiente de desenvolvimento, recomenda-se consolidar o schema base com as migrations ou executar as migrations manualmente.

&ensp;A API estará disponível externamente em:

```text
http://localhost:8001
```

&ensp;Internamente no container, a API escuta na porta `8000`.

### 8.3 Subir Redis e worker isoladamente

&ensp;Para testar apenas a fila e o worker, sem subir o back-end completo:

```bash
cd apps
docker compose up -d redis worker
```

&ensp;Verificação de saúde dos serviços:

```bash
docker compose ps
docker compose logs -f redis
docker compose logs -f worker
```

### 8.4 Rodar o back-end localmente

&ensp;A partir da raiz do repositório:

```bash
uvicorn apps.backend.main:app --reload
```

&ensp;A documentação interativa do FastAPI fica disponível em:

```text
http://localhost:8000/docs
```

### 8.5 Executar testes

&ensp;Os testes do back-end podem ser executados com:

```bash
pytest apps/backend/tests -v
```

&ensp;Para os testes de integração que dependem de Redis e worker ativos, é necessária a variável de ambiente `RUN_CELERY_INTEGRATION=1`.

## 9. Testes e validação

&ensp;Estratégia de testes por camada:

- Rotas FastAPI podem ser testadas com `TestClient`.
- Services podem ser testados com mocks dos repositories.
- Repositories podem ser testados contra um banco PostgreSQL de teste.
- O contrato de resposta é validado pelos schemas Pydantic.

### 9.1 Testes unitários — autenticação

&ensp;Cobrem criação/decodificação de tokens JWT, registro, login e proteção de rotas.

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

### 9.2 Testes unitários — rotas de fila

&ensp;Cobrem as rotas de enfileiramento, status, revoke e controle de consumo da fila, sem dependência de Redis ou worker reais.

```bash
pytest apps/backend/tests/test_optimize.py -v
```

### 9.3 Testes de integração — comparação e dashboard

&ensp;Verificam que execuções de comparação são excluídas do dashboard e que a busca por `primary_execucao_id` funciona.

```bash
pytest apps/backend/tests/test_comparisons.py -v
```

### 9.4 Testes de integração — Celery e Redis

&ensp;Dispara tasks mock simultaneamente e valida que concluem com sucesso. Requer Redis e worker ativos via Docker.

```bash
RUN_CELERY_INTEGRATION=1 pytest apps/algoritmo/test_queue_integration.py -v
```

&ensp;A variável `RUN_CELERY_INTEGRATION=1` funciona como chave de segurança: sem ela, o teste é pulado automaticamente para evitar execução acidental. Para rodar todos os testes marcados como `integration`:

```bash
RUN_CELERY_INTEGRATION=1 pytest -m integration -v
```

### 9.5 Teste e2e — upload MinIO + enfileiramento

&ensp;Valida o fluxo completo de upload e otimização: criação de usuário, geração de URL pré-assinada, upload do CSV no MinIO, confirmação e validação do arquivo, enfileiramento da otimização e aguardo de `SUCCESS`. Requer MinIO, back-end e worker ativos.

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

### 9.6 Testes Bruno — suíte completa

&ensp;Testes de contrato HTTP usando o runner Bruno CLI. Cobrem healthcheck, otimização, usuários, execuções, resultados, dashboard e exportações.

```bash
cd apps/backend/bruno
npx @usebruno/cli run --env-file environments/local.bru -r
```

&ensp;Observação: os scripts Bruno relacionados a `executions` foram atualizados para o fluxo assíncrono — `criar-execucao.bru` agora espera `202` e salva `task_id`; `status-execucao.bru` aceita `em_fila` ou `concluida`. Ao executar coleções end-to-end, inclua polling entre as etapas ou execute a verificação de status repetidamente até `concluida`.

### 9.7 Recomendações para próxima etapa

&ensp;Cenários de teste ainda não cobertos:

- Criação de usuário e bloqueio de e-mail duplicado.
- Bloqueio de execução simultânea por usuário (`em_fila` ou `em_execucao`).
- Proteção de rotas sem token.
- Bloqueio de acesso a dados de outros usuários em `/users/{user_id}`.
- Listagem paginada de resultados com proteção entre usuários distintos.
- Exportação CSV e XLSX com verificação de integridade do arquivo gerado.
- Revogação de task com `terminate=true` e atualização de status para `revogada`.
- Autenticação obrigatória em `/optimize/queue/pause` e `/optimize/queue/resume`.

## 10. Otimizador

### 10.1 Visão geral do fluxo assíncrono

&ensp;O solver roda de forma assíncrona via Celery com Redis como broker. As rotas `/api/v1/optimize` e `/api/v1/executions` publicam a task e retornam imediatamente, sem esperar o término da otimização.

&ensp;O fluxo completo é:

1. O back-end publica uma mensagem na fila `otimizacao` do Redis.
2. A rota retorna imediatamente `202 Accepted` com o `task_id` (ou `execucao_id` + `task_id` no fluxo de execuções).
3. O worker Celery consome a mensagem e executa o pipeline.
4. O resultado é persistido no PostgreSQL quando o payload contém `execucao_id`.
5. O front-end consulta `GET /api/v1/executions/{execucao_id}/status` até o status ser `concluida` ou `falhou`.

### 10.2 Componentes e responsabilidades

&ensp;Os módulos do algoritmo envolvidos na execução assíncrona são:

- **`apps/algoritmo/worker.py`**: configura o broker e backend Celery, define a fila padrão `otimizacao` e garante o registro das tasks na inicialização.
- **`apps/algoritmo/tasks.py`**: ponto de entrada da fila. A função `run_optimization_task` recebe o payload, executa o pipeline e — quando o payload contém `execucao_id` — persiste os `resultados` diretamente no PostgreSQL e atualiza a linha correspondente em `execucoes`.
- **`apps/algoritmo/preprocess.py`**: recalibração de PD e filtros de elegibilidade.
- **`apps/algoritmo/lp_builder.py`**: montagem da matriz de restrições e dos bounds por cliente.
- **`apps/algoritmo/algoritmo_simplex.py`**: solver simplex tabular com regra de Bland e suporte a bounds superiores por variável.
- **`apps/algoritmo/postprocess.py`**: piso, arredondamento, corte por PD média e recálculo do lucro final.
- **`apps/algoritmo/storage.py`**: leitura de CSV/Parquet do MinIO/S3.
- **`apps/algoritmo/mock_data.py`**: dataset mock de 20 clientes.
- **`apps/algoritmo/solvers/`**: factory e implementações dos solvers `bounded_simplex` e `or_tools`.

### 10.3 Payload esperado pela fila

&ensp;A task aceita um dicionário com os campos abaixo. Todos são opcionais, com defaults definidos em `_get_params`:

- `dataset`: `"mock"` ou `"file"`. Default: `"mock"`.
- `solver`: `"bounded_simplex"` ou `"or_tools"`. Default: `"bounded_simplex"`.
- `data_path`: caminho local legado quando `dataset == "file"`.
- `file_bucket`, `file_key`, `file_format`: referência ao objeto no MinIO quando `dataset == "file"` (modo recomendado).
- `limit`: inteiro para limitar o número de linhas processadas.
- `params`: dicionário que sobrescreve os parâmetros globais (`r`, `u`, `lgd`, `T`, `l_min`, `l_max`, `pd_fin_ref`, `pd_ref`).
- `execucao_id`: inteiro. Se presente, ativa persistência no PostgreSQL.
- `base_origem`, `base_hash`: metadados de rastreio.

&ensp;Exemplo com arquivo no MinIO:

```json
{
  "execucao_id": 42,
  "dataset": "file",
  "file_bucket": "uploads",
  "file_key": "uploads/1/8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1.parquet",
  "file_format": "parquet",
  "solver": "bounded_simplex",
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

### 10.4 Resultado retornado pela fila

&ensp;Quando **não há** `execucao_id`, a task retorna:

```json
{
  "summary": {
    "status": "APROVADA",
    "total_clientes": 1000,
    "aprovados": 901,
    "recusados": 99,
    "pd_media": 0.03421,
    "valor_objetivo": 1234567.89,
    "solver": "bounded_simplex",
    "tempo_ms": 45,
    "n_iteracoes": 3
  },
  "clients": [
    {
      "token": "abc123",
      "PD": 0.03,
      "p": 0.97,
      "C": 1500.0,
      "pi_unit": 0.0123,
      "L_star": 1200.0,
      "status": "ACEITO",
      "motivo": "Aprovado (L_star >= L_min)"
    }
  ]
}
```

&ensp;Quando há `execucao_id`, o worker persiste os resultados no PostgreSQL (tabela `resultados`) e atualiza a linha correspondente em `execucoes`. Após a persistência, o retorno publicado no Celery result backend é propositalmente enxuto:

```json
{
  "summary": {},
  "clients": []
}
```

&ensp;Esse retorno vazio não significa que a execução não produziu dados: os dados agregados ficam na tabela `execucoes` e os resultados detalhados em `resultados`. A consulta deve ser feita pelos endpoints de execução/resultado, e não pelo result backend do Celery.

### 10.5 Upload e armazenamento externo (MinIO)

&ensp;O fluxo de upload permite aceitar arquivos grandes sem gravar em disco local no back-end. O arquivo trafega diretamente entre o front-end e o MinIO; o back-end valida metadados e emite a URL temporária.

&ensp;O fluxo completo é:

1. Front-end solicita `POST /api/v1/uploads/presign` com nome, tipo e tamanho do arquivo.
2. Back-end valida tamanho máximo (`UPLOAD_MAX_MB`) e extensão permitida (CSV/Parquet).
3. Back-end retorna URL pré-assinada com expiração configurável (`PRESIGN_EXPIRATION_SECONDS`).
4. Front-end faz upload direto para o MinIO usando a URL.
5. Front-end solicita `POST /api/v1/uploads/confirm` com o `file_id`.
6. Back-end valida o formato real do arquivo no storage e atualiza `uploads.status`.
7. Front-end envia `POST /api/v1/executions` ou `POST /api/v1/run` com `dataset="file"` e `file_id`.
8. Worker lê o arquivo diretamente do MinIO via `file_bucket` e `file_key`.

&ensp;Impactos positivos do fluxo sobre a arquitetura:

- Elimina gargalo de memória e disco no back-end para arquivos grandes.
- A URL pré-assinada tem escopo restrito ao arquivo e expiração curta, reduzindo superfície de ataque.
- A fila e o worker recebem apenas metadados do storage, mantendo-se desacoplados do front-end.
- O `file_id` na tabela `execucoes` garante rastreabilidade completa do arquivo processado.

#### Acesso ao console MinIO

&ensp;O MinIO expõe um console web de administração na porta `9001`. Com o ambiente Docker rodando:

```text
http://localhost:9001
```

&ensp;Credenciais padrão de desenvolvimento (definidas em `apps/.env`):

```text
Usuário: minioadmin
Senha:   minioadmin
```

#### Criação do bucket na primeira execução

&ensp;O bucket definido em `STORAGE_BUCKET` (`uploads` por padrão) é criado automaticamente na subida do container pelo serviço `minio-init`, que depende do MinIO e executa o comando `mb -p local/${STORAGE_BUCKET}` usando a imagem `minio/mc`. Após a criação inicial, qualquer restart do container preserva os dados desde que o volume `minio_data` esteja configurado no `docker-compose.yml`.

### 10.6 Variáveis de ambiente

&ensp;As variáveis de ambiente relevantes para o funcionamento do worker e do storage estão em `apps/.env`:

```env
# Redis (broker Celery)
REDIS_URL=redis://redis:6379/0

# MinIO / S3
STORAGE_ENDPOINT_URL=http://minio:9000
STORAGE_PUBLIC_ENDPOINT_URL=http://localhost:9000
STORAGE_ACCESS_KEY=minioadmin
STORAGE_SECRET_KEY=minioadmin
STORAGE_BUCKET=uploads

# Upload
UPLOAD_MAX_MB=200
PRESIGN_EXPIRATION_SECONDS=900

# JWT
JWT_SECRET=super-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440
```

### 10.7 Onde implementar mudanças de negócio

&ensp;A tabela abaixo mapeia cada tipo de mudança ao arquivo correto do pipeline:

| Mudança                                                                     | Arquivo                                                                 |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Regras de elegibilidade, recalibração e cálculo de `alpha`                  | `apps/algoritmo/preprocess.py`                                          |
| Restrições do LP e função objetivo                                          | `apps/algoritmo/lp_builder.py`                                          |
| Regras de pós-processamento (piso, arredondamento, corte por PD)            | `apps/algoritmo/postprocess.py`                                         |
| Parâmetros globais default (r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref) | `apps/algoritmo/tasks.py` — função `_get_params`                        |
| Configuração de fila, broker e rotas Celery                                 | `apps/algoritmo/worker.py`                                              |
| Persistência de resultados no banco ao final da task                        | `apps/algoritmo/tasks.py`                                               |
| Leitura de arquivo do MinIO/S3                                              | `apps/algoritmo/storage.py`                                             |
| Geração de dados mock                                                       | `apps/algoritmo/mock_data.py`                                           |
| Seleção e execução de solver                                                | `apps/algoritmo/solvers/factory.py`                                     |
| Múltiplas filas ou prioridades                                              | `apps/algoritmo/worker.py` — campo `task_default_queue` e `task_routes` |

### 10.8 Configuração do worker

&ensp;Os parâmetros de execução do worker Celery são definidos em `apps/algoritmo/worker.py` (configuração do app Celery) e no comando de inicialização do container em `apps/Dockerfile.algoritmo`.

#### Parâmetros principais

| Parâmetro              | Valor atual     | Descrição                                                                                        |
| ---------------------- | --------------- | ------------------------------------------------------------------------------------------------ |
| `--concurrency`        | 2               | Número de processos paralelos. Limita execuções simultâneas por worker.                          |
| `task_time_limit`      | não configurado | Sem limite de tempo. Tasks que travarem precisam ser revogadas manualmente.                      |
| `task_soft_time_limit` | não configurado | Sem sinal de aviso antes do encerramento.                                                        |
| `acks_late`            | False           | Task confirmada ao Redis no recebimento. Em caso de crash do worker, a task não é reenfileirada. |
| `result_expires`       | 86400s (padrão) | Tempo de retenção do resultado no Redis (24 horas).                                              |

#### Ajustando a concorrência

&ensp;O valor `--concurrency=2` significa que o worker processa no máximo 2 otimizações simultaneamente. Aumentar esse valor exige validar que o servidor tem RAM suficiente para múltiplas execuções em paralelo (cada uma pode usar vários GB dependendo do tamanho da base).

&ensp;Para alterar, editar o `CMD` em `apps/Dockerfile.algoritmo`:

```dockerfile
CMD ["celery", "-A", "apps.algoritmo.worker.celery_app", "worker",
     "--loglevel=info", "--concurrency=2", "-Q", "otimizacao"]
```

### 10.9 Monitoramento do worker

#### Via Flower (interface web)

&ensp;O Flower não está configurado no `docker-compose.yml` atual. Para habilitá-lo, adicionar o serviço:

```yaml
flower:
  image: mher/flower:2.0
  command: celery --broker=redis://redis:6379/0 flower --port=5555
  ports:
    - "5555:5555"
  depends_on:
    - redis
  env_file: .env
```

&ensp;Após subir, acessar em `http://localhost:5555`. O Flower exibe tasks ativas, histórico, workers conectados e estatísticas de throughput.

#### Via CLI

```bash
# Ver workers ativos
docker exec otimizador_worker celery -A algoritmo.worker inspect active

# Ver tasks agendadas (pendentes)
docker exec otimizador_worker celery -A algoritmo.worker inspect scheduled

# Ver workers registrados
docker exec otimizador_worker celery -A algoritmo.worker inspect registered

# Estatísticas gerais
docker exec otimizador_worker celery -A algoritmo.worker inspect stats

# Logs do worker em tempo real
docker compose logs -f worker
```

#### Diagnóstico de tasks travadas

&ensp;Se uma execução ficar indefinidamente em `em_fila` (worker travou ou foi reiniciado):

```bash
# 1. Verificar se o worker está rodando
docker compose ps worker

# 2. Revogar a task pelo task_id registrado no banco
docker exec otimizador_worker celery -A algoritmo.worker control revoke {task_id} --terminate

# 3. Atualizar o status no banco manualmente
docker exec -it otimizador_db psql -U postgres -d otimizador_credito -c \
  "UPDATE execucoes SET status='falhou', mensagem_erro='Revogada manualmente', timestamp_fim=NOW() WHERE task_id='{task_id}';"
```

## 11. Limitações da versão atual

&ensp;Limitações conhecidas da implementação atual:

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

## 12. Conclusão

&ensp;O back-end do PANORAMA implementa autenticação JWT, execução assíncrona via Celery/Redis, upload de arquivos pelo MinIO com URL pré-assinada e comparação entre os solvers `bounded_simplex` e `or_tools`. Os principais pontos de atenção para evolução do sistema são:

- Consolidar o schema base (`apps/db/schema.sql`) com as migrations, eliminando a necessidade de aplicação manual em novos ambientes.
- Proteger endpoints sensíveis, como `GET /api/v1/users/{user_id}` e os controles de fila `pause`/`resume`.
- Remover o fallback mock (`OptimizationService`) do fluxo de produção, mantendo-o apenas para testes.
- Expandir a cobertura de testes de integração, especialmente para concorrência, isolamento entre usuários e revogação de tasks.
