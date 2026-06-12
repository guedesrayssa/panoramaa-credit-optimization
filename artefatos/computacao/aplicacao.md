# Integração da Aplicação — PANORAMA

## 1. Visão geral

&ensp;Este documento descreve as mudanças de integração implementadas no PANORAMA durante a branch `docs/documentacao-backend`. O objetivo foi conectar o front-end React ao back-end FastAPI para o fluxo completo de execução e comparação entre solvers, corrigir bugs identificados em testes e reforçar a confiabilidade da experiência com uma camada de testes automatizados (Vitest para unidade, Playwright para integração end-to-end).

&ensp;As alterações estão distribuídas em seis áreas:

1. Telas implementadas e fluxo de execução end-to-end (seção 2).
2. Correção de dois bugs de integração: disparo quádruplo de execuções e benchmark ausente no modal de Cenários (seção 4).
3. Melhorias de UX: footer sticky, remoção de botão sem efeito, dropdown honesto e aviso de upload (seção 6).
4. Migração de banco de dados para suportar idempotência (seção 5).
5. Testes unitários (Vitest) cobrindo o comportamento de disparo da comparação (seção 8).
6. Testes de integração e2e (Playwright) cobrindo o fluxo completo na aplicação real (seção 9).

---

## 2. Telas e fluxo de integração

### 2.1 Telas implementadas

&ensp;A interface do PANORAMA é composta por oito telas, cada uma mapeada a um estado de `activeTab` gerenciado em `App.jsx`:

| Tela | Aba / componente | Descrição |
|---|---|---|
| Login | `Login.jsx` | Autenticação com email e senha; emite token JWT |
| Cadastro | `Signup.jsx` | Criação de conta; retorna token direto |
| Início | `Inicio.jsx` | Cards de atalho para as demais seções |
| Nova Execução | `Executar.jsx` | Formulário de dois passos + polling de status |
| Resultados | `Resultados.jsx` | Tabela de clientes, KPIs agregados e exportação CSV |
| Comparar Cenários | `Cenarios.jsx` | Seleção e comparação de até duas execuções salvas |
| Visualização do Algoritmo | `Ajustes.jsx` | Sliders de calibragem + gráfico Limite vs. PD |
| Carregando | inline em `Executar.jsx` | Animação de progresso durante polling |

### 2.2 Fluxo de execução end-to-end

&ensp;O diagrama abaixo representa o caminho completo desde o disparo da execução até a exibição dos resultados e do benchmark:

```
1. Usuário preenche parâmetros em "Nova Execução" (Executar.jsx — passo 1)
   ↓
2. Submete o formulário (passo 2) →
   POST /api/v1/run  { dataset: "mock", parametros: {...} }
   ← 201 { execucao_id: N }
   ↓
3. Front-end inicia poll:
   GET /api/v1/executions/N  a cada 2 s
   ← { status: "em_fila" | "concluida" | "falhou" }
   ↓ (status = "concluida")
4. Front-end dispara comparação:
   POST /api/v1/comparisons  { primary_execucao_id: N, ... }
   ← 202 { comparacao_id: M }   ou 409 { comparacao_id: M } se já existir
   Salva { [N]: M } no localStorage → executionComparisons
   ↓
5. Navega automaticamente para "Resultados"
   GET /api/v1/dashboard?limit=50  (alimenta "Comparar Cenários")
   ↓
6. Usuário abre "Comparar Cenários" → modal de detalhes →
   GET /api/v1/comparisons/M
   (ou GET /api/v1/comparisons/by-execucao/N  se não houver localStorage)
   ← { status, bounded_simplex: {...}, or_tools: {...}, delta_objetivo, delta_tempo_ms }
   ↓
7. Painel "Benchmark: Simplex vs OR-Tools" exibido no modal
```

### 2.3 Métricas exibidas no benchmark

&ensp;Quando a comparação está concluída, o modal de detalhes de cada cenário exibe as seguintes métricas lado a lado:

| Métrica | Descrição |
|---|---|
| Valor objetivo | Retorno esperado total da carteira otimizada (`valor_objetivo`) |
| Tempo de execução | Duração em milissegundos de cada solver (`tempo_execucao_ms`) |
| Número de iterações | Iterações do tableau (`num_iteracoes`; OR-Tools retorna 0) |
| Δ Objetivo | Diferença absoluta entre os valores objetivos (`delta_objetivo`) |
| Δ Tempo | Diferença de tempo entre os dois solvers (`delta_tempo_ms`) |

---

## 3. Contexto: fluxo de comparação

&ensp;Após a conclusão de uma execução primária (solver `bounded_simplex`), o front-end dispara automaticamente `POST /api/v1/comparisons`. Esse endpoint cria um par de execuções adicionais — uma por solver — e armazena os resultados lado a lado na tabela `comparacoes`. O front-end rastreia esse relacionamento em memória e no `localStorage` via o mapeamento `executionId → comparacaoId` (`executionComparisons`).

&ensp;Na tela de Cenários, ao abrir o modal de detalhes de uma execução, o front-end busca a comparação vinculada e exibe o painel descrito na seção 2.3. A busca tenta primeiro o `localStorage`; se não encontrar (por exemplo, após reload de página), usa o endpoint `GET /comparisons/by-execucao/{id}` que pesquisa pela coluna `primary_execucao_id`.

---

## 4. Bugs corrigidos

### 4.1 Quatro execuções criadas em vez de três

**Sintoma:** cada clique em "Executar Solver →" gerava 4 execuções no banco (1 primária esperada + 2 da comparação esperadas + 1 extra espúria), ao invés de 3.

**Causa raiz:** dois problemas combinados no `useEffect` de polling em `Executar.jsx`:

1. **React StrictMode double-mount** — em desenvolvimento, o React executa `setup → cleanup → setup` em cada efeito, resultando em dois pollers simultâneos para a mesma execução.
2. **Dependências instáveis** — `onExecutionComplete` e `setActiveTab` eram lambdas inline criadas a cada render de `App.jsx`. Incluí-los no array de dependências do `useEffect` fazia o efeito cancelar e reiniciar a cada render do pai, acumulando pollers concorrentes.

**Correção aplicada em `apps/frontend/src/pages/Executar.jsx`:**

- Introdução de `isActiveRef`: ref booleana setada `true` na abertura e `false` no cleanup. Cada iteração do poller verifica `isActiveRef.current` antes e depois de qualquer `await`; se `false`, para imediatamente.
- Migração de `onExecutionComplete`, `setActiveTab` e `onComparisonCreated` para refs sincronizadas por efeitos dedicados, removendo-os do array de dependências do poller. O array ficou restrito a `[isLoading, executionId, userId]`.

### 4.2 Benchmark não aparecia no modal de Cenários

**Sintoma:** ao abrir o modal de detalhes de uma execução concluída, a seção "Benchmark: Simplex vs OR-Tools" mostrava "Nenhum benchmark disponível para esta execução." mesmo quando a comparação existia no banco.

**Causa raiz:** o componente `<Cenarios>` recebia a prop `executionComparisons` de `App.jsx`, mas a linha de render em `App.jsx` (linha 122) não passava essa prop:

```jsx
// ANTES — prop omitida
<Cenarios setActiveTab={setActiveTab} user={currentUser} />

// DEPOIS — prop corretamente passada
<Cenarios setActiveTab={setActiveTab} user={currentUser} executionComparisons={executionComparisons} />
```

&ensp;Adicionalmente, o `Cenarios.jsx` foi reforçado com um fallback: quando `executionComparisons` não contém o ID da execução (por exemplo, após reload de página), o componente chama `GET /comparisons/by-execucao/{id}` e faz poll até a comparação concluir.

---

## 5. Migração de banco de dados

&ensp;Para suportar idempotência no endpoint `POST /api/v1/comparisons`, foi criada a migration `apps/db/migrations/0004_add_primary_execucao_id.sql`:

```sql
BEGIN;
ALTER TABLE comparacoes
  ADD COLUMN IF NOT EXISTS primary_execucao_id BIGINT
    REFERENCES execucoes(execucao_id);
CREATE INDEX IF NOT EXISTS idx_comparacoes_primary_exec
  ON comparacoes (primary_execucao_id);
COMMIT;
```

&ensp;A coluna `primary_execucao_id` registra a execução primária que originou a comparação. Isso permite:

- **Idempotência no backend**: antes de criar novas execuções, o router `comparisons.py` verifica se já existe uma comparação com o mesmo `primary_execucao_id` para o mesmo usuário. Se encontrar, retorna `409` com o `comparacao_id` existente.
- **Busca cross-reload**: o endpoint `GET /comparisons/by-execucao/{id}` passou a incluir `primary_execucao_id` na cláusula `WHERE`, permitindo encontrar a comparação mesmo após reload da página.

&ensp;O schema Pydantic `ComparacaoCreate` (`apps/backend/schemas/comparisons.py`) ganhou o campo opcional `primary_execucao_id: Optional[int] = None`, e a função `insert_comparacao` no `comparison_repository.py` foi atualizada para persistir esse valor.

---

## 6. Melhorias de UX

### 6.1 Footer sticky na tela de Cenários

&ensp;O botão "Comparar N cenários selecionados →" ficava abaixo da lista de cenários, fora da viewport quando havia muitas execuções. A solução foi aplicar o padrão de scroll interno via CSS em `Cenarios.css`:

| Seletor | Propriedade adicionada |
|---|---|
| `.cenarios-container` | `flex: 1; min-height: 0` |
| `.cenarios-list` | `flex: 1; min-height: 0; overflow-y: auto` |
| `.cenarios-action-footer` | `flex-shrink: 0; border-top: 1px solid #E2E8F0` |

&ensp;Com essa estrutura, a lista rola internamente enquanto o footer permanece sempre visível no rodapé da área de conteúdo.

### 6.2 Remoção do botão "Salvar como cenário"

&ensp;O botão "Salvar como cenário" na tela de Resultados (`Resultados.jsx`) exibia apenas um `alert()` sem efeito real. Foi removido para evitar confusão com o usuário.

### 6.3 Dropdown honesto de bases

&ensp;O seletor de "Modelo" no cabeçalho exibia opções fictícias "Safra M1", "Safra M2" e "Safra M3" que não correspondiam a arquivos disponíveis. O estado inicial foi corrigido em `App.jsx`:

```jsx
// ANTES
const [csvOptions, setCsvOptions] = useState([
  { value: 'base_ref_M1_v2.csv', label: 'Safra M1' },
  { value: 'base_ref_M2_v2.csv', label: 'Safra M2' },
  { value: 'base_ref_M3_v2.csv', label: 'Safra M3' },
]);
const [selectedCsv, setSelectedCsv] = useState('base_ref_M3_v2.csv');

// DEPOIS
const [csvOptions, setCsvOptions] = useState([
  { value: 'mock', label: 'Base simulada (padrão)' },
]);
const [selectedCsv, setSelectedCsv] = useState('mock');
```

&ensp;Ao fazer upload de um arquivo real, o item correspondente é adicionado dinamicamente ao dropdown.

### 6.4 Aviso de upload

&ensp;Foi adicionado um aviso em `Layout.jsx` dentro do modal de upload, informando sobre o limite de tamanho e o tempo de processamento esperado para bases grandes:

```jsx
<div style={{ background: '#FFFBEB', border: '1px solid #FCD34D', ... }}>
  <strong>⚠ Atenção:</strong> safras muito grandes podem levar{' '}
  <strong>mais de 20 minutos</strong> para serem processadas.
  O limite de upload é de <strong>300 MB</strong> — use o formato Parquet
  para arquivos maiores.
</div>
```

&ensp;O limite de `UPLOAD_MAX_MB` é configurável via variável de ambiente no arquivo `apps/.env`. A validação ocorre em dois pontos: no endpoint `POST /api/v1/uploads/presign` (back-end) e na leitura do arquivo pelo worker (`apps/algoritmo/storage.py`).

---

## 7. Estrutura de arquivos alterados

&ensp;A tabela abaixo resume os arquivos criados ou modificados nesta branch:

| Arquivo | Tipo de mudança |
|---|---|
| `apps/frontend/src/pages/Executar.jsx` | Correção: `isActiveRef` + deps do poller |
| `apps/frontend/src/pages/Cenarios.jsx` | Correção: fallback `by-execucao` + loading movido |
| `apps/frontend/src/pages/Cenarios.css` | Sticky footer via flex interno |
| `apps/frontend/src/pages/Resultados.jsx` | Remoção do botão "Salvar como cenário" |
| `apps/frontend/src/App.jsx` | Passa `executionComparisons` para `<Cenarios>`; dropdown corrigido |
| `apps/frontend/src/components/Layout.jsx` | Aviso de upload no modal |
| `apps/frontend/src/test/executar-comparison.test.jsx` | Testes Vitest (novo) |
| `apps/frontend/e2e/auth.spec.js` | Testes Playwright — autenticação (novo) |
| `apps/frontend/e2e/execution.spec.js` | Testes Playwright — execução (novo) |
| `apps/frontend/e2e/cenarios.spec.js` | Testes Playwright — cenários (novo) |
| `apps/frontend/e2e/ui.spec.js` | Testes Playwright — UX (novo) |
| `apps/frontend/e2e/helpers/auth.js` | Helper de autenticação para testes (novo) |
| `apps/frontend/e2e/global-teardown.js` | Teardown: remove execuções do usuário de teste (novo) |
| `apps/frontend/playwright.config.js` | Configuração do Playwright (novo) |
| `apps/backend/schemas/comparisons.py` | Campo `primary_execucao_id` no schema Pydantic |
| `apps/backend/repositories/comparison_repository.py` | Persistência e busca por `primary_execucao_id` |
| `apps/backend/routers/comparisons.py` | Guard de idempotência e guard de comparação ativa |
| `apps/backend/tests/test_comparisons.py` | Testes pytest de comparação (novo) |
| `apps/db/migrations/0004_add_primary_execucao_id.sql` | Migration — nova coluna (novo) |

---

## 8. Testes unitários (Vitest)

&ensp;Os testes unitários do front-end residem em `apps/frontend/src/test/` e cobrem a lógica de disparo da comparação no componente `Executar`. Foram escritos com `vitest` e `@testing-library/react`.

&ensp;Para executar:

```bash
cd apps/frontend
npm run test
```

| Teste | Cenário verificado |
|---|---|
| `fires the comparison exactly once` | `POST /comparisons` é chamado exatamente 1 vez após conclusão |
| `sends primary_execucao_id` | Body do POST contém `primary_execucao_id` igual ao `execucao_id` da execução primária |
| `fires once even on prop change` | Re-render do pai com nova referência de callback não dispara segundo POST |
| `no fire on failure` | Execução com status `falhou` não gera chamada ao endpoint de comparação |
| `calls onComparisonCreated(99, 7)` | Callback `onComparisonCreated` recebe os IDs corretos |
| `localStorage key format` (2 testes) | Chaves numéricas e string são equivalentes no objeto JS |

&ensp;A principal dificuldade técnica foi o uso de `vi.useFakeTimers()` com `userEvent` v14. O `userEvent` gerencia seus próprios timers internamente e entra em deadlock quando os timers do Vitest estão no modo fake. A solução foi substituir `userEvent.click(button)` por `fireEvent.submit(form)`, que é síncrono e não interage com o loop de timers.

---

## 9. Testes de integração e2e (Playwright)

&ensp;Os testes Playwright residem em `apps/frontend/e2e/` e testam a aplicação completa rodando no Docker. Eles exigem a stack completa ativa (frontend em `http://localhost:5173`, backend em `http://localhost:8001`).

### 9.1 Configuração

&ensp;O Playwright foi instalado como dependência de desenvolvimento do pacote frontend:

```bash
cd apps/frontend
npm install --save-dev @playwright/test
npx playwright install chromium
```

&ensp;A configuração em `playwright.config.js` define:

- `baseURL: 'http://localhost:5173'`
- `timeout: 45_000` — execuções mock concluem em < 30 s em condições normais.
- `retries: 1` — um retry automático para isolar falhas de condição de corrida.
- Relatório HTML gerado em `playwright-report/`.

&ensp;Para executar a suíte completa:

```bash
cd apps/frontend
npm run test:e2e
```

&ensp;Para modo interativo com inspetor visual:

```bash
npm run test:e2e:ui
```

### 9.2 Estrutura dos testes

&ensp;Os testes estão organizados em quatro arquivos:

#### `e2e/auth.spec.js` — autenticação

| Teste | O que verifica |
|---|---|
| Exibe tela de login sem sessão | Título "Login" e campo de email visíveis |
| Erro com campos vazios | Mensagem de validação ao submeter sem preencher |
| Erro com credenciais inválidas | Mensagem de erro retornada pelo backend |
| Navega para cadastro | Clique em "Criar Conta" abre a tela de registro |
| Redireciona após login bem-sucedido | Workspace "Início" aparece após login válido |
| Persiste sessão após reload | Sessão no localStorage restaura sem cair no login |

#### `e2e/execution.spec.js` — fluxo de execução

| Teste | O que verifica |
|---|---|
| Exibe formulário no passo 1 | Campos de parâmetros e botão "Próximo →" visíveis |
| Avança para passo 2 | Botão "Executar Solver →" aparece após "Próximo →" |
| Exibe loading após submeter | Indicador de progresso visível durante execução |
| Navega para Resultados após conclusão | `POST /run` e polling concluem; aba Resultados ativa |
| `POST /comparisons` disparado uma vez | Interceptação de rede confirma exatamente 1 chamada |
| Body contém `primary_execucao_id` | Campo numérico > 0 presente no payload da comparação |
| Comparação salva no `localStorage` | `executionComparisons` contém entradas válidas |

#### `e2e/cenarios.spec.js` — tela de Cenários

| Teste | O que verifica |
|---|---|
| Cabeçalho correto | "Selecione 2 cenários para comparar" visível |
| Botão fora do viewport sem scroll | `boundingBox` do botão ≤ altura da viewport |
| Botão desabilitado com < 2 seleções | `disabled` quando menos de 2 cards marcados |
| Habilita comparação com 2 seleções | Botão ativo com 2 cards selecionados |
| Abre modal de detalhes | Clique em "Ver detalhes do cenário" abre modal |
| Seção benchmark no modal | "Benchmark: Simplex vs OR-Tools" visível |
| Dados de ambos os solvers | "Bounded Simplex" e "OR-Tools (GLOP)" visíveis |
| Fallback sem localStorage | Benchmark aparece mesmo sem `executionComparisons` |
| Navega para comparação lateral | "Qual cenário adotar?" visível após confirmar 2 |
| Volta à lista | "← Voltar aos cenários" retorna ao estado inicial |

#### `e2e/ui.spec.js` — correções visuais

| Teste | O que verifica |
|---|---|
| Dropdown sem M1/M2/M3 | Nenhuma opção menciona "Safra M1/M2/M3" |
| Dropdown com 1 opção inicial | Exatamente 1 item antes de qualquer upload |
| Aviso de safras grandes no modal | Texto de alerta presente no modal de upload |
| Limite de MB mencionado | "300 MB" ou "200 MB" no aviso |
| Fechar modal com "Voltar" | Modal fecha ao clicar em "Voltar" |
| Botão "Salvar como cenário" ausente | Removido da tela de Resultados |
| Footer do cenários dentro da viewport | `boundingBox.y + height ≤ viewportHeight` |
| Position do footer é sticky/fixed | `position: sticky` ou `flex-shrink: 0` no CSS computado |
| Navegação sem erros JS | 5 abas percorridas sem `console.error` de origem JS |

### 9.3 Helper de autenticação e teardown

&ensp;O arquivo `e2e/helpers/auth.js` encapsula três funções utilitárias compartilhadas por todos os arquivos de teste:

- `ensureTestUser(request)`: registra o usuário de teste (ignora `409` se já existir) e faz login, retornando o objeto de sessão com `access_token` e `user`.
- `injectSession(page, session)`: usa `page.addInitScript` para inserir a sessão no `localStorage` antes do carregamento da página, evitando que os testes precisem navegar pelo formulário de login.
- `setupAuth(page, request)`: combina os dois anteriores em uma chamada única para uso em `test.beforeEach`.

&ensp;O usuário de teste criado pelos helpers é `playwright_e2e@panorama.test`. Ao final de cada execução da suíte, o arquivo `e2e/global-teardown.js` (referenciado em `playwright.config.js` via `globalTeardown`) executa automaticamente a limpeza:

1. Faz login como o usuário de teste para obter um token válido.
2. Lista todas as execuções via `GET /api/v1/executions?limit=200`.
3. Deleta cada execução via `DELETE /api/v1/executions/{id}` — as comparações vinculadas são removidas em cascata pelo banco.

&ensp;O registro do usuário em si é preservado (a API não expõe `DELETE /users`), mas não há acúmulo de dados entre rodadas.

---

## 10. Como executar a suíte completa de testes

### 10.1 Testes unitários (Vitest)

```bash
cd apps/frontend
npm run test
```

&ensp;Não requer o Docker — os testes mockam a API com `vi.mock('../services/api')`.

### 10.2 Testes de integração Playwright

```bash
# 1. Subir o ambiente completo
cd apps
docker compose up --build -d

# 2. Aguardar o healthcheck da API
curl -s http://localhost:8001/health | grep ok

# 3. Aplicar migrações pendentes (necessário em ambiente novo)
docker exec -it apps-db-1 psql -U postgres -d otimizador_credito \
  -f /docker-entrypoint-initdb.d/migrations/0004_add_primary_execucao_id.sql

# 4. Executar os testes Playwright
cd apps/frontend
npm run test:e2e
```

&ensp;O relatório HTML é gerado em `apps/frontend/playwright-report/`. Para abrir:

```bash
npx playwright show-report
```

### 10.3 Testes de backend (pytest)

```bash
docker exec apps-backend-1 pip install pytest-asyncio
docker exec apps-backend-1 pytest apps/backend/tests -v --asyncio-mode=auto
```

---

## 11. Limitações e próximos passos

&ensp;As seguintes limitações são conhecidas na versão atual:

1. **Testes Playwright requerem stack ativa**: não há servidor de desenvolvimento embutido no Playwright (`webServer` no config). Recomenda-se adicionar um bloco `webServer` ao `playwright.config.js` para inicializar o Vite automaticamente, mas isso ainda requereria o backend e o banco rodando externamente.

2. **Registro do usuário de teste persiste no banco**: o teardown em `e2e/global-teardown.js` remove automaticamente todas as execuções criadas durante os testes (e as comparações vinculadas por `ON DELETE CASCADE`). O registro do usuário `playwright_e2e@panorama.test` em si é preservado por não existir endpoint `DELETE /users` na API atual. Não há acúmulo de dados de execução entre rodadas.
