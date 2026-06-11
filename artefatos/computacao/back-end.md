# Back-end e Otimizador da aplicação

## 1. Visão geral

&ensp;O back-end do PANORAMA foi implementado em Python com FastAPI e tem como objetivo fornecer as operações necessárias para que o front-end acompanhe execuções de otimização de limite de cartão de crédito, consulte resultados por cliente, visualize métricas agregadas no dashboard e exporte os resultados processados.

&ensp;A API foi construída para ser compatível com o schema PostgreSQL definido em `apps/db/schema.sql`, sem criar recursos que não existam no banco. Os componentes ativos do sistema são:

- `usuarios`: cadastro de usuários da plataforma.
- `execucoes`: metadados de cada rodada de otimização, incluindo rastreio de fila e storage.
- `resultados`: uma linha por par (execução, cliente).
- `uploads`: metadados de arquivos enviados para o storage externo (MinIO).
- `execucao_mais_recente`: view da última execução concluída por usuário.
- `resultados_ultima_execucao`: view dos resultados da última execução por usuário.
- `dashboard_execucao`: materialized view com métricas agregadas.

&ensp;O back-end opera em duas frentes complementares. A API principal (`/api/v1/executions`) orquestra o ciclo de vida das execuções com persistência no PostgreSQL e retorna resultados para o front-end. A rota de otimização (`/api/v1/optimize`) delega a computação pesada ao worker Celery via fila Redis, permitindo que o solver execute de forma assíncrona sem bloquear a aplicação. O upload de bases de dados é gerenciado via MinIO com URL pré-assinada, evitando tráfego de arquivo pelo back-end.

&ensp;A partir desta entrega o fluxo principal de execução foi migrado para assíncrono: o endpoint `POST /api/v1/executions` cria o registro de execução em `execucoes` com status `em_fila`, enfileira a task no Celery e retorna imediatamente `202 Accepted` com `execucao_id` e `task_id`. O worker é responsável por executar o pipeline (preprocess → LP → simplex → postprocess), persistir os `resultados` na tabela `resultados` e atualizar `execucoes` para `concluida` ou `falhou` ao final do processamento.

&ensp;Mantemos o endpoint `/api/v1/optimize` como rota explícita de enfileiramento que pode ser usada por motores externos; internamente o backend agora usa o mesmo padrão assíncrono para `POST /api/v1/executions` quando aplicável. O `optimization_service.py` continua a disponibilizar uma implementação mock para testes locais, mas o worker já realiza a persistência real dos resultados no banco quando recebe `execucao_id` no payload.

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
      test_health.py
      test_optimize.py
      test_upload_integration.py
    bruno/
      bruno.json
      (testes HTTP via Bruno CLI)
```

&ensp;A separação em camadas foi feita para reduzir acoplamento e facilitar manutenção:

- `routers`: definem os endpoints HTTP e delegam para services.
- `schemas`: validam entradas e saídas com Pydantic.
- `services`: concentram regras de negócio e orquestração.
- `repositories`: concentram consultas SQL e acesso ao PostgreSQL.
- `core`: contém configurações, conexão com banco, logging, autenticação e storage.
- `dependencies`: injeta dependências FastAPI (conexão, autenticação, etc.).
- `tests`: testes unitários e de integração.
- `bruno/`: testes de contrato HTTP com Bruno CLI.

### 2.1 Detalhes dos módulos de configuração e infra

#### `core/config.py`

&ensp;Centraliza todas as variáveis de ambiente e definições de configuração da aplicação (banco de dados, Redis, MinIO, limite de upload, etc.).

#### `core/database.py`

&ensp;Gerencia a conexão assíncrona com PostgreSQL via `asyncpg`, inicializa o pool de conexões e fornece funções de setup e cleanup do ciclo de vida da aplicação.

#### `core/db.py`

&ensp;Utilitários adicionais para manipulação de banco de dados (query builders, helpers de transações, etc.).

#### `core/logging.py`

&ensp;Configura o sistema de logging da aplicação com níveis apropriados para desenvolvimento e produção.

#### `core/auth.py`

&ensp;Funções de autenticação e autorização (validação de tokens, extração de `usuario_id` de headers/query params). Nesta versão, o isolamento é baseado em `usuario_id` fornecido pelo cliente.

#### `core/storage.py`

&ensp;Inicializa e gerencia a conexão com MinIO/S3 (cliente boto3), fornecendo funções para:

- Geração de URLs pré-assinadas
- Upload e download de arquivos
- Validação de existência de objetos
- Deleção de objetos

#### `dependencies/auth.py`

&ensp;Dependências FastAPI reutilizáveis para:

- Extração e validação de `usuario_id` de query params ou headers
- Autenticação em endpoints protegidos

&ensp;Pode ser injetada em routers via:

```python
from fastapi import Depends
from dependencies.auth import get_user_id

@router.get("/api/v1/executions")
async def list_executions(usuario_id: int = Depends(get_user_id)):
    ...
```

#### `tests/conftest.py`

&ensp;Fixtures e configuração comum para testes (client FastAPI, banco de teste, mock de Redis, etc.).

#### `bruno/`

&ensp;Coleção de testes de contrato HTTP usando o runner Bruno CLI. Inclui casos de teste para todos os endpoints agrupados em diretórios por feature (health, usuarios, execuções, resultados, dashboard, exportações, etc.).

#### `README.md` e `fluxo_upload_otimizacao.md`

&ensp;Documentação adicional do módulo backend e fluxos específicos de upload.

### 2.2 Detalhes dos services (camada de negócio)

&ensp;Os services centralizam a lógica de negócio e orquestração, sendo consumidos pelos routers. Cada um é responsável por um domínio específico:

#### `execution_service.py`

&ensp;Orquestra o ciclo de vida das execuções:

- Criação e validação de execuções
- Verificação de concorrência (uma execução ativa por usuário)
- Enfileiramento no Celery
- Atualização de status (em_fila → em_execução → concluída/falhou)
- Persistência de timestamps e métricas

#### `optimization_service.py`

&ensp;Interface para o pipeline de otimização:

- Implementação mock para testes locais (sem worker)
- Chamada ao Celery para execução assíncrona
- Integração com `algoritmo.tasks.run_optimization`

#### `result_service.py`

&ensp;Gerencia os resultados das execuções:

- Recuperação de resultados por execução
- Filtragem de resultados (aprovados, rejeitados)
- Cálculos de estatísticas por cliente

#### `dashboard_service.py`

&ensp;Fornece métricas agregadas para o dashboard:

- Consulta da materialized view `dashboard_execucao`
- Cálculo de KPIs (taxa de aprovação, exposição total, PD média)
- Histórico e tendências de execuções

#### `export_service.py`

&ensp;Gera exportações dos resultados:

- Exportação em CSV (tabular)
- Exportação em XLSX (planilha com formatação)
- Filtros por status de aprovação

#### `uploads_service.py`

&ensp;Gerencia o ciclo de vida de uploads de arquivo:

- Geração de URLs pré-assinadas no MinIO
- Confirmação e validação de formato (CSV/Parquet)
- Atualização de status (pending → uploaded → validated/rejected)
- Integração com `uploads_repository`

#### `optimizer.py`

&ensp;Wrapper/factory para diferentes solvers (Simplex, OR-Tools). Centraliza seleção de algoritmo e execução do pipeline preprocess → solve → postprocess.

### 2.3 Detalhes dos repositories (camada de acesso a dados)

&ensp;Os repositories encapsulam todas as operações SQL, facilitando testes e manutenção. Cada um é responsável por uma entidade ou domínio:

#### `user_repository.py`

&ensp;Operações CRUD para usuários:

- Criação de usuário
- Busca por ID ou email
- Validação de unicidade de email

#### `execution_repository.py`

&ensp;Operações para o ciclo de vida das execuções:

- Criação de execução com `status = em_fila`
- Busca por ID com validação de propriedade (`usuario_id`)
- Listagem paginada de execuções por usuário
- Atualização de status, timestamps e métricas
- Verificação de execução ativa por usuário

#### `result_repository.py`

&ensp;Operações para os resultados:

- Inserção em lote (bulk insert) de resultados processados
- Busca de resultados por execução
- Filtro de aprovados vs. rejeitados
- Consulta da view `resultados_ultima_execucao`

#### `uploads_repository.py`

&ensp;Operações para gerenciamento de uploads:

- Criação de registro de upload (`status = pending`)
- Atualização de status (pending → uploaded → validated/rejected)
- Busca por `file_id` e validação de propriedade (`usuario_id`)
- Gravação de `file_format` e `validation_error`

#### `dashboard_repository.py`

&ensp;Consultas especializadas para o dashboard:

- Busca na materialized view `dashboard_execucao`
- Filtro por usuário e intervalo de datas
- Cálculos agregados de KPIs

#### `comparison_repository.py`

&ensp;Operações para comparações entre solvers:

- Criação de par de execuções (uma por solver)
- Busca de comparação por ID
- Atualização com resultados de ambos os lados
- Cálculo de deltas (objetivo, tempo)

### 2.4 Detalhes dos routers (camada HTTP)

&ensp;Os routers definem os endpoints HTTP e delegam a lógica para services. Cada um agrupa endpoints relacionados a um domínio:

#### `health.py`

&ensp;Healthcheck simples:

- `GET /health` — verifica se a API responde

#### `users.py`

&ensp;Gerenciamento de usuários:

- `POST /api/v1/users` — cria novo usuário
- `GET /api/v1/users/{user_id}` — busca por ID
- `GET /api/v1/users/by-email/{email}` — busca por email
- `GET /api/v1/users/{user_id}/latest-execution` — última execução concluída
- `GET /api/v1/users/{user_id}/latest-results` — resultados da última execução

#### `executions.py`

&ensp;Ciclo de vida das execuções:

- `POST /api/v1/executions` — cria e enfileira execução
- `GET /api/v1/executions` — lista execuções do usuário
- `GET /api/v1/executions/{execution_id}` — detalhe de uma execução
- `GET /api/v1/executions/{execution_id}/status` — consulta status
- `POST /api/v1/executions/{execution_id}/complete` — marca como concluída
- `POST /api/v1/executions/{execution_id}/fail` — marca como falha
- `DELETE /api/v1/executions/{execution_id}` — remove execução

#### `results.py`

&ensp;Consulta de resultados:

- `GET /api/v1/executions/{execution_id}/results` — lista resultados (paginado)
- `GET /api/v1/executions/{execution_id}/results/{client_id}` — resultado de um cliente
- `GET /api/v1/executions/{execution_id}/approved-results` — apenas aprovados
- `GET /api/v1/executions/{execution_id}/rejected-results` — apenas rejeitados

#### `dashboard.py`

&ensp;Métricas agregadas:

- `GET /api/v1/dashboard` — dashboard paginado
- `GET /api/v1/dashboard/latest` — última execução do usuário
- `GET /api/v1/dashboard/executions/{execution_id}` — dashboard de uma execução

#### `exports.py`

&ensp;Exportação de resultados:

- `GET /api/v1/executions/{execution_id}/export/csv` — exporta em CSV
- `GET /api/v1/executions/{execution_id}/export/xlsx` — exporta em XLSX
- `GET /api/v1/executions/{execution_id}/export/approved/csv` — exporta aprovados em CSV

#### `uploads.py`

&ensp;Gerenciamento de uploads:

- `POST /api/v1/uploads/presign` — gera URL pré-assinada
- `POST /api/v1/uploads/confirm` — confirma upload e valida formato

#### `optimize.py`

&ensp;Interface direta da fila de otimização:

- `GET /api/v1/optimize/defaults` — parâmetros padrão
- `POST /api/v1/optimize` — enfileira otimização
- `GET /api/v1/optimize/tasks/{task_id}` — consulta status/resultado de task
- `DELETE /api/v1/optimize/tasks/{task_id}` — revoga task
- `POST /api/v1/optimize/queue/pause` — pausa fila
- `POST /api/v1/optimize/queue/resume` — retoma fila

#### `run.py`

&ensp;Rota composta que unifica upload + execução:

- `POST /api/v1/run` — inicia execução (mock em 1 chamada; file em 2 + upload)
- `POST /api/v1/run/confirm` — confirma upload e dispara execução

#### `comparisons.py`

&ensp;Comparação entre solvers:

- `POST /api/v1/comparisons` — cria par de execuções (uma por solver)
- `GET /api/v1/comparisons/{id}` — retorna métricas consolidadas

## 3. Banco de dados e persistência

### 3.1 Conexão e configuração

&ensp;A API utiliza PostgreSQL/Supabase por meio de `asyncpg`. A conexão é inicializada no ciclo de vida da aplicação em `apps/backend/main.py`, e as rotas que dependem de banco recebem uma conexão via dependência `get_connection`.

&ensp;As variáveis de ambiente aceitas para configurar o banco são:

```env
DATABASE_URL=postgresql://usuario:senha@host:5432/postgres
POSTGRES_DSN=postgresql://usuario:senha@host:5432/postgres
SUPABASE_DB_URL=postgresql://usuario:senha@host:5432/postgres
```

&ensp;Basta definir uma delas. Caso nenhuma esteja configurada, o endpoint `/health` continua disponível, mas as rotas que dependem do banco retornam erro `503 Service Unavailable`.

&ensp;Scripts de migração auxiliares estão em `apps/db/migrations/`. A migration `0001_add_execucao_taskid_timestamp.sql` adiciona as colunas `task_id` e `timestamp_enfileirado` à tabela `execucoes` e cria um índice em `task_id` para busca eficiente por task. O conteúdo real da migration é:

```sql
-- Migration: add task_id and timestamp_enfileirado to execucoes if missing
BEGIN;

ALTER TABLE execucoes
  ADD COLUMN IF NOT EXISTS task_id VARCHAR(64) UNIQUE;

ALTER TABLE execucoes
  ADD COLUMN IF NOT EXISTS timestamp_enfileirado TIMESTAMPTZ DEFAULT NOW();

-- Create index for task_id for efficient lookup by worker/backend
CREATE INDEX IF NOT EXISTS idx_execucoes_task_id
  ON execucoes (task_id);

COMMIT;
```

&ensp;Em ambientes novos o schema completo em `apps/db/schema.sql` já inclui essas colunas — a migration só é necessária para bancos criados antes da implementação do fluxo assíncrono.

### 3.2 Modelo de dados

&ensp;O schema completo está em `apps/db/schema.sql`. As seções abaixo descrevem cada entidade, suas responsabilidades e as decisões de design relevantes para o back-end.

#### Tabela `usuarios`

&ensp;Registra os usuários da plataforma. Cada usuário possui seu próprio histórico de execuções e pode rodar otimizações simultaneamente a outros usuários.

Campos principais:

- `usuario_id`: chave primária (`BIGSERIAL`).
- `nome`, `email`: identificação do usuário. O campo `email` possui restrição `UNIQUE`.
- `criado_em`: timestamp de criação com fuso horário (`TIMESTAMPTZ`).

#### Tabela `execucoes`

&ensp;Registra cada rodada de otimização disparada por um usuário. É a entidade central do sistema: vincula usuário, arquivo de entrada, task Celery, parâmetros, status e resultados agregados em uma única linha imutável após conclusão.

Campos principais:

- `execucao_id`: chave primária.
- `usuario_id`: dono da execução (FK para `usuarios`).
- `file_id`: referência opcional ao upload utilizado quando `dataset="file"` (FK para `uploads`). Evita dependência de path local e garante rastreabilidade do arquivo processado.
- `task_id`: ID da task no Celery, gravado no enfileiramento. Permite consulta e revogação via `/api/v1/optimize/tasks/{task_id}`.
- `queue`: fila Celery utilizada (padrão `otimizacao`).
- `parametros`: JSON com os parâmetros globais da execução (r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref).
- `base_origem`, `base_hash`: rastreio da base de entrada para reprodutibilidade.
- `status`: estado atual da execução.
- Timeline: `timestamp_enfileirado`, `timestamp_inicio`, `timestamp_fim`.

&ensp;Os status suportados e suas transições são:

| Status        | Significado                                                   |
| ------------- | ------------------------------------------------------------- |
| `em_fila`     | Task publicada no Redis, aguardando worker.                   |
| `em_execucao` | Worker iniciou o pipeline do solver.                          |
| `concluida`   | Solver concluiu com sucesso; `resultados` populados.          |
| `falhou`      | Erro no pipeline; `mensagem_erro` preenchida.                 |
| `revogada`    | Task cancelada via `DELETE /api/v1/optimize/tasks/{task_id}`. |

&ensp;Regras de integridade aplicadas pelo schema:

- Apenas uma execução ativa por usuário: status `em_fila` ou `em_execucao` são mutuamente exclusivos por `usuario_id` (índice único parcial).
- `timestamp_inicio >= timestamp_enfileirado` e `timestamp_fim >= timestamp_inicio`.
- Ao concluir, `valor_objetivo_lp` e `lucro_total_realizado` devem existir (restrição `CHECK`).

#### Tabela `resultados`

&ensp;Armazena uma linha por par (execução, cliente), com snapshot completo dos atributos usados no LP e da decisão final. A imutabilidade após o commit da execução é uma convenção de uso — o schema não bloqueia `UPDATE`, mas o back-end nunca os realiza em execuções concluídas.

Campos principais:

- `execucao_id`, `cliente_id`: chave primária composta.
- Snapshot dos atributos do LP: `pd_original`, `pd_recalibrada`, `faixa_pd`, `alpha`, `lgd`, `retorno_esperado`, `pi_unit`, `p`.
- Variáveis de decisão: `l_otimo_lp` (solução contínua do simplex), `l_final` (após piso e arredondamento).
- Contribuição para o lucro: `lucro_lp`, `lucro_realizado`.
- Fluxo de aprovação: `elegivel`, `aprovado`, `motivo_rejeicao`.

#### Tabela `uploads`

&ensp;Registra os metadados de arquivos enviados para o storage externo (MinIO) antes de serem usados em uma execução. Centraliza validação e rastreabilidade, evitando inconsistências entre metadados de execução e arquivo real.

Campos principais:

- `file_id`: UUID do arquivo (chave primária).
- `usuario_id`: dono do upload (FK para `usuarios`).
- `status`: ciclo de vida do arquivo — `pending`, `uploaded`, `validated`, `rejected`.
- `original_filename`: nome original informado no upload.
- `content_type`, `size_bytes`: metadados do arquivo.
- `storage_bucket`, `storage_key`: caminho do objeto no MinIO/S3.
- `file_format`: formato detectado (`csv` ou `parquet`), preenchido na confirmação.
- `validation_error`: motivo de rejeição quando `status = rejected`.

&ensp;A relação com execuções é feita por `execucoes.file_id → uploads.file_id`. Apenas uploads com `status = validated` podem ser referenciados em novas execuções.

#### Views auxiliares

&ensp;Duas views simplificam as consultas mais frequentes do back-end:

- `execucao_mais_recente`: retorna a última execução `concluida` de cada usuário, usando `DISTINCT ON (usuario_id)` ordenado por `timestamp_inicio DESC`. O back-end sempre filtra por `usuario_id` ao consultar esta view.
- `resultados_ultima_execucao`: join entre `resultados` e `execucao_mais_recente`. Retorna os resultados da última execução concluída de cada usuário sem exigir que o back-end conheça o `execucao_id` previamente.

#### Materialized view `dashboard_execucao`

&ensp;Pré-computa métricas agregadas por execução para reduzir o custo das consultas de dashboard. Os campos calculados incluem volumes (total, aprovados, rejeitados), taxa de aprovação, exposição total, limite médio e PD média da carteira aprovada.

&ensp;A view deve ser atualizada após cada execução concluída:

```sql
REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao;
```

&ensp;O `CONCURRENTLY` exige o índice único em `(execucao_id)` e permite leituras durante o refresh. O back-end executa esse comando ao final do fluxo de conclusão de uma execução, fora do bloco transacional principal.

#### Relação com Celery e Redis

&ensp;O Redis armazena o estado temporário das tasks (resultado intermediário e metadados Celery). O PostgreSQL mantém o histórico permanente e auditável. O fluxo de estado é:

1. Back-end publica task no Redis e grava `task_id` + `status = em_fila` em `execucoes`.
2. Worker consome a task, atualiza `status = em_execucao` e `timestamp_inicio`.
3. Ao concluir, o worker grava os `resultados`, atualiza `execucoes` para `concluida` e dispara o refresh da materialized view.
4. Em caso de falha, o worker grava `status = falhou` e `mensagem_erro`.

&ensp;O Redis não é fonte de verdade de resultados — apenas canal de mensagens e estado efêmero de tasks. Toda consulta de histórico e resultado é feita exclusivamente no PostgreSQL.

### 3.3 Redis — configuração e operação

&ensp;O Redis atua exclusivamente como broker de mensagens e backend de resultados do Celery. Não armazena dados de negócio — toda informação permanente fica no PostgreSQL.

#### TTL do result backend

&ensp;O Celery mantém o resultado de cada task no Redis por 24 horas (`result_expires=86400` — valor padrão, não sobrescrito na configuração atual). Após esse período o resultado é removido automaticamente. Isso significa que o polling via `GET /api/v1/optimize/tasks/{task_id}` só funciona dentro desse intervalo. Para execuções que precisam de histórico além de 24 horas, o `execucao_id` no PostgreSQL é a referência permanente.

&ensp;Para alterar o TTL, configurar `result_expires` em `apps/algoritmo/worker.py`:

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
WHERE  status IN ('em_fila', 'em_execucao')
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

## 4. Segurança e isolamento entre usuários

&ensp;Nesta versão, ainda não há autenticação por token ou sessão. O isolamento de dados é feito exigindo `usuario_id` nas operações em que existe risco de vazamento entre usuários.

&ensp;As principais regras implementadas são:

- Consultas por execução sempre validam `execucao_id` junto com `usuario_id`.
- Resultados de uma execução só são retornados se a execução pertencer ao usuário informado.
- A view `execucao_mais_recente` é sempre filtrada por `usuario_id`.
- A view `resultados_ultima_execucao` é filtrada indiretamente pela execução associada ao `usuario_id`.
- Antes de criar uma nova execução, o back-end verifica se o usuário já possui execução com status `em_fila` ou `em_execucao`.
- Caso exista execução ativa para o mesmo usuário, a API retorna `409 Conflict`.

## 5. Fluxo de execução da otimização

&ensp;A partir da migração assíncrona implementada nesta versão, o fluxo principal passou a seguir o padrão "enfileira e retorna". O backend cria o registro de execução e devolve `202 Accepted` com `execucao_id` e `task_id`; o worker é responsável por executar o pipeline e persistir resultados.

Fluxo (resumido):

1. O cliente `POST /api/v1/executions` envia `usuario_id`, `parametros` e metadados da base.
2. O backend valida usuário e concorrência (não permite duas execuções ativas por usuário).
3. Cria uma linha em `execucoes` com `status = 'em_fila'` e `timestamp_enfileirado`, enfileira a task Celery (`algoritmo.run_optimization`) e persiste o `task_id`.
4. O endpoint retorna `202 Accepted` com `execucao_id`, `task_id` e `status = em_fila`.
5. O worker consome a task, atualiza `status = 'em_execucao'` e `timestamp_inicio` (se aplicável), executa o pipeline (preprocess → LP → simplex → postprocess) e gera o payload de resultado.
6. O worker persiste os `resultados` em lote na tabela `resultados` e calcula as métricas agregadas necessárias (`valor_objetivo_lp`, `lucro_total_realizado`, contagens).
7. Em uma transação atômica (ou em etapas controladas para evitar duplicidade), o worker atualiza a linha em `execucoes` para `concluida`, define `timestamp_fim` e grava as métricas; em caso de erro registra `status = 'falhou'` com `mensagem_erro`.
8. Opcionalmente, o worker (ou um processo de pós-processamento) dispara `REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao` para refletir métricas no dashboard.

Observações operacionais:

- A persistência do worker foi implementada usando `psycopg2` para manter a task síncrona e simples no ambiente Celery; o código faz `ON CONFLICT DO NOTHING` para evitar duplicidade em retries e atualiza `execucoes` ao final.
- Há uma migration SQL adicionada em `apps/db/migrations/0001_add_execucao_taskid_timestamp.sql` para garantir que as colunas `task_id` e `timestamp_enfileirado` existam e que exista índice em `task_id`.
- O backend mantém `POST /api/v1/optimize` como rota explícita para produtores diretos; ambos os caminhos (optimize e executions) adotam o mesmo padrão assíncrono para garantir previsibilidade.

## 6. WebAPI e endpoints

&ensp;A WebAPI do PANORAMA expõe os endpoints necessários para cadastro de usuários, criação e acompanhamento de execuções, consulta de resultados, dashboard, exportação e controle da fila de otimização. O prefixo padrão das rotas de negócio é:

```text
http://localhost:8000/api/v1
```

&ensp;A rota de healthcheck fica fora desse prefixo:

```text
http://localhost:8000/health
```

### 6.1 Health

| Método | Endpoint  | Descrição                           | Requer `usuario_id` |
| ------ | --------- | ----------------------------------- | ------------------- |
| `GET`  | `/health` | Verifica se a API está respondendo. | Não                 |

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

### 6.2 Usuários

| Método | Endpoint                                   | Descrição                                                 | Requer `usuario_id` |
| ------ | ------------------------------------------ | --------------------------------------------------------- | ------------------- |
| `POST` | `/api/v1/users`                            | Cria um usuário.                                          | Não                 |
| `GET`  | `/api/v1/users/{user_id}`                  | Busca usuário por ID.                                     | Não                 |
| `GET`  | `/api/v1/users/by-email/{email}`           | Busca usuário por e-mail.                                 | Não                 |
| `GET`  | `/api/v1/users/{user_id}/latest-execution` | Busca a última execução concluída do usuário.             | Pela URL            |
| `GET`  | `/api/v1/users/{user_id}/latest-results`   | Lista resultados da última execução concluída do usuário. | Pela URL            |

#### `POST /api/v1/users`

- **Descrição**: cria um novo usuário na tabela `usuarios`.
- **Body**:

```json
{
  "nome": "Joana Silva",
  "email": "joana@example.com"
}
```

- **Resposta (201)**:

```json
{
  "usuario_id": 1,
  "nome": "Joana Silva",
  "email": "joana@example.com",
  "criado_em": "2026-05-25T15:30:00Z"
}
```

#### `GET /api/v1/users/{user_id}/latest-results`

- **Descrição**: retorna os resultados da última execução concluída do usuário, usando a view `resultados_ultima_execucao` filtrada pela execução pertencente ao usuário.
- **Query params**:

| Parâmetro | Tipo    | Obrigatório | Descrição                                 |
| --------- | ------- | ----------- | ----------------------------------------- |
| `limit`   | inteiro | Não         | Limite de resultados. Padrão: `100`.      |
| `offset`  | inteiro | Não         | Deslocamento para paginação. Padrão: `0`. |

### 6.3 Execuções

| Método   | Endpoint                                     | Descrição                            | Requer `usuario_id` |
| -------- | -------------------------------------------- | ------------------------------------ | ------------------- |
| `POST`   | `/api/v1/executions`                         | Enfileira uma otimização assíncrona. | No body             |
| `GET`    | `/api/v1/executions`                         | Lista execuções de um usuário.       | Query param         |
| `GET`    | `/api/v1/executions/{execution_id}`          | Busca execução específica.           | Query param         |
| `GET`    | `/api/v1/executions/{execution_id}/status`   | Consulta status de execução.         | Query param         |
| `POST`   | `/api/v1/executions/{execution_id}/complete` | Marca execução como concluída.       | No body             |
| `POST`   | `/api/v1/executions/{execution_id}/fail`     | Marca execução como falha.           | No body             |
| `DELETE` | `/api/v1/executions/{execution_id}`          | Remove uma execução.                 | Query param         |

#### `POST /api/v1/executions`

- **Descrição**: enfileira a task no Celery e retorna imediatamente `202 Accepted` com `execucao_id` e `task_id`. O worker executa o pipeline em background e persiste os resultados.
- **Body**:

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
  "detail": "Usuário já possui execução ativa."
}
```

#### `GET /api/v1/executions`

- **Descrição**: lista execuções de um usuário.
- **Exemplo**:

```bash
curl "http://localhost:8000/api/v1/executions?usuario_id=1&limit=20&offset=0"
```

#### `POST /api/v1/executions/{execution_id}/fail`

- **Descrição**: marca uma execução como falha e registra a mensagem de erro.
- **Body**:

```json
{
  "usuario_id": 1,
  "mensagem_erro": "Erro ao processar a base de entrada."
}
```

### 6.4 Resultados

| Método | Endpoint                                                | Descrição                      | Requer `usuario_id` |
| ------ | ------------------------------------------------------- | ------------------------------ | ------------------- |
| `GET`  | `/api/v1/executions/{execution_id}/results`             | Lista resultados da execução.  | Query param         |
| `GET`  | `/api/v1/executions/{execution_id}/results/{client_id}` | Busca resultado de um cliente. | Query param         |
| `GET`  | `/api/v1/executions/{execution_id}/approved-results`    | Lista resultados aprovados.    | Query param         |
| `GET`  | `/api/v1/executions/{execution_id}/rejected-results`    | Lista resultados rejeitados.   | Query param         |

#### `GET /api/v1/executions/{execution_id}/results`

- **Descrição**: retorna os resultados de uma execução, com paginação.
- **Query params**:

| Parâmetro    | Tipo    | Obrigatório | Descrição                                 |
| ------------ | ------- | ----------- | ----------------------------------------- |
| `usuario_id` | inteiro | Sim         | Usuário dono da execução.                 |
| `limit`      | inteiro | Não         | Limite de resultados. Padrão: `100`.      |
| `offset`     | inteiro | Não         | Deslocamento para paginação. Padrão: `0`. |

- **Exemplo**:

```bash
curl "http://localhost:8000/api/v1/executions/10/results?usuario_id=1&limit=100&offset=0"
```

### 6.5 Dashboard

| Método | Endpoint                                      | Descrição                                     | Requer `usuario_id` |
| ------ | --------------------------------------------- | --------------------------------------------- | ------------------- |
| `GET`  | `/api/v1/dashboard`                           | Lista métricas agregadas de execuções.        | Query param         |
| `GET`  | `/api/v1/dashboard/latest`                    | Retorna o dashboard da execução mais recente. | Query param         |
| `GET`  | `/api/v1/dashboard/executions/{execution_id}` | Retorna o dashboard de uma execução.          | Query param         |

#### `GET /api/v1/dashboard/latest`

- **Descrição**: retorna as métricas agregadas mais recentes de um usuário a partir da materialized view `dashboard_execucao`.
- **Exemplo**:

```bash
curl "http://localhost:8000/api/v1/dashboard/latest?usuario_id=1"
```

### 6.6 Exportações

| Método | Endpoint                                                | Descrição                   | Requer `usuario_id` |
| ------ | ------------------------------------------------------- | --------------------------- | ------------------- |
| `GET`  | `/api/v1/executions/{execution_id}/export/csv`          | Exporta resultados em CSV.  | Query param         |
| `GET`  | `/api/v1/executions/{execution_id}/export/xlsx`         | Exporta resultados em XLSX. | Query param         |
| `GET`  | `/api/v1/executions/{execution_id}/export/approved/csv` | Exporta aprovados em CSV.   | Query param         |

#### `GET /api/v1/executions/{execution_id}/export/csv`

- **Descrição**: gera um arquivo CSV com os resultados da execução.
- **Exemplo**:

```bash
curl -o resultados.csv "http://localhost:8000/api/v1/executions/10/export/csv?usuario_id=1"
```

#### `GET /api/v1/executions/{execution_id}/export/xlsx`

- **Descrição**: gera uma planilha XLSX com os resultados da execução.
- **Exemplo**:

```bash
curl -o resultados.xlsx "http://localhost:8000/api/v1/executions/10/export/xlsx?usuario_id=1"
```

### 6.7 Uploads

| Método | Endpoint                  | Descrição                                          |
| ------ | ------------------------- | -------------------------------------------------- |
| `POST` | `/api/v1/uploads/presign` | Gera URL pré-assinada para upload direto ao MinIO. |
| `POST` | `/api/v1/uploads/confirm` | Confirma o upload e valida formato e tamanho.      |

#### `POST /api/v1/uploads/presign`

- **Descrição**: valida tamanho máximo e tipo permitido (CSV/Parquet) e retorna uma URL temporária para que o front-end envie o arquivo diretamente ao MinIO, sem passar pelo back-end.
- **Body**:

```json
{
  "usuario_id": 1,
  "filename": "base_ref_M2_v2.parquet",
  "content_type": "application/octet-stream",
  "size_bytes": 52428800
}
```

- **Resposta (200)**:

```json
{
  "file_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "upload_url": "http://minio:9000/uploads/...",
  "expires_in": 300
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

### 6.8 Comparação entre solvers

&ensp;Para comparar os resultados entre o Simplex customizado e o OR-Tools GLOP nas mesmas condições, o back-end expõe dois endpoints dedicados. Uma execução cria duas tasks (uma para cada solver) e armazena as métricas lado a lado na tabela `comparacoes`.

| Método | Endpoint                   | Descrição                                                         |
| ------ | -------------------------- | ----------------------------------------------------------------- |
| `POST` | `/api/v1/comparisons`      | Dispara execução pareada (solver `bounded_simplex` + `or_tools`). |
| `GET`  | `/api/v1/comparisons/{id}` | Retorna métricas de ambos solvers para uma comparação.            |

#### `POST /api/v1/comparisons`

&ensp;Cria duas execuções simultâneas com o mesmo conjunto de parâmetros, uma para cada solver. O body aceita os mesmos campos de `POST /api/v1/executions` mais os parâmetros de otimização.

- **Body**:

```json
{
  "usuario_id": 1,
  "dataset": "mock",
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

- **Resposta (201)**:

```json
{
  "comparacao_id": 1,
  "execucao_simplex_id": 10,
  "execucao_or_tools_id": 11,
  "task_simplex_id": "...",
  "task_or_tools_id": "...",
  "status": "pendente",
  "criado_em": "2026-06-03T10:00:00"
}
```

#### `GET /api/v1/comparisons/{id}`

&ensp;Retorna o estado consolidado de ambos os lados da comparação. Quando ambas as tasks concluem, os campos `delta_objetivo` e `delta_tempo_ms` são calculados.

- **Resposta (200)**:

```json
{
  "comparacao_id": 1,
  "status": "concluida",
  "solvers": [
    {
      "solver": "bounded_simplex",
      "status": "concluida",
      "z": 2366.74,
      "num_iteracoes": 3,
      "tempo_execucao_ms": 45.2
    },
    {
      "solver": "or_tools",
      "status": "concluida",
      "z": 2366.74,
      "num_iteracoes": 0,
      "tempo_execucao_ms": 12.1
    }
  ],
  "delta_objetivo": 0.0,
  "delta_tempo_ms": 33.1,
  "criado_em": "2026-06-03T10:00:00"
}
```

#### Validação de identidade entre solvers

&ensp;Para o dataset mock padrão, ambos os solvers produzem `postprocess z = 2366.7368` (R$ 2.366,74) e as mesmas 7 aprovações entre 36 clientes. O `delta_objetivo = 0.0` é legítimo — a diferença entre solvers ocorre apenas no tempo de execução e no número de iterações.

### 6.9 Rota composta (upload + execução)

&ensp;O endpoint `POST /api/v1/run` unifica o fluxo de upload e execução em um número reduzido de chamadas. Internamente ele orquestra a criação de URL pré-assinada no MinIO, o enfileiramento da task no Celery e a persistência dos registros no PostgreSQL.

&ensp;Para execuções com `dataset = "mock"`, uma única chamada é suficiente: o endpoint cria a execução, enfileira no Celery e retorna `execucao_id`. Para `dataset = "file"`, são necessárias duas chamadas mais o upload direto ao MinIO.

| Método | Endpoint              | Descrição                                                                        |
| ------ | --------------------- | -------------------------------------------------------------------------------- |
| `POST` | `/api/v1/run`         | Inicia uma execução (mock em 1 chamada; file em 2 chamadas + upload).            |
| `POST` | `/api/v1/run/confirm` | Confirma upload, valida arquivo e dispara execução (apenas para `dataset=file`). |

#### `POST /api/v1/run` (dataset = "mock")

- **Descrição**: cria a execução, enfileira no Celery e retorna `execucao_id`. Equivalente a chamar `POST /api/v1/executions`, mas exposto no mesmo endpoint composto para uniformidade de integração.
- **Body**:

```json
{
  "usuario_id": 1,
  "dataset": "mock",
  "parametros": {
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
  },
  "base_origem": "minha-base",
  "base_hash": "sha256-exemplo"
}
```

- **Resposta (201)**:

```json
{
  "run_id": null,
  "execucao_id": 1,
  "status": "em_fila",
  "presigned_url": null,
  "storage_bucket": null,
  "storage_key": null,
  "expires_in": null
}
```

#### `POST /api/v1/run` (dataset = "file") — etapa 1

- **Descrição**: valida o usuário, gera uma URL pré-assinada no MinIO e retorna o `run_id` (que é o `file_id` do upload). O cliente deve fazer upload do arquivo diretamente para a `presigned_url` usando `PUT` com o `Content-Type` informado.
- **Body**:

```json
{
  "usuario_id": 1,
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

#### `POST /api/v1/run/confirm` — etapa 2 (dataset = "file")

- **Descrição**: confirma que o upload foi concluído, valida o formato real do arquivo no storage (CSV/Parquet), cria o registro de execução em `execucoes`, enfileira a task no Celery e retorna `execucao_id` para polling.
- **Body**:

```json
{
  "usuario_id": 1,
  "run_id": "8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1",
  "parametros": {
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
curl "http://localhost:8000/api/v1/executions/1?usuario_id=1"
```

#### Resumo do fluxo para dataset = "file"

| Passo | Ação                                                       | Quem executa                      |
| ----- | ---------------------------------------------------------- | --------------------------------- |
| 1     | `POST /api/v1/run` → obtém `presigned_url` + `run_id`      | Integrador                        |
| 2     | `PUT <presigned_url>` → upload do arquivo                  | Integrador (diretamente ao MinIO) |
| 3     | `POST /api/v1/run/confirm` → `execucao_id`                 | Integrador                        |
| 4     | `GET /api/v1/executions/{id}?usuario_id=X` até `concluida` | Integrador                        |

### 6.10 Rotas de otimização e controle de fila

&ensp;Essas rotas expõem o pipeline assíncrono via Celery/Redis. O endpoint `POST /api/v1/optimize` enfileira a otimização e retorna imediatamente um `task_id`. As demais rotas permitem acompanhar e controlar a task sem bloquear o back-end.

| Método   | Endpoint                           | Descrição                                   |
| -------- | ---------------------------------- | ------------------------------------------- |
| `GET`    | `/api/v1/optimize/defaults`        | Retorna parâmetros padrão do otimizador.    |
| `POST`   | `/api/v1/optimize`                 | Enfileira a otimização (retorna `task_id`). |
| `GET`    | `/api/v1/optimize/tasks/{task_id}` | Consulta status e resultado da task.        |
| `DELETE` | `/api/v1/optimize/tasks/{task_id}` | Revoga a task (`terminate=true` opcional).  |
| `POST`   | `/api/v1/optimize/queue/pause`     | Pausa o consumo da fila `otimizacao`.       |
| `POST`   | `/api/v1/optimize/queue/resume`    | Retoma o consumo da fila `otimizacao`.      |

#### `POST /api/v1/optimize`

- **Descrição**: publica a task `algoritmo.run_optimization` na fila `otimizacao` do Redis e retorna o `task_id` para polling. Aceita `dataset=mock` (sem arquivo) ou `dataset=file` (com `file_id` de um upload validado).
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
  "task_id": "a1b2c3d4-...",
  "status": "PENDING"
}
```

#### `GET /api/v1/optimize/tasks/{task_id}`

- **Descrição**: consulta o estado atual da task no backend Celery (Redis). Quando a task conclui com sucesso, o campo `result` traz o payload completo do solver (ver seção 11.4).

#### `DELETE /api/v1/optimize/tasks/{task_id}`

- **Descrição**: revoga a task. O parâmetro `terminate=true` força o encerramento imediato do worker que a estiver processando.

```bash
curl -X DELETE "http://localhost:8000/api/v1/optimize/tasks/a1b2c3d4?terminate=true"
```

## 7. Diagrama de arquitetura

&ensp;O diagrama abaixo sintetiza como os componentes do PANORAMA se relacionam em tempo de execução: o front-end React consome a API FastAPI via HTTP/REST; o back-end publica tarefas no Redis (broker Celery) e persiste o estado no PostgreSQL; o Worker consome a fila, executa o pipeline Simplex e devolve os resultados ao banco. Todo o ambiente é orquestrado por Docker Compose.

![Diagrama de arquitetura do PANORAMA](../../assets/Diagrama%20de%20arquitetura.png)

&ensp;A divisão entre Frontend, Backend, fila de tarefas, Worker computacional e banco de dados permite que o sistema mantenha alta organização estrutural, facilidade de manutenção e capacidade de evolução futura. O uso de processamento assíncrono com Celery e Redis reduz o acoplamento entre as requisições do usuário e a execução do algoritmo, tornando a aplicação mais resiliente para operações de longa duração.

## 8. Procedimento para executar a aplicação

### 8.1 Instalação local

&ensp;A partir da raiz do repositório:

```bash
python -m venv apps/backend/.venv
apps/backend/.venv/Scripts/activate
pip install -r apps/backend/requirements.txt
```

&ensp;No Linux/macOS:

```bash
source apps/backend/.venv/bin/activate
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

&ensp;Para os testes de integração que dependem de Redis e worker ativos, é necessária a variável de ambiente `RUN_CELERY_INTEGRATION=1` (ver seção 9).

## 9. Testes e validação

&ensp;A API foi organizada para facilitar testes por camada:

- Rotas FastAPI podem ser testadas com `TestClient`.
- Services podem ser testados com mocks dos repositories.
- Repositories podem ser testados contra um banco PostgreSQL de teste.
- O contrato de resposta é validado pelos schemas Pydantic.

### 9.1 Testes unitários — rotas de fila

&ensp;Cobrem as rotas de enfileiramento, status, revoke e controle de consumo da fila, sem dependência de Redis ou worker reais.

```bash
pytest apps/backend/tests/test_optimize.py -v
```

| Teste                                              | Endpoint                                    | Cenário                     | Resultado esperado |
| -------------------------------------------------- | ------------------------------------------- | --------------------------- | ------------------ |
| `test_optimize_mock_enqueues_task`                 | `POST /api/v1/optimize`                     | enqueue com mock            | 202 + `task_id`    |
| `test_optimize_file_without_data_path_returns_400` | `POST /api/v1/optimize`                     | file sem `data_path`        | 400                |
| `test_optimize_missing_fields_returns_422`         | `POST /api/v1/optimize`                     | payload incompleto          | 422                |
| `test_task_status_returns_payload`                 | `GET /api/v1/optimize/tasks/{task_id}`      | task `SUCCESS`              | 200 + `result`     |
| `test_task_status_failed_returns_error`            | `GET /api/v1/optimize/tasks/{task_id}`      | task `FAILURE`              | 200 + `error`      |
| `test_task_revoke_returns_ack`                     | `DELETE /api/v1/optimize/tasks/{task_id}`   | revoke simples              | 200 + `revoked`    |
| `test_task_revoke_with_terminate_flag`             | `DELETE /api/v1/optimize/tasks/{task_id}`   | revoke com `terminate=true` | 200 + `revoked`    |
| `test_queue_pause_resume`                          | `POST /api/v1/optimize/queue/pause\|resume` | fila padrão                 | 200 + `action`     |
| `test_queue_pause_resume_with_custom_queue`        | `POST /api/v1/optimize/queue/pause\|resume` | fila customizada            | 200 + `action`     |

&ensp;Última execução registrada: **11 passed, 1 skipped** (executados localmente com `conda run -n inteliM6 python -m pytest`).

### 9.2 Testes de integração — Celery e Redis

&ensp;Dispara duas tasks mock simultaneamente e valida que ambas concluem com sucesso. Requer Redis e worker ativos via Docker.

```bash
RUN_CELERY_INTEGRATION=1 pytest apps/algoritmo/test_queue_integration.py -v
```

&ensp;A variável `RUN_CELERY_INTEGRATION=1` funciona como chave de segurança: sem ela, o teste é pulado automaticamente para evitar execução acidental. Para rodar todos os testes marcados como `integration`:

```bash
RUN_CELERY_INTEGRATION=1 pytest -m integration -v
```

&ensp;Última execução registrada: **1 teste aprovado** em 0.46s.

### 9.3 Teste e2e — upload MinIO + enfileiramento

&ensp;Valida o fluxo completo de upload e otimização: criação de usuário, geração de URL pré-assinada, upload do CSV no MinIO, confirmação e validação do arquivo, enfileiramento da otimização e aguardo de `SUCCESS`. Requer MinIO, back-end e worker ativos.

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

&ensp;Última execução registrada: **1 teste aprovado** em 1.25s.

### 9.4 Testes Bruno — suíte completa

&ensp;Testes de contrato HTTP usando o runner Bruno CLI. Cobrem healthcheck, otimização, usuários, execuções, resultados, dashboard e exportações.

```bash
cd apps/backend/bruno
npx @usebruno/cli run --env-file environments/local.bru -r
```

&ensp;Observação: os scripts Bruno relacionados a `executions` foram atualizados para o fluxo assíncrono — `criar-execucao.bru` agora espera `202` e salva `task_id`; `status-execucao.bru` aceita `em_fila` ou `concluida`. Ao executar coleções end-to-end, inclua polling entre as etapas ou execute a verificação de status repetidamente até `concluida`.

&ensp;Última execução registrada:

```text
📊 Execution Summary
┌───────────────┬────────────────┐
│ Metric        │     Result     │
├───────────────┼────────────────┤
│ Status        │     ✓ PASS     │
├───────────────┼────────────────┤
│ Requests      │ 15 (15 Passed) │
├───────────────┼────────────────┤
│ Tests         │     30/30      │
├───────────────┼────────────────┤
│ Duration (ms) │      2980      │
└───────────────┴────────────────┘
```

### 9.5 Recomendações para próxima etapa

&ensp;Recomenda-se adicionar testes de integração para os seguintes cenários ainda não cobertos:

- Criação de usuário e bloqueio de e-mail duplicado.
- Bloqueio de execução simultânea por usuário (`em_fila` ou `em_execucao`).
- Listagem paginada de resultados com proteção entre usuários distintos.
- Exportação CSV e XLSX com verificação de integridade do arquivo gerado.
- Revogação de task com `terminate=true` e atualização de status para `revogada`.

## 10. Limitações da versão atual

&ensp;A versão atual entrega o primeiro fluxo funcional de back-end integrado ao banco, mas ainda possui limitações planejadas:

- O fluxo principal foi migrado para assíncrono: o backend enfileira e o worker persiste os resultados. Para testes locais sem worker ativo, `optimization_service.py` ainda disponibiliza uma implementação mock.
- Não há autenticação por token; o isolamento é feito por `usuario_id`.
- A materialized view `dashboard_execucao` é atualizada após conclusão ou remoção de execução, mas não após revogação via fila.
- O serviço de otimização mockado deve ser substituído pelo algoritmo definitivo e roteado pelo mecanismo assíncrono já operacional em `/api/v1/optimize`.
- `task_time_limit` e `acks_late` não estão configurados: tasks sem limite de tempo podem travar indefinidamente, e tasks iniciadas por um worker que reinicia não são reenfileiradas automaticamente.

### 10.1 Estado da documentação

&ensp;A documentação foi revisada na entrega atual para refletir a estrutura completa do projeto. Todas as camadas estão documentadas:

- ✅ **Estrutura de pastas**: inclui todos os módulos de `core/`, `services/`, `repositories/`, `routers/`, `dependencies/`, `schemas/` e `tests/`.
- ✅ **Configuração e infra**: 6 módulos em `core/` completamente documentados.
- ✅ **Services**: 7 services descritos (execution, optimization, result, dashboard, export, uploads, optimizer).
- ✅ **Repositories**: 6 repositories descritos (user, execution, result, uploads, dashboard, comparison).
- ✅ **Routers**: 10 routers mapeados com todos os endpoints por domínio.
- ✅ **Testes**: estrutura de testes com conftest, unitários, integração e Bruno CLI.

&ensp;Qualquer discrepância entre documentação e implementação pode ser reportada para atualização contínua.

## 11. Otimizador

### 11.1 Visão geral do fluxo assíncrono

&ensp;A execução do solver ocorre de forma assíncrona via Celery com Redis como broker. Esse mecanismo já está operacional pela rota `/api/v1/optimize` e isola completamente o tempo de processamento do algoritmo da latência de resposta da API.

&ensp;O fluxo completo é:

1. O back-end (ou qualquer produtor) publica uma mensagem na fila `otimizacao` do Redis via `POST /api/v1/optimize`.
2. A rota retorna imediatamente `202 Accepted` com o `task_id`.
3. O worker Celery consome a mensagem e executa o pipeline: preprocess → LP → simplex → postprocess.
4. O resultado retorna como um dicionário JSON com `summary` e `clients`, pronto para persistência.
5. O front-end consulta `GET /api/v1/executions/{execucao_id}/status` até o status ser `concluida` ou `falhou`. Para tasks disparadas diretamente pela rota `/api/v1/optimize`, o polling alternativo é `GET /api/v1/optimize/tasks/{task_id}`.

### 11.2 Componentes e responsabilidades

&ensp;Os módulos do algoritmo envolvidos na execução assíncrona são:

- **`apps/algoritmo/worker.py`**: configura o broker e backend Celery, define a fila padrão `otimizacao` e garante o registro das tasks na inicialização.
- **`apps/algoritmo/tasks.py`**: ponto de entrada da fila. A função `run_optimization_task` recebe o payload, executa o pipeline e — quando o payload contém `execucao_id` — persiste os `resultados` diretamente no PostgreSQL e atualiza a linha correspondente em `execucoes` (`status`, timestamps e métricas). A persistência do worker utiliza `psycopg2` para operações síncronas no contexto da task; `_get_params` centraliza os parâmetros globais default.
- **`apps/algoritmo/preprocess.py`**: recalibração de PD e filtros de elegibilidade.
- **`apps/algoritmo/lp_builder.py`**: montagem da matriz de restrições e dos bounds por cliente.
- **`apps/algoritmo/algoritmo_simplex.py`**: solver simplex tabular com regra de Bland e suporte a bounds superiores por variável.
- **`apps/algoritmo/postprocess.py`**: piso, arredondamento, corte por PD média e recálculo do lucro final.

### 11.3 Payload esperado pela fila

&ensp;A task aceita um dicionário com os campos abaixo. Todos são opcionais, com defaults definidos em `_get_params`:

- `dataset`: `"mock"` ou `"file"`. Default: `"mock"`.
- `data_path`: caminho do parquet quando `dataset == "file"` (modo legado, usa `DATA_PATH`).
- `file_bucket`, `file_key`, `file_format`: referência ao objeto no MinIO quando `dataset == "file"` (modo recomendado).
- `limit`: inteiro para limitar o número de linhas processadas.
- `params`: dicionário que sobrescreve os parâmetros globais (`r`, `u`, `lgd`, `T`, `l_min`, `l_max`, `pd_fin_ref`, `pd_ref`).

&ensp;Exemplo com arquivo no MinIO:

```json
{
  "dataset": "file",
  "file_bucket": "uploads",
  "file_key": "uploads/1/8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1.parquet",
  "file_format": "parquet",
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

### 11.4 Resultado retornado pela fila

&ensp;A task retorna um dicionário com dois campos:

```json
{
  "summary": {
    "status": "APROVADA",
    "total_clientes": 1000,
    "aprovados": 901,
    "recusados": 99,
    "pd_media": 0.03421,
    "valor_objetivo": 1234567.89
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

&ensp;O campo `clients` contém uma linha por cliente no mesmo formato da tabela `resultados`, pronto para inserção em lote via `COPY`.

### 11.5 Upload e armazenamento externo (MinIO)

&ensp;O fluxo de upload permite aceitar arquivos grandes sem gravar em disco local no back-end. O arquivo trafega diretamente entre o front-end e o MinIO; o back-end valida metadados e emite a URL temporária.

&ensp;O fluxo completo é:

1. Front-end solicita `POST /api/v1/uploads/presign` com nome, tipo e tamanho do arquivo.
2. Back-end valida tamanho máximo (`UPLOAD_MAX_MB`) e extensão permitida (CSV/Parquet).
3. Back-end retorna URL pré-assinada com expiração configurável (`PRESIGN_EXPIRATION_SECONDS`).
4. Front-end faz upload direto para o MinIO usando a URL.
5. Front-end solicita `POST /api/v1/uploads/confirm` com o `file_id`.
6. Back-end valida o formato real do arquivo no storage e atualiza `uploads.status` para `validated` ou `rejected`.
7. Front-end envia `POST /api/v1/optimize` com `dataset="file"` e `file_id`.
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

```
Usuário: minioadmin
Senha:   minioadmin
```

#### Criação do bucket na primeira execução

&ensp;O bucket definido em `STORAGE_BUCKET` (`uploads` por padrão) é criado automaticamente na subida do container pelo serviço `minio-init`, que depende do MinIO e executa o comando `mb -p local/${STORAGE_BUCKET}` usando a imagem `minio/mc`. Após a criação inicial, qualquer restart do container preserva os dados desde que o volume `minio_data` esteja configurado no `docker-compose.yml`.

### 11.6 Variáveis de ambiente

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
UPLOAD_MAX_MB=100
PRESIGN_EXPIRATION_SECONDS=300
```

### 11.7 Onde implementar mudanças de negócio

&ensp;A tabela abaixo mapeia cada tipo de mudança ao arquivo correto do pipeline:

| Mudança                                                                     | Arquivo                                                                 |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Regras de elegibilidade, recalibração e cálculo de `alpha`                  | `apps/algoritmo/preprocess.py`                                          |
| Restrições do LP e função objetivo                                          | `apps/algoritmo/lp_builder.py`                                          |
| Regras de pós-processamento (piso, arredondamento, corte por PD)            | `apps/algoritmo/postprocess.py`                                         |
| Parâmetros globais default (r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref) | `apps/algoritmo/tasks.py` — função `_get_params`                        |
| Configuração de fila, broker e rotas Celery                                 | `apps/algoritmo/worker.py`                                              |
| Persistência de resultados no banco ao final da task                        | `apps/algoritmo/tasks.py` — início/fim de `_run_optimization`           |
| Múltiplas filas ou prioridades                                              | `apps/algoritmo/worker.py` — campo `task_default_queue` e `task_routes` |

### 11.8 Configuração do worker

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

### 11.9 Monitoramento do worker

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

&ensp;Se uma execução ficar indefinidamente em `em_execucao` (worker travou ou foi reiniciado):

```bash
# 1. Verificar se o worker está rodando
docker compose ps worker

# 2. Revogar a task pelo task_id registrado no banco
docker exec otimizador_worker celery -A algoritmo.worker control revoke {task_id} --terminate

# 3. Atualizar o status no banco manualmente
docker exec -it otimizador_db psql -U postgres -d otimizador_credito -c \
  "UPDATE execucoes SET status='falhou', mensagem_erro='Revogada manualmente', timestamp_fim=NOW() WHERE task_id='{task_id}';"
```

## 12. Conclusão

&ensp;A migração para execução assíncrona via Celery e Redis foi concluída nesta entrega: o endpoint `POST /api/v1/executions` enfileira a task e retorna imediatamente; o worker executa o pipeline e persiste os resultados de forma independente. A arquitetura modular e o fluxo de upload via MinIO, com rastreabilidade completa por `file_id` e controle de concorrência por usuário, consolidam a infraestrutura necessária para a operação do sistema em escala.

&ensp;A documentação foi revisada e atualizada para refletir completamente a estrutura do projeto, incluindo:

- Detalhamento de todos os módulos em `core/` (config, database, db, logging, auth, storage)
- Documentação de `dependencies/` para injeção de dependências FastAPI
- Descrição completa dos **7 services** (execution, optimization, result, dashboard, export, uploads, optimizer)
- Descrição completa dos **6 repositories** (user, execution, result, uploads, dashboard, comparison)
- Especificação de todos os **7 routers** com seus endpoints agrupados por domínio (health, users, executions, results, dashboard, exports, uploads, optimize, run, comparisons)
- Estrutura de testes (conftest, testes unitários e de integração)
- Testes de contrato HTTP com Bruno CLI

&ensp;As próximas evoluções naturais são a cobertura de testes para os endpoints administrativos (DELETE, complete, fail) e a substituição da implementação mock em testes locais pelo pipeline definitivo, que já opera em produção via worker.
