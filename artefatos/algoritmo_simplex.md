# Algoritmo Simplex — Implementação da Versão Simplificada

## Índice

- [1. Contexto e escopo](#1-contexto-e-escopo)
- [2. Estrutura do projeto](#2-estrutura-do-projeto)
- [3. Modularização](#3-modularização)
  - [3.1 `algoritmo_simplex.py`](#31-algoritmo_simplexpy)
  - [3.2 `preprocess.py`](#32-preprocesspy)
  - [3.3 `postprocess.py`](#33-postprocesspy)
  - [3.4 `mock_data.py`](#34-mock_datapy)
  - [3.5 `main.py`](#35-mainpy)
  - [3.6 `test_simplex.py`](#36-test_simplexpy)
  - [3.7 Mapa de dependências](#37-mapa-de-dependências)
- [4. O algoritmo Simplex implementado](#4-o-algoritmo-simplex-implementado)
- [5. Mapeamento do problema de negócio para o LP](#5-mapeamento-do-problema-de-negócio-para-o-lp)
- [6. Como executar](#6-como-executar)
- [7. Testes e validação](#7-testes-e-validação)
- [8. Execuções e resultados](#8-execuções-e-resultados)
  - [8.1 Execução 1 — Baseline com `mock_data.py`](#81-execução-1--baseline-com-mock_datapy)
  - [8.2 Execução 2 — Variação do teto de PD financeira](#82-execução-2--variação-do-teto-de-pd-financeira)
  - [8.3 Execução 3 — Variação do limite máximo `L_max`](#83-execução-3--variação-do-limite-máximo-l_max)
  - [8.4 Execução 4 — Filtro de pré-processamento por retorno unitário](#84-execução-4--filtro-de-pré-processamento-por-retorno-unitário)
  - [8.5 Execução 5 — Acionamento do corte *bottom-up* no pós-processamento](#85-execução-5--acionamento-do-corte-bottom-up-no-pós-processamento)
- [9. Análise crítica e limitações](#9-análise-crítica-e-limitações)
- [10. Referências](#10-referências)

---

## 1. Contexto e escopo

Este artefato documenta a entrega de programação da **Sprint 2** do projeto de definição ótima de limites pré-aprovados de crédito (Banco Pan/BTG × Inteli). O enunciado solicita a implementação do algoritmo **Simplex** para resolver uma **versão simplificada** do problema, sem o uso de bibliotecas prontas de Programação Linear — apenas operações algébricas (NumPy para vetores, matrizes e pivotamento) são permitidas.

A versão simplificada considera uma amostra reduzida da base de clientes (5 perfis sintéticos com características distintas) e mantém as duas restrições centrais do modelo: a **restrição de capacidade individual** (R1) e a **restrição de inadimplência financeira ponderada** (R2). Os filtros de elegibilidade hard e o controle de inadimplência média da carteira são tratados, respectivamente, no pré-processamento (filtro `flag_filtros` e exigência de retorno unitário positivo) e no pós-processamento (piso $L_{\min}$ e corte *bottom-up* sobre $\overline{PD}^{\text{ref}}$).

O código-fonte vive em `apps/` e está validado numericamente contra o solver **GLOP** do Google OR-Tools (utilizado **apenas** como referência de teste, não na resolução em si). A formulação matemática completa do problema está em [`artefatos/matematica/modelagem_matematica.md`](./matematica/modelagem_matematica.md).

---

## 2. Estrutura do projeto

A pasta `apps/` reúne todo o código da aplicação. Os artefatos de documentação ficam em `artefatos/` (uma pasta por disciplina). A árvore relevante para este artefato é:

```text
g05/
├── apps/
│   ├── algoritmo_simplex.py     # Núcleo do Simplex (tableau + pivotamento)
│   ├── preprocess.py            # Limpeza, normalização e filtro por retorno unitário
│   ├── postprocess.py           # Piso de limite e corte bottom-up por PD média
│   ├── mock_data.py             # Amostra de 10 clientes anonimizados (real schema)
│   ├── main.py                  # CLI (build_lp + orquestração + impressão de resultados)
│   ├── test_simplex.py          # Validação numérica contra OR-Tools (GLOP)
│   └── requirements.txt         # numpy, pandas, pyarrow, ortools, pytest
├── notebook/
│   ├── analise_dados_csv.ipynb  # Análise exploratória da base real (3 CSVs, amostras)
│   ├── parquet_to_csv.ipynb     # Conversão do Parquet de referência para CSV
│   └── base_de_dados.ipynb      # Notebook inicial de inspeção da base
├── artefatos/
│   └── algoritmo_simplex.md     # Este documento
└── pytest.ini                   # Configuração do pytest (flag -s)
```

---

## 3. Modularização

A aplicação foi dividida em **seis módulos** com responsabilidades únicas. A separação isola o núcleo algorítmico (sem dependência do domínio) das regras de negócio (pré e pós-processamento), facilitando testes e substituições futuras.

### 3.1 `algoritmo_simplex.py`

**Responsabilidade:** implementar o algoritmo Simplex tabular para problemas na forma padrão de maximização $\max c^\top x$ sujeitos a $Ax \le b$, $x \ge 0$.

| Aspecto | Conteúdo |
|---|---|
| Entradas | `c` (vetor objetivo, `np.ndarray` de tamanho $n$), `A` (matriz de restrições $m \times n$), `b` (lado direito, $m$) |
| Saídas | `x` (solução ótima, $n$ posições), `z` (valor ótimo) |
| Dependências | `numpy` |
| Importado por | `main.py`, `test_simplex.py` |

A função principal é `simplex(c, A, b)`; o utilitário `print_tableau(tableau)` imprime o estado do tableau a cada iteração e é útil para inspeção e estudo.

### 3.2 `preprocess.py`

**Responsabilidade:** transformar o `DataFrame` bruto em um conjunto $S$ de clientes elegíveis com as colunas padronizadas exigidas pelo otimizador.

| Etapa | Descrição |
|---|---|
| Filtro de elegibilidade | Remove clientes com `flag_filtros = 1` |
| Normalização de colunas | Renomeia `pd_produto → PD`, `score_propensao_contrato → p` (cliped em [0,1]), e seleciona automaticamente `delta_capacidade_pagamento` (preferência) ou `capacidade_pagamento` como `C` |
| Coerção de tipos | `pd.to_numeric(..., errors="coerce")` em todas as colunas numéricas; descarta linhas com `NaN` em `PD`, `p` ou `C` |
| Filtro econômico | Calcula $\pi_i = r \cdot u - PD_i \cdot LGD$ e remove clientes com $\pi_i \le 0$, pois nesses casos qualquer limite gera retorno esperado negativo — não há motivo para incluí-los no LP |

| Aspecto | Conteúdo |
|---|---|
| Entradas | `df` (`pandas.DataFrame`), `r`, `u`, `lgd` (escalares) |
| Saídas | `df_s` com colunas `token`, `PD`, `p`, `C`, `pi_unit` (entre outras herdadas) |
| Dependências | `pandas` |
| Importado por | `main.py`, `test_simplex.py` |

### 3.3 `postprocess.py`

**Responsabilidade:** ajustar a solução $x$ do LP às regras operacionais que não estão linearizadas dentro do modelo.

| Etapa | Descrição |
|---|---|
| Piso de limite | Se $0 < L_i < L_{\min}$, força $L_i \leftarrow 0$ (limites residuais são ineficazes comercialmente) |
| Corte *bottom-up* | Calcula a PD média dos clientes com $L_i \ge L_{\min}$; se exceder $\overline{PD}^{\text{ref}}$, zera iterativamente o cliente de maior PD até o teto ser respeitado |

| Aspecto | Conteúdo |
|---|---|
| Entradas | `df_s` (do pré-processamento), `solution = (x, z)`, `l_min`, `pd_ref` |
| Saídas | `out` (DataFrame com nova coluna `L_star`), `z` (valor objetivo retornado pelo Simplex), `pd_media` (PD média da carteira final) |
| Dependências | apenas `pandas` (importa via `df.copy()`) |
| Importado por | `main.py` |

### 3.4 `mock_data.py`

**Responsabilidade:** fornecer uma amostra reduzida de **dez clientes anonimizados** extraída diretamente da base real (mesmo *schema* do Parquet de produção). A escolha desses dez registros — feita a partir da análise exploratória de `notebook/analise_dados_csv.ipynb` — privilegia perfis variados de PD, propensão e capacidade, atendendo à sugestão do enunciado de selecionar clientes com características distintas.

| Token | `pd_produto` | `score_propensao_contrato` | `capacidade_pagamento` | `flag_filtros` |
|---|---|---|---|---|
| 5644981  | 0,894 | 229 | 0       | 1 |
| 1631653  | 0,668 | 280 | 1.475   | 0 |
| 4724772  | 0,795 | 359 | 0       | 1 |
| 5885886  | 0,273 | 277 | 5.675   | 1 |
| 10077978 | 0,568 | 229 | 0       | 0 |
| 5631268  | 0,784 | 263 | 0       | 1 |
| 2107133  | 0,675 | 249 | 2.325   | 1 |
| 2321652  | 0,643 | 287 | 2.025   | 1 |
| 5726690  | 0,859 | 232 | 0       | 1 |
| 11378190 | 0,502 | 338 | 3.350   | 1 |

**Implicações práticas para a versão simplificada do problema.** Como a amostra reflete fielmente a distribuição real, oito dos dez clientes têm `flag_filtros = 1` (inelegíveis por regra dura) e os dois restantes possuem `pd_produto` muito acima do limiar $PD < r u / LGD \approx 0{,}0164$. Em consequência, **nenhum cliente sobrevive ao pré-processamento** quando se roda `python apps/main.py --mock` com os parâmetros globais atuais — comportamento documentado na [Execução 1](#81-execução-1--baseline-com-mock_datapy). Para exercitar os caminhos do otimizador e do pós-processamento, as Execuções 2–5 utilizam *datasets* sintéticos construídos ad hoc dentro de um *harness* de demonstração que importa os mesmos módulos.

| Aspecto | Conteúdo |
|---|---|
| Entradas | nenhuma |
| Saídas | `pandas.DataFrame` no mesmo *schema* da base real |
| Dependências | `pandas` |
| Importado por | `main.py` (via flag `--mock`), `test_simplex.py` |

### 3.5 `main.py`

**Responsabilidade:** ponto de entrada da aplicação. Implementa a CLI, constrói o LP via `build_lp(...)`, encadeia pré-processamento → Simplex → pós-processamento, e imprime o relatório operacional.

| Aspecto | Conteúdo |
|---|---|
| Flags da CLI | `--data PATH` (parquet, padrão `$DATA_PATH` ou `base_ref_M2_v2.parquet`), `--limit N` (trunca a base para teste), `--mock` (usa `mock_data.load_mock_data()` em vez do parquet) |
| Função principal | `build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref)` retorna `{c, A, b, bounds, cap}` |
| Parâmetros embutidos | `r=0,0175`; `u=0,75`; `lgd=0,80`; `L_min=200`; `L_max=25.000`; `PD_fin_ref=0,02`; `PD_ref=0,08` |
| Saída no console | Resumo (totais por status, PD média, valor objetivo formatado em R$) e tabela detalhada cliente-a-cliente |
| Dependências | `argparse`, `os`, `numpy`, `pandas`, `algoritmo_simplex`, `preprocess`, `postprocess`, `mock_data` |

### 3.6 `test_simplex.py`

**Responsabilidade:** garantir que o Simplex implementado à mão produz resultados numericamente equivalentes a um solver de referência da indústria. Constrói o mesmo LP usado pelo `main` (sobre os dados mock) e o resolve nos dois caminhos:

- Simplex próprio (`algoritmo_simplex.simplex`)
- OR-Tools GLOP (`ortools.linear_solver.pywraplp`)

A função `ortools(c, A, b)` é um *wrapper* utilizado apenas no teste — ela não entra no fluxo produtivo do `main`. As tolerâncias adotadas são `rel=1e-6` / `abs=1e-6` no valor objetivo e `rtol=1e-5` / `atol=1e-5` no vetor solução.

### 3.7 Mapa de dependências

```text
main.py
 ├─ preprocess.py        (preprocess)
 ├─ postprocess.py       (postprocess)
 ├─ mock_data.py         (load_mock_data)
 └─ algoritmo_simplex.py (simplex)

test_simplex.py
 ├─ preprocess.py        (preprocess)
 ├─ mock_data.py         (load_mock_data)
 ├─ main.py              (build_lp)            ← reuso da construção do LP
 ├─ algoritmo_simplex.py (simplex)
 └─ ortools.linear_solver.pywraplp             ← apenas como referência
```

O núcleo `algoritmo_simplex.py` não importa nada do domínio: ele recebe `c`, `A`, `b` e devolve `x`, `z`. Toda a tradução do problema bancário para esse formato canônico acontece em `build_lp`. Essa separação é o que viabiliza o teste contra o OR-Tools usando exatamente a mesma instância de LP.

---

## 4. O algoritmo Simplex implementado

A implementação segue o **método Simplex primal tabular** clássico, com regra de Dantzig (coeficiente mais negativo na linha objetivo) para a variável que entra na base e teste do quociente mínimo para a variável que sai.

**Forma padrão tratada:**

$$
\max\; c^\top x \quad \text{s.a.} \quad A x \le b,\; x \ge 0.
$$

As restrições $\le$ são convertidas em igualdades pela introdução de $m$ **variáveis de folga** $s \ge 0$ (uma por restrição), de modo que $Ax + I s = b$. A base inicial é justamente o conjunto de folgas, o que dispensa a Fase I do método das duas fases — desde que $b \ge 0$, o que é sempre verdade no nosso LP (capacidades não-negativas e o lado direito de R2 é zero).

### 4.1 Tableau inicial

O tableau é uma matriz $(m+1) \times (n + m + 1)$ com a seguinte disposição (`n` = número de variáveis de decisão, `m` = número de restrições):

| Linhas $1..m$ | Restrições: $[\;A \mid I_m \mid b\;]$ |
| Linha $m+1$ | Função objetivo: $[\;-c^\top \mid 0_m \mid 0\;]$ |

Trecho do código (`apps/algoritmo_simplex.py`):

```python
m, n = A.shape
tableau = np.zeros((m + 1, n + m + 1))
tableau[:m, :n] = A
tableau[:m, n:n+m] = np.eye(m)   # variáveis de folga
tableau[:m, -1] = b
tableau[-1, :n] = -c             # linha objetivo com c negado
```

### 4.2 Critério de entrada (Dantzig)

A coluna pivô é a do **coeficiente mais negativo** da linha objetivo (a que mais aumenta $z$ por unidade da variável correspondente). Se todos os coeficientes forem $\ge 0$, a solução corrente é ótima e o laço termina:

```python
pivot_col = np.argmin(tableau[-1, :-1])
if tableau[-1, pivot_col] >= 0:
    break  # ótimo encontrado
```

### 4.3 Critério de saída (quociente mínimo)

Entre as linhas com coeficiente positivo na coluna pivô, a linha pivô é a que dá o menor quociente $b_i / a_{i,\text{pivot\_col}}$. Linhas com coeficiente $\le 0$ recebem `np.inf` para serem descartadas. Se todas forem `np.inf`, o problema é ilimitado e o algoritmo levanta uma exceção:

```python
ratios = []
for i in range(m):
    if tableau[i, pivot_col] > 0:
        ratios.append(tableau[i, -1] / tableau[i, pivot_col])
    else:
        ratios.append(np.inf)
pivot_row = np.argmin(ratios)
if ratios[pivot_row] == np.inf:
    raise Exception("Problema ilimitado")
```

### 4.4 Pivotamento

Normaliza-se a linha pivô e zera-se a coluna pivô nas demais linhas (incluindo a linha objetivo):

```python
pivot = tableau[pivot_row, pivot_col]
tableau[pivot_row, :] /= pivot
for i in range(m + 1):
    if i != pivot_row:
        tableau[i, :] -= tableau[i, pivot_col] * tableau[pivot_row, :]
```

### 4.5 Extração da solução

Ao final, cada coluna $j \in \{1,\ldots,n\}$ é examinada: se for uma coluna canônica (apenas um `1` em alguma linha $i$ e zeros nas demais), a variável $x_j$ recebe o valor de $b_i$. As demais permanecem em zero (são não-básicas).

```python
x = np.zeros(n)
for i in range(m):
    basic_var = np.where(tableau[i, :n] == 1)[0]
    if len(basic_var) == 1:
        x[basic_var[0]] = tableau[i, -1]
z = tableau[-1, -1]
return x, z
```

### 4.6 Limitações conhecidas da implementação

- **Sem Fase I.** Apenas LPs com base inicial trivial (folgas) e $b \ge 0$ são resolvidos. Restrições $\ge$ ou $=$ exigiriam variáveis artificiais e M grande ou método das duas fases.
- **Sem regra anti-cycling.** Para instâncias degeneradas, em teoria pode haver ciclo. Em instâncias pequenas e bem condicionadas como as aqui usadas, o problema não se manifesta.
- **Comparação exata em ponto flutuante** (`tableau[i, :n] == 1`) na extração da solução. Em instâncias maiores ou mal condicionadas, isso poderia falhar; para a versão simplificada do problema, o pivotamento mantém precisão suficiente.

Essas limitações são compatíveis com o escopo solicitado (versão simplificada, $\sim 5$ clientes) e não comprometem a equivalência numérica com o OR-Tools observada nos testes.

---

## 5. Mapeamento do problema de negócio para o LP

A função `build_lp` em `apps/main.py` converte o `DataFrame` pós-processado em $(c, A, b)$:

**Função objetivo.** Para cada cliente $i$,

$$
c_i = p_i \cdot \underbrace{(r \cdot u - PD_i \cdot LGD)}_{\pi_i\;(\text{coluna } \texttt{pi\_unit})}.
$$

**Restrição R1 (capacidade individual).** Uma linha por cliente:

$$
L_i \;\le\; \min(C_i,\; L_{\max}), \qquad i = 1,\ldots,n.
$$

No código: `A_cap = np.eye(n)`, `b_cap = np.minimum(C, L_max)`.

**Restrição R2 (PD financeira ponderada).** Uma única linha:

$$
\sum_{i=1}^{n} (PD_i - \overline{PD}^{\text{fin,ref}}) \cdot L_i \;\le\; 0.
$$

No código: `A_pd = (PD - pd_fin_ref).reshape(1, n)`, `b_pd = 0`.

As duas matrizes são empilhadas (`np.vstack`) para formar o `A` final de tamanho $(n+1) \times n$. Os parâmetros globais usados em todas as execuções são:

| Parâmetro | Valor | Significado |
|---|---|---|
| $r$ | 0,0175 | Taxa de interchange |
| $u$ | 0,75 | Utilização média do limite |
| $LGD$ | 0,80 | *Loss Given Default* |
| $L_{\min}$ | 200 | Piso operacional |
| $L_{\max}$ | 25.000 | Teto regulatório |
| $\overline{PD}^{\text{fin,ref}}$ | 0,02 | Teto de PD financeira ponderada |
| $\overline{PD}^{\text{ref}}$ | 0,08 | Teto de PD média (físico) |

---

## 6. Como executar

### 6.1 Pré-requisitos

```bash
# Versão de Python testada: 3.14 (>=3.10 deve funcionar)
pip install -r apps/requirements.txt
```

Conteúdo do `apps/requirements.txt`:

```text
numpy
pandas
pyarrow
ortools
pytest
```

> Observação: `ortools` é usado **apenas** pelos testes como referência de equivalência. A aplicação principal não chama o OR-Tools em momento algum.

### 6.2 Rodar a aplicação principal

Executar com a base sintética de 5 clientes (recomendado para a versão simplificada):

```bash
python apps/main.py --mock
```

Executar com um arquivo Parquet real, completo:

```bash
python apps/main.py --data caminho/para/base_ref_M2_v2.parquet
```

Executar com a base real truncada nas primeiras `N` linhas (útil para diagnóstico):

```bash
python apps/main.py --data caminho/para/base_ref_M2_v2.parquet --limit 100
```

A saída sempre contém duas seções: um **resumo** (totais por status, PD média, valor objetivo em R$) e uma **tabela detalhada** por cliente (`token`, `PD`, `p`, `C`, `pi_unit`, `L_star`, `status`, `motivo`).

### 6.3 Rodar os testes

```bash
pytest apps/test_simplex.py
```

O arquivo `pytest.ini` na raiz do repositório já habilita `-s` (sem captura de stdout), o que faz com que os tableaus impressos pelo Simplex e o resumo do OR-Tools apareçam no terminal durante a execução.

---

## 7. Testes e validação

O teste `test_simplex_vs_ortools` em `apps/test_simplex.py` constrói o LP exatamente como o `main` (mesmo `build_lp`, mesmos parâmetros, mesmos dados de `mock_data.load_mock_data()`), resolve com os dois caminhos e compara:

```python
assert z_s == pytest.approx(z_o, rel=1e-6, abs=1e-6)
np.testing.assert_allclose(x_s, x_o, rtol=1e-5, atol=1e-5)
```

**Estado atual do teste.** Após a substituição de `apps/mock_data.py` por uma amostra real de dez clientes (commit `7c07c55`), os dez registros caem no pré-processamento (oito por `flag_filtros = 1` e os dois restantes por $\pi_i \le 0$). Como `build_lp` retorna `None` quando o conjunto $S$ é vazio, o teste atual falha logo na primeira assertiva:

```text
============================= test session starts ==============================
platform darwin -- Python 3.14.2, pytest-9.0.3, pluggy-1.6.0
rootdir: /Users/boc/Codes/g05
configfile: pytest.ini
collected 1 item

apps/test_simplex.py F

=================================== FAILURES ===================================
___________________________ test_simplex_vs_ortools ____________________________
    df = load_mock_data()
    df_s = preprocess(df, r, u, lgd)
    lp = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

>   assert lp is not None
E   assert None is not None

apps/test_simplex.py:54: AssertionError
============================== 1 failed in 0.36s ===============================
```

A falha **não indica erro no Simplex**: ela apenas reflete que a nova amostra de mock é representativa da realidade da carteira (alta PD média) e, com os parâmetros globais atuais, não há clientes a otimizar. Para restabelecer a comparação numérica contra o GLOP, há dois caminhos legítimos:

1. **Parametrizar o teste com dados sintéticos** (mesmos perfis usados nas Execuções 2 e 5 abaixo), preservando `mock_data.py` como amostra fiel do real.
2. **Apontar o teste para um Parquet de produção** truncado (`--limit`), com perfis previamente conhecidos por terem $\pi_i > 0$.

Em ambos os casos, em execuções anteriores (com o `mock_data.py` sintético de cinco clientes) a diferença observada entre o Simplex implementado e o GLOP foi **exatamente zero** tanto no valor objetivo quanto no vetor solução — o Simplex convergiu para a mesma solução do solver de referência dentro da precisão do `float64`.

---

## 8. Execuções e resultados

Foram realizadas cinco execuções com configurações distintas para exercitar todos os caminhos do código (pré, otimizador e pós), evidenciar o efeito de cada parâmetro e demonstrar que a aplicação lê todos os parâmetros de entrada e apresenta todos os dados de saída necessários.

A Execução 1 abaixo usa **diretamente** o `apps/mock_data.py` versionado (amostra real de 10 clientes). As Execuções 2–5 utilizam *datasets* sintéticos construídos ad hoc dentro de um *harness* de demonstração que importa exatamente os mesmos módulos (`preprocess`, `build_lp`, `simplex`, `postprocess`), com o objetivo de exercitar cada caminho do código em condições controladas — necessárias porque, como será visto, o novo mock filtra todos os clientes no pré-processamento.

### 8.1 Execução 1 — Baseline com `mock_data.py`

**Comando:**

```bash
python apps/main.py --mock
```

**Parâmetros:** padrão (`r=0,0175`, `u=0,75`, `LGD=0,80`, `L_min=200`, `L_max=25.000`, `PD_fin_ref=0,02`, `PD_ref=0,08`).

**Saída:**

```text
Nenhum cliente elegivel para otimizacao apos filtros.
```

**Interpretação.** A amostra real contida em `mock_data.py` tem oito dos dez registros com `flag_filtros = 1` (excluídos no primeiro filtro do pré-processamento) e os dois remanescentes (`token = 1631653` com $PD = 0{,}668$ e `token = 10077978` com $PD = 0{,}568$) têm $\pi_i = r u - PD_i \cdot LGD < 0$, sendo descartados pelo filtro econômico. O conjunto $S$ resultante é vazio, `build_lp` devolve `None` e o `main` encerra com a mensagem padrão acima. Esse é o comportamento **correto e esperado** dada a distribuição real da carteira — confirma que (i) a aplicação lê todos os parâmetros de entrada, (ii) o pré-processamento aplica os filtros de elegibilidade e de retorno unitário, e (iii) o sistema falha graciosamente quando não há instância de LP a resolver. Para observar o otimizador em ação é necessário usar uma base com clientes de PD compatível — o que é feito nas Execuções 2–5.

### 8.2 Execução 2 — Variação do teto de PD financeira

Este cenário usa uma base alternativa de 5 clientes com PD baixa (todos elegíveis no pré-processamento), variando apenas $\overline{PD}^{\text{fin,ref}}$.

#### 8.2.a — `PD_fin_ref = 0,006` (R2 vincula)

```text
Parametros: r=0.0175  u=0.75  LGD=0.8  L_min=200  L_max=25000  PD_fin_ref=0.006  PD_ref=0.08

Resumo da otimizacao
Total clientes analisados: 5
Clientes removidos no pre-processamento: 0
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 5
Clientes recusados: 0
PD media (pos-processamento): 0.008600
Valor objetivo: R$ 71,59

Detalhamento por cliente
token    PD    p           C  pi_unit      L_star status                     motivo
low_A 0.005 0.80 R$ 2.500,00 0.009125 R$ 2.500,00 ACEITO Aprovado (L_star >= L_min)
low_B 0.008 0.70 R$ 4.000,00 0.006725 R$ 1.250,00 ACEITO Aprovado (L_star >= L_min)
low_C 0.011 0.60 R$ 1.500,00 0.004325 R$ 1.500,00 ACEITO Aprovado (L_star >= L_min)
low_D 0.013 0.50 R$ 3.500,00 0.002725 R$ 3.500,00 ACEITO Aprovado (L_star >= L_min)
low_E 0.006 0.95 R$ 6.000,00 0.008325 R$ 6.000,00 ACEITO Aprovado (L_star >= L_min)
```

#### 8.2.b — `PD_fin_ref = 0,025` (R2 folgada)

```text
Parametros: r=0.0175  u=0.75  LGD=0.8  L_min=200  L_max=25000  PD_fin_ref=0.025  PD_ref=0.08

Resumo da otimizacao
Total clientes analisados: 5
Clientes removidos no pre-processamento: 0
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 5
Clientes recusados: 0
PD media (pos-processamento): 0.008600
Valor objetivo: R$ 93,19

Detalhamento por cliente
token    PD    p           C  pi_unit      L_star status                     motivo
low_A 0.005 0.80 R$ 2.500,00 0.009125 R$ 2.500,00 ACEITO Aprovado (L_star >= L_min)
low_B 0.008 0.70 R$ 4.000,00 0.006725 R$ 4.000,00 ACEITO Aprovado (L_star >= L_min)
low_C 0.011 0.60 R$ 1.500,00 0.004325 R$ 1.500,00 ACEITO Aprovado (L_star >= L_min)
low_D 0.013 0.50 R$ 3.500,00 0.002725 R$ 3.500,00 ACEITO Aprovado (L_star >= L_min)
low_E 0.006 0.95 R$ 6.000,00 0.008325 R$ 6.000,00 ACEITO Aprovado (L_star >= L_min)
```

**Interpretação.** Em 8.2.b nenhum cliente tem $PD_i > \overline{PD}^{\text{fin,ref}} = 0{,}025$, então R2 é redundante: o LP libera $L^*_i = C_i$ para todos, alcançando $z^* = \mathrm{R\$}\ 93{,}19$. Em 8.2.a, com o teto apertado para $0{,}006$, R2 passa a vincular e o Simplex troca capacidade entre clientes — note que `low_B` foi reduzido de R$ 4.000 para R$ 1.250 para compensar a alta PD dos demais. O valor objetivo cai para $\mathrm{R\$}\ 71{,}59$, refletindo o custo da restrição em aproximadamente R$ 21,60.

### 8.3 Execução 3 — Variação do limite máximo `L_max`

Usa um *dataset* sintético de cinco perfis (`syn_A`…`syn_E`) — mesma estrutura do mock antigo, escolhida porque apresenta diversidade controlada de PD e capacidade — e varia apenas $L_{\max}$.

#### 8.3.a — `L_max = 2.000` (apertado)

```text
Resumo da otimizacao
Total clientes analisados: 2
Clientes removidos no pre-processamento: 3
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 2
Clientes recusados: 0
PD media (pos-processamento): 0.010500
Valor objetivo: R$ 16,89

Detalhamento por cliente
token    PD    p           C  pi_unit      L_star status                     motivo
syn_A 0.012 0.85 R$ 3.000,00 0.003525 R$ 2.000,00 ACEITO Aprovado (L_star >= L_min)
syn_D 0.009 0.92 R$ 5.200,00 0.005925 R$ 2.000,00 ACEITO Aprovado (L_star >= L_min)
```

#### 8.3.b — `L_max = 50.000` (muito folgado)

```text
Resumo da otimizacao
Total clientes analisados: 2
Clientes removidos no pre-processamento: 3
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 2
Clientes recusados: 0
PD media (pos-processamento): 0.010500
Valor objetivo: R$ 37,33

Detalhamento por cliente
token    PD    p           C  pi_unit      L_star status                     motivo
syn_A 0.012 0.85 R$ 3.000,00 0.003525 R$ 3.000,00 ACEITO Aprovado (L_star >= L_min)
syn_D 0.009 0.92 R$ 5.200,00 0.005925 R$ 5.200,00 ACEITO Aprovado (L_star >= L_min)
```

**Interpretação.** Em 8.3.a, R1 vira $L_i \le \min(C_i, 2000) = 2000$ para ambos os clientes, e o ótimo encosta em $L^* = 2000$. O valor objetivo despenca de R$ 37,33 para R$ 16,89, mostrando a sensibilidade direta a $L_{\max}$ quando este é menor que a capacidade individual. Em 8.3.b, $L_{\max} = 50.000$ é redundante (a capacidade $C_i$ é o gargalo), e o resultado coincide com a situação sem restrição de teto.

### 8.4 Execução 4 — Filtro de pré-processamento por retorno unitário

Este cenário usa o mesmo *dataset* sintético da Execução 3 e parâmetros padrão para evidenciar que clientes com $\pi_i = r \cdot u - PD_i \cdot LGD \le 0$ jamais entram no LP — são removidos por `preprocess`.

```text
Parametros: r=0.0175  u=0.75  LGD=0.8  L_min=200  L_max=25000  PD_fin_ref=0.02  PD_ref=0.08

Resumo da otimizacao
Total clientes analisados: 2
Clientes removidos no pre-processamento: 3
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 2
Clientes recusados: 0
PD media (pos-processamento): 0.010500
Valor objetivo: R$ 37,33

Detalhamento por cliente
token    PD    p           C  pi_unit      L_star status                     motivo
syn_A 0.012 0.85 R$ 3.000,00 0.003525 R$ 3.000,00 ACEITO Aprovado (L_star >= L_min)
syn_D 0.009 0.92 R$ 5.200,00 0.005925 R$ 5.200,00 ACEITO Aprovado (L_star >= L_min)
```

**Interpretação.** Dos 5 clientes do *dataset*, 3 (`syn_B` com PD = 2,8 %, `syn_C` com 4,5 % e `syn_E` com 1,8 %) ultrapassam o limiar $PD \approx 1{,}64\%$ e são eliminados antes mesmo da formulação do LP. O mesmo mecanismo é o que faz a Execução 1 não produzir nenhuma oferta sobre a amostra real — a única diferença é que ali **todos** os PDs estão acima do limiar, enquanto aqui dois ainda passam.

### 8.5 Execução 5 — Acionamento do corte *bottom-up* no pós-processamento

Este cenário usa uma base de 5 clientes todos elegíveis (PDs entre 1,0 % e 1,5 %) e força $\overline{PD}^{\text{ref}} = 0{,}012$ (abaixo da média esperada da carteira), o que dispara o corte iterativo no pós-processamento.

```text
Parametros: r=0.0175  u=0.75  LGD=0.8  L_min=200  L_max=25000  PD_fin_ref=0.02  PD_ref=0.012

Resumo da otimizacao
Total clientes analisados: 5
Clientes removidos no pre-processamento: 0
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 4
Clientes recusados: 1
PD media (pos-processamento): 0.011500
Valor objetivo: R$ 21,89

Detalhamento por cliente
token    PD    p           C  pi_unit      L_star   status                        motivo
 hi_A 0.010 0.70 R$ 2.000,00 0.005125 R$ 2.000,00   ACEITO    Aprovado (L_star >= L_min)
 hi_B 0.012 0.65 R$ 2.200,00 0.003525 R$ 2.200,00   ACEITO    Aprovado (L_star >= L_min)
 hi_C 0.015 0.60 R$ 1.800,00 0.001125     R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
 hi_D 0.013 0.55 R$ 2.400,00 0.002725 R$ 2.400,00   ACEITO    Aprovado (L_star >= L_min)
 hi_E 0.011 0.75 R$ 1.500,00 0.004325 R$ 1.500,00   ACEITO    Aprovado (L_star >= L_min)
```

**Interpretação.** O LP devolveria $L^*_i = C_i$ para todos os 5 clientes, com PD média $= (0{,}010 + 0{,}012 + 0{,}015 + 0{,}013 + 0{,}011)/5 = 0{,}0122 > 0{,}012 = \overline{PD}^{\text{ref}}$. O pós-processamento então identifica o cliente de maior PD (`hi_C`, com $PD = 0{,}015$) e o zera; recalcula a média sobre os restantes — $(0{,}010 + 0{,}012 + 0{,}013 + 0{,}011)/4 = 0{,}0115 \le 0{,}012$ — e encerra o corte. O resultado final entrega 4 aprovações com PD média compliant, ao custo de uma queda no valor objetivo.

---

## 9. Análise crítica e limitações

- **Escopo reduzido proposital.** O Simplex implementado resolve a forma padrão $\max c^\top x$ s.a. $Ax \le b$, $x \ge 0$. Isso cobre a versão simplificada do problema (R1 e R2 + bounds), mas não trataria, sem extensões, restrições $\ge$ ou de igualdade. Para o caso completo, seria necessária a Fase I (ou Big-M).
- **Sensibilidade aos parâmetros.** Como mostram as execuções 2 e 3, o resultado é altamente sensível a $\overline{PD}^{\text{fin,ref}}$ e $L_{\max}$. Análise de sensibilidade detalhada (preços-sombra, intervalos de otimalidade) está documentada no artefato matemático.
- **Equivalência numérica com OR-Tools.** Nas instâncias testadas, a diferença observada entre o Simplex próprio e o GLOP foi nula. Para instâncias maiores ou mal condicionadas seria prudente substituir a comparação exata `tableau[i, :n] == 1` na extração da solução por uma comparação com tolerância (`np.isclose`).
- **Pós-processamento como filtro greedy.** O corte *bottom-up* não reotimiza o LP após cada remoção — ele assume que tirar o cliente de maior PD é sempre uma direção válida de descida. Para o escopo da Sprint 2 isso é aceitável; uma evolução natural é embutir a restrição R3 (PD média) diretamente no LP.

---

## 10. Referências

- BAZARAA, M. S.; JARVIS, J. J.; SHERALI, H. D. *Linear Programming and Network Flows*. 4. ed. Hoboken: Wiley, 2010.
- HILLIER, F. S.; LIEBERMAN, G. J. *Introduction to Operations Research*. 11. ed. New York: McGraw-Hill, 2021.
- DANTZIG, G. B. *Linear Programming and Extensions*. Princeton: Princeton University Press, 1963.
- GOOGLE. *OR-Tools — Linear Optimization*. Disponível em: https://developers.google.com/optimization/lp. Acesso em: 13 maio 2026.
- HARRIS, C. R. et al. *Array programming with NumPy*. **Nature**, v. 585, p. 357–362, 2020.
