# Correções Necessárias em `artefatos/computacao/back-end.md`

> **Objetivo:** Alinhar a documentação do back-end à implementação real do projeto, garantindo que desenvolvedores, avaliadores e mantenedores tenham uma referência precisa dos componentes, endpoints, fluxos e limitações atuais.
>
> **Base de análise:** Código-fonte de `apps/backend/`, `apps/algoritmo/`, `apps/db/` e `apps/docker-compose.yml`.

---

## Resumo executivo

A documentação atual descreve uma versão **anterior** do back-end, na qual não havia autenticação e o isolamento entre usuários era feito apenas pelo envio explícito de `usuario_id` nos bodies/query params. A implementação atual introduziu **autenticação JWT Bearer**, novos endpoints, novas colunas no banco, uma tabela de comparações entre solvers e alterações significativas no fluxo de execução assíncrona. Além disso, existem divergências de contrato, endpoints não documentados, campos de schema desatualizados e limitações de segurança que precisam ser comunicadas.

Este documento lista, por seção do `back-end.md`, tudo o que deve ser corrigido, removido, adicionado ou reescrito.

---

## 1. Visão geral (seção 1)

### 1.1 Autenticação
- **Está errado:** "Nesta versão, ainda não há autenticação por token ou sessão. O isolamento de dados é feito exigindo `usuario_id` nas operações..." (seção 4 atual).
- **Deve ficar:** O back-end possui autenticação JWT. A maioria dos endpoints protegidos exige `Authorization: Bearer <token>`. O `usuario_id` é extraído do token e ignorado quando enviado pelo cliente.

### 1.2 Componentes ativos
- **Adicionar à lista:**
  - `auth`: registro e login de usuários com JWT.
  - `comparacoes`: tabela e endpoints para comparação entre solvers `bounded_simplex` e `or_tools`.
- **Corrigir:** O schema base (`apps/db/schema.sql`) não inclui `senha_hash` em `usuarios` nem as colunas `solver`, `tempo_execucao_ms`, `num_iteracoes` em `execucoes`. Essas alterações são aplicadas pelas migrations `0003` e `0002`, respectivamente. A visão geral deve deixar claro que o schema inicial precisa ser acompanhado das migrations.

### 1.3 Fluxo assíncrono
- **Está impreciso:** "O worker é responsável por executar o pipeline (preprocess → LP → simplex → postprocess)..."
- **Deve ficar:**
  - Para `dataset="file"` ou quando `data_path` é informado, o worker executa o pipeline local.
  - Para `dataset="mock"`, o worker **tenta primeiro** chamar o `OptimizationService` do backend (mock), caindo no pipeline local apenas se houver falha de importação.
  - O worker **nunca** grava `status = 'em_execucao'`. Ele grava `concluida` ou `falhou` diretamente.

---

## 2. Estrutura de pastas (seção 2)

### 2.1 Arquivos faltantes na árvore
A árvore de diretórios documentada deve incluir:

```text
apps/backend/routers/auth.py            # NOVO — autenticação JWT
apps/backend/tests/test_auth.py         # NOVO — testes de autenticação
apps/backend/tests/test_comparisons.py  # NOVO — testes de comparação/dashboard
```

### 2.2 Módulos de `core/`
- **`core/auth.py`:** descrição está desatualizada. Hoje contém:
  - `hash_password` / `verify_password` usando `bcrypt`.
  - `create_access_token` / `decode_access_token` usando `python-jose` + JWT.
- **`core/config.py`:** adicionar à documentação as variáveis JWT:
  - `JWT_SECRET`
  - `JWT_ALGORITHM`
  - `JWT_EXPIRATION_MINUTES`
- **`core/db.py`:** descrever como utilitário que fornece `get_db_conn` (pool assíncrono) para injeção de dependências.

### 2.3 `dependencies/`
- A descrição da injeção de `get_user_id` está obsoleta. Hoje existe apenas `get_current_user`, que valida o token Bearer e retorna o usuário do banco.
- Remover o exemplo de uso de `usuario_id = Depends(get_user_id)`.

### 2.4 `tests/`
- Incluir na descrição:
  - `test_auth.py`: valida criação/decodificação de token, registro, login e proteção de rotas.
  - `test_comparisons.py`: valida exclusão de execuções de comparação do dashboard e idempotência por `primary_execucao_id`.

---

## 3. Detalhes dos services (seção 2.2)

### 3.1 `execution_service.py`
- **Corrigir:** não possui método para marcar execução como falha; essa operação é feita diretamente pelo router `executions.py` chamando `ExecutionRepository.fail`.
- **Corrigir:** embora injete `OptimizationService`, ele **não é utilizado** no fluxo de produção. A enfileiramento é feito via `celery_app.send_task("algoritmo.run_optimization", ...)`.
- **Adicionar:** `complete_existing` é um endpoint manual que recalcula métricas a partir dos resultados já persistidos e chama `refresh_dashboard`.

### 3.2 `optimization_service.py`
- **Reescrever:** não é uma "interface para o pipeline de otimização com chamada ao Celery". É um **mock local** que gera resultados sintéticos e é usado apenas como fallback para testes/mock pelo worker.
- **Observar:** não é chamado por nenhum router HTTP.

### 3.3 `optimizer.py`
- **Reescrever:** não é um "wrapper/factory para diferentes solvers". Expõe operações da fila Celery: `enqueue_optimization`, `get_task_status`, `revoke_task`, `pause_queue`, `resume_queue`.
- A função `run_optimization` síncrona existe no arquivo, mas **não é utilizada** pelos routers atuais e sempre usa `bounded_simplex`.

### 3.4 `result_service.py`
- **Corrigir:** não realiza "cálculos de estatísticas por cliente". Apenas delega consultas ao `result_repository.py`.

### 3.5 `dashboard_service.py`
- **Corrigir:** não "calcula KPIs". Apenas lê da materialized view `dashboard_execucao`.
- **Corrigir:** não oferece "histórico e tendências". Oferece listagem paginada, último dashboard e dashboard por execução.

### 3.6 `export_service.py`
- **Corrigir:** a exportação XLSX é básica, **sem formatação** de células.

### 3.7 `uploads_service.py`
- **Adicionar observação:** há um provável bug em `create_presign` onde `self.repo.mark_rejected(file_id, exc.detail)` é chamado com `file_id` antes de ele ser definido.
- **Corrigir:** schema de entrada usa `file_name`, não `filename`.
- **Corrigir:** resposta de `POST /api/v1/uploads/presign` é `201 Created`, não `200 OK`.

---

## 4. Detalhes dos repositories (seção 2.3)

### 4.1 `execution_repository.py`
- Adicionar métodos não documentados:
  - `create_enqueued`: usado em todos os fluxos de criação de execução.
  - `update_task_id`: grava o `task_id` do Celery após o enfileiramento.
  - `refresh_dashboard`: dispara `REFRESH MATERIALIZED VIEW dashboard_execucao`.
- Remover ou descrever como legado o método `create` (cria execução em `em_execucao`, não é usado nos fluxos atuais).

### 4.2 `result_repository.py`
- Adicionar métodos reais:
  - `metrics_for_execution`: calcula métricas agregadas a partir dos resultados.
  - `export_rows`: retorna linhas para exportação CSV/XLSX.

### 4.3 `user_repository.py`
- Adicionar método `get_by_email_with_password`: usado no login.
- Remover a menção a "validação de unicidade de e-mail" como responsabilidade do repository — a unicidade é garantida pela constraint do banco.

### 4.4 `comparison_repository.py`
- **Reescrever:** o repository não "cria par de execuções". As execuções são criadas no router; o repository apenas insere o registro de comparação.
- Adicionar funções reais:
  - `insert_comparacao`
  - `get_comparacao`
  - `get_comparacao_by_execucao`
  - `consolidate_comparacao`

### 4.5 `dashboard_repository.py`
- **Corrigir:** não permite "filtro por intervalo de datas".
- **Corrigir:** não realiza "cálculos agregados de KPIs"; apenas lê da view.
- **Adicionar:** execuções pertencentes a `comparacoes` são excluídas do dashboard via cláusula `NOT IN (SELECT execucao_bounded_id/execucao_ortools_id FROM comparacoes)`.

---

## 5. Segurança e isolamento (seção 4)

### 5.1 Reescrever completamente
A seção 4 deve ser substituída por uma descrição do modelo de autenticação JWT:

- Os endpoints `POST /api/v1/auth/register` e `POST /api/v1/auth/login` são públicos.
- `GET /health` é público.
- `GET /api/v1/optimize/defaults`, `POST /api/v1/optimize/queue/pause` e `POST /api/v1/optimize/queue/resume` estão públicos no código atual.
- Todos os demais endpoints de negócio exigem `Authorization: Bearer <token>`.
- O token contém `sub` com o `usuario_id`.
- O `usuario_id` enviado pelo cliente em bodies/query params é sobrescrito pelo valor do token.

### 5.2 Limitações de segurança a documentar
- `GET /api/v1/users/{user_id}` permite buscar qualquer usuário por ID, não apenas o usuário autenticado.
- `GET /api/v1/users/{user_id}/latest-execution` e `GET /api/v1/users/{user_id}/latest-results` também não restringem ao próprio usuário.
- Endpoints de pausa/retomada da fila (`/api/v1/optimize/queue/pause|resume`) não exigem autenticação, permitindo que qualquer cliente pare o processamento.

---

## 6. Fluxo de execução da otimização (seção 5)

### 6.1 Corrigir o passo a passo
O fluxo documentado deve refletir o código:

1. Cliente autenticado chama `POST /api/v1/executions` com `parametros`, `base_origem`, `base_hash`.
2. Back-end valida usuário e verifica se há execução ativa (`em_fila` ou `em_execucao`).
3. Cria linha em `execucoes` com `status = 'em_fila'` e `solver = 'bounded_simplex'`.
4. Enfileira task Celery `algoritmo.run_optimization`.
5. Atualiza `execucoes.task_id`.
6. Retorna `202 Accepted` com `execucao_id`, `task_id` e `status = 'em_fila'`.
7. Worker consome a task e executa:
   - `mock` → tenta `OptimizationService.run_optimization`; em falha, executa pipeline local.
   - `file`/`data_path` → executa pipeline local (`preprocess → lp_builder → solver → postprocess`).
8. Worker persiste resultados em `resultados` via `psycopg2`.
9. Worker atualiza `execucoes` para `concluida` (ou `falhou`), preenchendo métricas, `solver`, `tempo_execucao_ms`, `num_iteracoes`.
10. Worker dispara `REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao`.

### 6.2 Remover afirmações incorretas
- O worker **não** atualiza `status = 'em_execucao'`.
- O worker **não** grava `timestamp_inicio` no início do processamento; usa `COALESCE(timestamp_inicio, NOW())` apenas no UPDATE final.
- O endpoint `POST /api/v1/executions/{id}/complete` é manual, não é chamado pelo worker.

---

## 7. WebAPI e endpoints (seção 6)

### 7.1 Health (6.1)
- `GET /health` continua público — manter.

### 7.2 Usuários (6.2)
- **Remover:** `POST /api/v1/users` — endpoint não existe.
- **Adicionar:**
  - `POST /api/v1/auth/register` — cria usuário com `nome`, `email`, `senha`; retorna token + usuário.
  - `POST /api/v1/auth/login` — autentica com `email`, `senha`; retorna token + usuário.
  - `GET /api/v1/users/me` — retorna usuário autenticado.
- **Atualizar:** todos os endpoints de usuários exigem token Bearer.
- **Corrigir exemplo:** criação de usuário agora requer `senha`.

```json
{
  "nome": "Joana Silva",
  "email": "joana@example.com",
  "senha": "senha-segura"
}
```

### 7.3 Execuções (6.3)
- Atualizar exemplos para usar header `Authorization: Bearer <token>`.
- Atualizar `ExecutionResponse` para incluir `solver`, `tempo_execucao_ms`, `num_iteracoes`.
- Documentar que `POST /api/v1/executions` ignora `usuario_id` no body e usa o do token.

### 7.4 Resultados (6.4)
- Atualizar exemplos para autenticação Bearer.
- Remover query param `usuario_id` dos exemplos.

### 7.5 Dashboard (6.5)
- Atualizar exemplos para autenticação Bearer.
- Documentar que execuções de comparações são excluídas do dashboard.

### 7.6 Exportações (6.6)
- Atualizar exemplos para autenticação Bearer.
- Corrigir: XLSX é gerado sem formatação.

### 7.7 Uploads (6.7)
- Corrigir body de `POST /api/v1/uploads/presign`: campo é `file_name`, não `filename`.
- Remover `usuario_id` do body (vem do token).
- Corrigir status de resposta para `201 Created`.

### 7.8 Comparação entre solvers (6.8)
- **Adicionar endpoint faltante:** `GET /api/v1/comparisons/by-execucao/{execucao_id}`.
- **Corrigir contrato de resposta de `POST /api/v1/comparisons`:**
  - Status real: `em_execucao` (não `pendente`).
  - Estrutura real:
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
- Documentar o campo opcional `primary_execucao_id` no body.
- Atualizar exemplos para autenticação Bearer.

### 7.9 Rota composta `/run` (6.9)
- **Adicionar endpoint faltante:** `POST /api/v1/run/upload` — recebe `UploadFile` e `parametros` (Form), salva arquivo localmente em `/uploads` e enfileira execução.
- Corrigir body de `POST /api/v1/run` (dataset="file"): campo é `file_name`.
- Corrigir resposta de mock: retorna apenas `execucao_id` e `status`.
- Documentar que `/run` e `/run/confirm` usam token Bearer.

### 7.10 Rotas de otimização (6.10)
- Atualizar `POST /api/v1/optimize`:
  - Remove `usuario_id` do body.
  - Body com arquivo usa `file_id` de upload validado.
  - A rota não cria registro em `execucoes`; apenas enfileira task.
- Documentar que `defaults`, `queue/pause` e `queue/resume` estão sem autenticação.

---

## 8. Banco de dados e persistência (seção 3)

### 8.1 Schema base vs. migrations
- Documentar que o schema base (`apps/db/schema.sql`) está **desatualizado** em relação ao código e que as seguintes migrations devem ser aplicadas:
  - `0001_add_execucao_taskid_timestamp.sql` — adiciona `task_id` e `timestamp_enfileirado`.
  - `0002_add_solver_and_comparisons.sql` — adiciona `solver`, `tempo_execucao_ms`, `num_iteracoes` em `execucoes` e cria tabela `comparacoes`.
  - `0003_add_senha_hash_to_usuarios.sql` — adiciona `senha_hash` em `usuarios`.
  - `0004_add_primary_execucao_id.sql` — adiciona `primary_execucao_id` em `comparacoes`.

### 8.2 Tabela `usuarios`
- Adicionar `senha_hash VARCHAR(256) NOT NULL` à descrição.

### 8.3 Tabela `execucoes`
- Adicionar colunas:
  - `solver VARCHAR(30)`
  - `tempo_execucao_ms INTEGER`
  - `num_iteracoes INTEGER`
- Atualizar o índice único parcial: agora inclui `solver` (`idx_execucao_ativa_por_usuario ON execucoes (usuario_id, status, solver) WHERE status IN ('em_fila', 'em_execucao')`).

### 8.4 Tabela `comparacoes`
- Adicionar descrição completa da tabela:
  - `comparacao_id`, `usuario_id`, `execucao_bounded_id`, `execucao_ortools_id`, `primary_execucao_id`, `status`, timestamps, deltas.

### 8.5 Materialized view `dashboard_execucao`
- Corrigir: o worker usa `REFRESH MATERIALIZED VIEW CONCURRENTLY`.
- O `DELETE /executions` usa `REFRESH MATERIALIZED VIEW` (sem `CONCURRENTLY`).

### 8.6 Redis
- Corrigir exemplo SQL de recuperação após restart: como `em_execucao` nunca é gravado pelo worker, a query deve ser:
  ```sql
  UPDATE execucoes
  SET    status = 'falhou',
         mensagem_erro = 'Task perdida por restart do Redis',
         timestamp_fim = NOW()
  WHERE  status = 'em_fila'
    AND  timestamp_enfileirado < NOW() - INTERVAL '1 hour';
  ```

---

## 9. Otimizador (seção 11)

### 9.1 Componentes
- Adicionar à lista:
  - `apps/algoritmo/storage.py` — leitura de CSV/Parquet do MinIO/S3.
  - `apps/algoritmo/mock_data.py` — dataset mock de 20 clientes.
  - `apps/algoritmo/solvers/` — factory e implementações de `bounded_simplex` e `or_tools`.

### 9.2 Configuração do worker
- Confirmar valores documentados:
  - `concurrency=2`
  - `result_expires` não configurado (padrão 24h)
  - `acks_late` não configurado (padrão `False`)
  - `task_time_limit` e `task_soft_time_limit` não configurados
- Corrigir comando Celery no Dockerfile: `celery -A apps.algoritmo.worker.celery_app worker --loglevel=info --concurrency=2 -Q otimizacao`.

### 9.3 Payload da task
- O payload pode incluir `solver`, `file_bucket`, `file_key`, `file_format`, `data_path`, `execucao_id`, `base_origem`, `base_hash`.
- Documentar que `data_path` é modo legado; o modo recomendado é `file_bucket` + `file_key`.

### 9.4 Retorno da task
- **Corrigir:** quando há `execucao_id`, o retorno é `{"summary": {}, "clients": [...results_rows...]}`. O `summary` fica vazio porque os dados agregados vão para o PostgreSQL.
- Quando não há `execucao_id`, o retorno contém `summary` completo.

### 9.5 Persistência
- Confirmar: usa `psycopg2` + `execute_values`.
- Em caso de erro, grava `falhou` em `execucoes` e relança a exceção.

### 9.6 Onde implementar mudanças
- Adicionar linhas:
  - Leitura de arquivo no MinIO/S3 → `apps/algoritmo/storage.py`
  - Geração de dados mock → `apps/algoritmo/mock_data.py`
  - Seleção e execução de solver → `apps/algoritmo/solvers/factory.py`

---

## 10. Testes (seção 9)

### 10.1 Atualizar lista de testes
- Adicionar `test_auth.py` e `test_comparisons.py`.
- Corrigir o comando de integração Celery: `RUN_CELERY_INTEGRATION=1 pytest apps/algoritmo/test_queue_integration.py -v` (não `apps/backend/...`).

### 10.2 Recomendações de novos testes
- Adicionar testes para:
  - Proteção de rotas sem token.
  - Bloqueio de acesso a dados de outros usuários em `/users/{user_id}`.
  - Autenticação obrigatória em `queue/pause` e `queue/resume`.
  - Integridade do fluxo `/run/upload`.
  - Correção do bug em `uploads_service.create_presign`.

---

## 11. Procedimento para executar (seção 8)

### 11.1 Venv
- Corrigir comando de ativação no Linux/macOS: `source apps/backend/.venv/bin/activate`.

### 11.2 Docker
- Corrigir: `docker compose up --build` deve ser executado dentro de `apps/`, onde está o `docker-compose.yml`.
- Corrigir porta exposta: `http://localhost:8001` externamente, `8000` internamente.
- O schema é carregado de `apps/db/schema.sql`, mas as migrations não são aplicadas automaticamente — documentar necessidade de rodar migrations manualmente ou garantir que o schema base já as inclua.

### 11.3 Variáveis de ambiente
- Adicionar variáveis JWT à documentação.
- Adicionar `DATA_PATH` como opcional para modo legado de arquivo.

---

## 12. Limitações da versão atual (seção 10)

### 12.1 Reescrever
Remover a afirmação de que "a documentação foi revisada e reflete completamente a estrutura do projeto". Em vez disso, listar limitações reais:

1. **Autenticação incompleta:** endpoints como `/users/{user_id}` e `/optimize/queue/pause|resume` não restringem adequadamente o acesso.
2. **Schema base desatualizado:** `apps/db/schema.sql` não reflete colunas adicionadas pelas migrations.
3. **Dupla via de mock:** execuções `dataset="mock"` priorizam o `OptimizationService` do backend em vez de sempre usar o solver local.
4. **Status intermediário ausente:** `em_execucao` não é registrado pelo worker; o cliente só vê `em_fila` → `concluida`/`falhou`.
5. **Resumo vazio:** quando há `execucao_id`, o worker retorna `summary: {}`, dificultando diagnósticos via Celery result backend.
6. **Bug em upload:** `uploads_service.create_presign` referencia `file_id` antes da definição em caso de erro.
7. **Falta de persistência de fila:** Redis sem `appendonly`; tasks pendentes são perdidas em restart.
8. **Limites de task Celery:** `task_time_limit`, `acks_late` e `result_expires` não estão configurados.

---

## 13. Checklist de ações recomendadas

- [ ] Reescrever seção 1 para refletir autenticação JWT e schema/migrations.
- [ ] Atualizar árvore de diretórios em seção 2.
- [ ] Reescrever seções 2.1, 2.2, 2.3 e 2.4 para descrever `auth.py`, JWT, `get_current_user` e novos testes.
- [ ] Reescrever seções 2.2 e 2.3 para descrever services e repositories reais.
- [ ] Reescrever seção 4 (segurança) com modelo JWT e limitações.
- [ ] Corrigir seção 5 (fluxo assíncrono) removendo `em_execucao` e detalhando fallback mock.
- [ ] Atualizar seção 6 com endpoints, contratos e exemplos corretos.
- [ ] Atualizar seção 3 (banco) com schema real e migrations.
- [ ] Atualizar seção 11 (otimizador) com componentes reais e retorno da task.
- [ ] Atualizar seção 9 (testes) com arquivos e comandos corretos.
- [ ] Atualizar seção 8 (execução) com comandos e portas corretos.
- [ ] Reescrever seção 10 com limitações reais.

---

## Referências dos arquivos analisados

- `apps/backend/main.py`
- `apps/backend/core/config.py`
- `apps/backend/core/auth.py`
- `apps/backend/core/database.py`
- `apps/backend/core/db.py`
- `apps/backend/dependencies/auth.py`
- `apps/backend/routers/auth.py`
- `apps/backend/routers/users.py`
- `apps/backend/routers/executions.py`
- `apps/backend/routers/run.py`
- `apps/backend/routers/comparisons.py`
- `apps/backend/routers/optimize.py`
- `apps/backend/routers/uploads.py`
- `apps/backend/services/execution_service.py`
- `apps/backend/services/optimization_service.py`
- `apps/backend/services/optimizer.py`
- `apps/backend/services/uploads_service.py`
- `apps/backend/repositories/execution_repository.py`
- `apps/backend/repositories/comparison_repository.py`
- `apps/backend/repositories/dashboard_repository.py`
- `apps/backend/schemas/users.py`
- `apps/backend/schemas/comparisons.py`
- `apps/backend/schemas/executions.py`
- `apps/backend/tests/test_auth.py`
- `apps/backend/tests/test_comparisons.py`
- `apps/algoritmo/tasks.py`
- `apps/algoritmo/worker.py`
- `apps/db/schema.sql`
- `apps/db/migrations/0001_add_execucao_taskid_timestamp.sql`
- `apps/db/migrations/0002_add_solver_and_comparisons.sql`
- `apps/db/migrations/0003_add_senha_hash_to_usuarios.sql`
- `apps/db/migrations/0004_add_primary_execucao_id.sql`
- `apps/docker-compose.yml`
