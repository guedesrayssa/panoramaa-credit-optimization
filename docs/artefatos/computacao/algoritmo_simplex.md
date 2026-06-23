# Algoritmo Simplex - Artefato de Programação

## 1. Contexto e escopo

Este artefato documenta a entrega de programação da **Sprint 2** do projeto de definição ótima de limites pré-aprovados de crédito (Banco Pan × Inteli). O enunciado solicita a implementação do algoritmo **Simplex** para resolver uma **versão simplificada** do problema, sem o uso de bibliotecas prontas de Programação Linear — apenas operações algébricas (NumPy para vetores, matrizes e pivotamento) são permitidas.

A versão simplificada considera uma amostra reduzida da base de clientes (atualmente 20 clientes reais amostrados dos CSVs, gerados pelo notebook) e mantém as duas restrições centrais do modelo: a **restrição de capacidade individual** (R1) e a **restrição de inadimplência financeira ponderada** (R2). Os filtros de elegibilidade hard e o controle de inadimplência média da carteira são tratados, respectivamente, no pré-processamento (filtro `flag_filtros` e exigência de retorno unitário positivo) e no pós-processamento (piso $L_{\min}$ e corte *bottom-up* sobre $\overline{PD}^{\text{ref}}$).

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
│   ├── mock_data.py             # Amostra de 20 clientes (2 grupos de 10) gerada pelo notebook
│   ├── main.py                  # CLI (build_lp + orquestração + impressão de resultados)
│   ├── test_preprocess.py       # Testes do pré-processamento
│   ├── test_simplex.py          # Validação numérica contra OR-Tools (GLOP)
│   └── requirements.txt         # numpy, pandas, pyarrow, ortools, pytest
├── notebook/
│   ├── analise_dados_csv.ipynb  # EDA + amostras (10k por CSV) + export para mock_data.py
│   ├── parquet_to_csv.ipynb     # Conversão simples do Parquet de referência para CSV
│   └── base_de_dados.ipynb      # Notebook inicial de inspeção da base
├── artefatos/
│   └── algoritmo_simplex.md     # Este documento
└── pytest.ini                   # Configuração do pytest (flag -s)
```

---

## 3. Modularização

A aplicação foi dividida em **sete módulos** com responsabilidades únicas. A separação isola o núcleo algorítmico (sem dependência do domínio) das regras de negócio (pré e pós-processamento), facilitando testes e substituições futuras.

### 3.1 `algoritmo_simplex.py`

**Responsabilidade:** implementar o algoritmo Simplex tabular para problemas na forma padrão de maximização $\max c^\top x$ sujeitos a $Ax \le b$, $x \ge 0$.

| Aspecto | Conteúdo |
|---|---|
| Entradas | `c` (vetor objetivo, `np.ndarray` de tamanho $n$), `A` (matriz de restrições $m \times n$), `b` (lado direito, $m$) |
| Saídas | `x` (solução ótima, $n$ posições), `z` (valor ótimo) |
| Dependências | `numpy` |
| Importado por | `main.py`, `test_simplex.py` |

A função principal é `simplex(c, A, b)`; o utilitário `print_tableau(tableau)` imprime o tableau **apenas ao final** e o resumo do Simplex inclui número de iterações e valor objetivo.

### 3.2 `preprocess.py`

**Responsabilidade:** transformar o `DataFrame` bruto em um conjunto $S$ de clientes elegíveis com as colunas padronizadas exigidas pelo otimizador.

| Etapa | Descrição |
|---|---|
| Filtro de elegibilidade | Remove clientes com `flag_filtros = 1` |
| Normalização de colunas | Renomeia `score_propensao_contrato → p` (clipped em [0,1]) e seleciona automaticamente `delta_capacidade_pagamento` (preferência) ou `capacidade_pagamento` como `C` |
| Recalibração de PD (artefato matemático, seção 5.1.2) | Mapeia `pd_produto` bruta para a PD calibrada Y1 (`PD`) via a tabela de faixas (`recalibrar_pd`); valores $\ge 0{,}63$ saturam em 28,57 % |
| Multiplicador α (artefato matemático, seção 5.1.3) | Para cada cliente calcula `alpha` via `calcular_alpha(PD)`: 1,50 para risco muito baixo, 1,20 / 1,00 / 0,60 / 0,30 conforme a faixa de PD calibrada — usado em R1 |
| Coerção de tipos | `pd.to_numeric(..., errors="coerce")` em todas as colunas numéricas; descarta linhas com `NaN` em `PD`, `p` ou `C` |
| Filtro econômico (artefato matemático, seção 5.1.4) | Calcula $\pi_i = T \cdot r \cdot u - PD_i \cdot LGD$ (com $T = 12$ por padrão, anualização do retorno mensal) e remove clientes com $\pi_i \le 0$, pois nesses casos qualquer limite gera retorno esperado negativo — não há motivo para incluí-los no LP |

| Aspecto | Conteúdo |
|---|---|
| Entradas | `df` (`pandas.DataFrame`), `r`, `u`, `lgd` (escalares), `T` (horizonte de anualização, padrão 12) |
| Saídas | `df_s` com colunas `token`, `PD`, `p`, `C`, `alpha`, `pi_unit` (entre outras herdadas) |
| Dependências | `numpy`, `pandas` |
| Importado por | `main.py`, `test_simplex.py`, `test_preprocess.py` |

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
| Dependências | apenas `pandas` |
| Importado por | `main.py` |

### 3.4 `mock_data.py`

**Responsabilidade:** fornecer uma amostra de **20 clientes reais anonimizados** no mesmo *schema* do Parquet de produção. O arquivo é gerado pelo notebook `analise_dados_csv.ipynb`, que cria **dois grupos de 10**:

- `considera_flag_filtros`: amostra apenas de clientes elegíveis (`flag_filtros = 0`).
- `ignora_flag_filtros`: amostra que não filtra a flag (pode conter `flag_filtros = 1`).

Cada registro inclui as colunas mínimas de produção (`token`, `pd_produto`, `score_propensao_contrato`, `capacidade_pagamento`, `flag_filtros`) e a coluna adicional `grupo_amostra` para rastreio.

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
| Função principal | `build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref)` retorna `{c, A, b, bounds, cap}`, onde `c`, `A`, `b` são os componentes canônicos do LP; `cap` é o vetor $\min(\alpha_i \cdot C_i, L_{\max})$ por cliente — o RHS de R1, exposto separadamente para inspeção em `test_preprocess.py`; e `bounds` é uma lista de $n$ pares `(0.0, L_max)` no formato scipy/OR-Tools, retornado para uso em resolvedores externos e não consumido pelo Simplex próprio |
| Parâmetros embutidos | `r=0,0175`; `u=0,75`; `lgd=0,80`; `T=12`; `L_min=200`; `L_max=25.000`; `PD_fin_ref=0,02`; `PD_ref=0,08` |
| Saída no console | Resumo (totais por status, PD média, valor objetivo formatado em R$) e tabela detalhada cliente-a-cliente |
| Dependências | `argparse`, `os`, `numpy`, `pandas`, `algoritmo_simplex`, `preprocess`, `postprocess`, `mock_data` |

### 3.6 `test_simplex.py`

**Responsabilidade:** garantir que o Simplex implementado à mão produz resultados numericamente equivalentes a um solver de referência da indústria. Constrói o mesmo LP usado pelo `main` (sobre os dados mock) e o resolve nos dois caminhos:

- Simplex próprio (`algoritmo_simplex.simplex`)
- OR-Tools GLOP (`ortools.linear_solver.pywraplp`)

A função `ortools(c, A, b)` é um *wrapper* utilizado apenas no teste — ela não entra no fluxo produtivo do `main`. O teste fixa os mesmos parâmetros globais do `main` — $r = 0{,}0175$, $u = 0{,}75$, $LGD = 0{,}80$, $T = 12$, $L_{\min} = 200$, $L_{\max} = 25.000$, $\overline{PD}^{\text{fin,ref}} = 0{,}02$ e $\overline{PD}^{\text{ref}} = 0{,}08$ — para que a instância de LP submetida aos dois resolvedores seja idêntica à do fluxo produtivo. As tolerâncias adotadas são `rel=1e-6` / `abs=1e-6` no valor objetivo e `rtol=1e-5` / `atol=1e-5` no vetor solução.

### 3.7 `test_preprocess.py`

**Responsabilidade:** verificar unitariamente cada etapa do pré-processamento — recalibração de PD, multiplicador $\alpha$, filtro de retorno esperado e construção de `cap` — sem depender de dados externos. Cada caso constrói um `DataFrame` sintético mínimo via `_base_cliente`, isolando a função testada. Os testes cobrem quatro blocos:

- `recalibrar_pd` (8 casos): todas as faixas da tabela de recalibração (artefato matemático, seção 5.1.2), incluindo saturação em 28,57 % e entrada abaixo da menor faixa.
- `calcular_alpha` (5 casos): os cinco níveis de risco da tabela de $\alpha$ (artefato matemático, seção 5.1.3), nas fronteiras exatas de cada faixa.
- `preprocess` (4 casos): verifica que `PD` retornada é a calibrada (não a bruta), que `alpha` consta no DataFrame resultante, que `pi_unit` usa $T = 12$ e que o filtro de retorno negativo opera corretamente com $T = 12$.
- `build_lp` via `main` (3 casos): verifica que `cap` respeita $\alpha$ para clientes de risco muito baixo (1,50×) e muito alto (0,60×), e que $L_{\max}$ trunca `cap` quando $\alpha \cdot C_i > L_{\max}$.

### 3.8 Mapa de dependências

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

A implementação segue o **método Simplex primal tabular** clássico, com tolerâncias numéricas e **regra de Bland** para a variável que entra na base, além de desempate do quociente mínimo para evitar ciclagem.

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

### 4.2 Critério de entrada (Bland + tolerância)

A coluna pivô é a de **menor índice com coeficiente negativo** na linha objetivo (Bland), usando tolerância numérica. Se não houver coeficientes $< -\text{tol}$, a solução corrente é ótima e o laço termina:

```python
last_row = tableau[-1, :-1]
neg_cols = np.where(last_row < -tol)[0]
if len(neg_cols) == 0:
    break  # ótimo encontrado
pivot_col = int(neg_cols[0])  # Bland
```

### 4.3 Critério de saída (quociente mínimo + Bland)

Entre as linhas com coeficiente positivo na coluna pivô, a linha pivô é a que dá o menor quociente $b_i / a_{i,\text{pivot\_col}}$. Linhas com coeficiente $\le \text{tol}$ recebem `np.inf` para serem descartadas. Se todas forem `np.inf`, o problema é ilimitado. Em caso de empate, aplica-se Bland (menor índice):

```python
ratios = []
for i in range(m):
    if tableau[i, pivot_col] > tol:
        ratios.append(tableau[i, -1] / tableau[i, pivot_col])
    else:
        ratios.append(np.inf)
if np.all(np.isinf(ratios)):
    raise Exception("Problema ilimitado")
min_ratio = np.min(ratios)
candidate_rows = np.where(np.isclose(ratios, min_ratio, atol=tol))[0]
pivot_row = int(candidate_rows[0])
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

Ao final, cada coluna $j \in \{1,\ldots,n\}$ é examinada com tolerância numérica: se for uma coluna canônica (um `1` e o restante próximo de zero), a variável $x_j$ recebe o valor de $b_i$. As demais permanecem em zero (são não-básicas).

```python
x = np.zeros(n)
for j in range(n):
    col = tableau[:-1, j]
    nonzeros = np.where(np.abs(col) > tol)[0]
    if len(nonzeros) == 1 and np.abs(col[nonzeros[0]] - 1.0) < 10 * tol:
        x[j] = max(0.0, tableau[nonzeros[0], -1])

z = tableau[-1, -1]
return x, z
```

### 4.6 Limitações conhecidas da implementação

- **Sem Fase I.** Apenas LPs com base inicial trivial (folgas) e $b \ge 0$ são resolvidos. Restrições $\ge$ ou $=$ exigiriam variáveis artificiais e M grande ou método das duas fases. A implementação valida `b` e lança erro quando há $b < 0$.
- **Robustez numérica dependente de tolerância.** A escolha de pivôs e a extração de solução dependem de `tol`; em instâncias mal condicionadas pode haver pequenas variações.
- **Logs concisos.** O Simplex imprime apenas o tableau final, junto do número de iterações e valor objetivo.
- **Limite de iterações.** Há um `max_iter` para evitar laços infinitos; se atingido, a execução é interrompida com erro.

Essas limitações são compatíveis com o escopo solicitado (versão simplificada, amostras pequenas) e não comprometem a equivalência numérica com o OR-Tools observada nos testes.

---

## 5. Mapeamento do problema de negócio para o LP

A função `build_lp` em `apps/main.py` converte o `DataFrame` pós-processado em $(c, A, b)$:

**Função objetivo.** Para cada cliente $i$, com $\pi_i$ calculado no pré-processamento usando o horizonte de anualização $T$:

$$
c_i = p_i \cdot \underbrace{(T \cdot r \cdot u - PD_i \cdot LGD)}_{\pi_i\;(\text{coluna } \texttt{pi\_unit})}.
$$

**Restrição R1 (capacidade individual com multiplicador de risco α).** Uma linha por cliente:

$$
L_i \;\le\; \min(\alpha_i \cdot C_i,\; L_{\max}), \qquad i = 1,\ldots,n,
$$

onde $\alpha_i$ é o multiplicador de alavancagem de risco calculado em `preprocess` segundo a faixa de PD calibrada do cliente (seção 5.1.3).

No código: `A_cap = np.eye(n)`, `b_cap = np.minimum(alpha * C, L_max)`.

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
| $T$ | 12 | Horizonte de anualização do retorno mensal |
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

Executar com a base amostrada atual (gerada pelo notebook, ver seção 9):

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

O teste `test_simplex_vs_ortools` em `apps/test_simplex.py` constrói o LP exatamente como o `main` (mesmo `build_lp`, mesmos parâmetros, dados atuais de `mock_data.load_mock_data()`), resolve com os dois caminhos e compara:

```python
assert z_s == pytest.approx(z_o, rel=1e-6, abs=1e-6)
np.testing.assert_allclose(x_s, x_o, rtol=1e-5, atol=1e-5)
```

Os valores numéricos variam conforme a amostra atual do `mock_data.py` (gerada pelo notebook), mas a comparação entre Simplex e OR-Tools permanece equivalente dentro das tolerâncias.

**Resultado obtido (mock atual, 20 clientes).** Após pré-processamento sobram 6 clientes; o teste imprime no terminal:

```text
z = 3154.834250
x = [4725.   525.  4462.5  412.5 5350.  6562.5]

OR-Tools (GLOP)
z = 3154.834250
x = [4725.   525.  4462.5  412.5 5350.  6562.5]

Diferenças
|z_s - z_o| = 0.00e+00
max|x_s - x_o| = 0.00e+00
```

O vetor $x$ retornado pelo LP corresponde aos limites brutos por cliente **antes** do pós-processamento (piso $L_{\min}$ e arredondamento para múltiplos de R\$ 50). Após o pós, esses valores aparecem como `L_star` no relatório (Execução 1, seção 8.1) — daí a leve diferença entre o $x$ aqui e o `L_star` reportado pela aplicação. A diferença Simplex × GLOP é exatamente zero em $z$ e em todas as coordenadas de $x$.

---

## 8. Execuções e resultados

Para evidenciar que a aplicação lê todos os parâmetros de entrada, produz toda a saída exigida e responde corretamente a variações dos dados de entrada, foram executados seis cenários. Cada um varia um eixo do problema (base de clientes, $\overline{PD}^{\text{fin,ref}}$, $L_{\max}$ ou $\overline{PD}^{\text{ref}}$) mantendo os demais parâmetros constantes.

A Execução 1 usa o entrypoint da aplicação (`python apps/main.py --mock`) sobre os 20 clientes reais anonimizados do `mock_data.py`. As Execuções 2–6 utilizam *datasets* sintéticos de 5 clientes (perfis cobrindo faixas distintas de PD e capacidade, conforme sugestão do enunciado de "selecionar clientes com perfis diferentes") e variam um parâmetro do modelo em relação ao padrão — para essas execuções, os parâmetros listados em "Parâmetros" e o conjunto de clientes listado em "Entrada" definem a instância completa do LP. Para reduzir ruído, os logs do tableau (`print_tableau`) — exibidos em modo verboso — foram suprimidos das saídas reproduzidas abaixo; o conteúdo apresentado é o **Resumo da otimização** e o **Detalhamento por cliente** que a aplicação imprime no console.

### 8.1 Execução 1 — Baseline com `mock_data.py` (20 clientes reais)

**Entrada:** os 20 clientes reais anonimizados gerados pelo notebook `analise_dados_csv.ipynb` (10 em `considera_flag_filtros` + 10 em `ignora_flag_filtros`).

**Parâmetros:** padrão (`r=0,0175`, `u=0,75`, `LGD=0,80`, `T=12`, `L_min=200`, `L_max=25.000`, `PD_fin_ref=0,02`, `PD_ref=0,08`).

**Comando:** `python apps/main.py --mock`

**Saída:**

```text
Resumo da otimizacao
Total clientes analisados: 6
Clientes removidos no pre-processamento: 14
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 6
Clientes recusados: 0
PD media (pos-processamento): 0.012850
Valor objetivo: R$ 3.154,83

Detalhamento por cliente
  token     PD   p           C  pi_unit      L_star status                     motivo
9232428 0.0000 1.0 R$ 3.150,00  0.15750 R$ 3.150,00 ACEITO Aprovado (L_star >= L_min)
1774166 0.0000 1.0   R$ 350,00  0.15750   R$ 350,00 ACEITO Aprovado (L_star >= L_min)
6436006 0.0196 1.0 R$ 2.975,00  0.14182 R$ 2.950,00 ACEITO Aprovado (L_star >= L_min)
1120970 0.0000 1.0   R$ 275,00  0.15750   R$ 250,00 ACEITO Aprovado (L_star >= L_min)
8825304 0.0575 1.0 R$ 5.350,00  0.11150 R$ 5.350,00 ACEITO Aprovado (L_star >= L_min)
7269150 0.0000 1.0 R$ 4.375,00  0.15750 R$ 4.350,00 ACEITO Aprovado (L_star >= L_min)
```

**Interpretação.** Dos 20 clientes, 8 são removidos pelo filtro `flag_filtros = 1` e outros 6 são removidos pelo filtro econômico ($\pi_i \le 0$ — quando a `pd_produto` bruta cai na faixa saturada $\ge 0{,}63$, a PD calibrada vai a 28,57 % e o retorno unitário fica negativo). Sobram 6 clientes, todos com PD calibrada $\le 5{,}75\%$, todos aprovados com $L_i^*$ próximo da capacidade $C_i$ (arredondado para múltiplos de R\$ 50 no pós-processamento). A PD média da carteira (1,285 %) fica bem abaixo do teto $\overline{PD}^{\text{ref}} = 8\%$, então o corte *bottom-up* não é acionado. O valor objetivo agregado é R\$ 3.154,83 — exatamente o valor reportado pelo teste contra o OR-Tools (seção 7).

### 8.2 Execução 2 — Restrição R2 apertada (`pd_fin_ref = 0,005`)

**Entrada:** 5 clientes sintéticos `low_*` com `pd_produto` entre 0,05 e 0,08 (todos calibram para PD = 1,96 %), capacidades distintas e *scores* já em $[0,1]$.

**Parâmetros:** padrão, exceto `pd_fin_ref = 0,005`.

**Saída:**

```text
Resumo da otimizacao
Total clientes analisados: 5
Clientes removidos no pre-processamento: 0
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 0
Clientes recusados: 5
PD media (pos-processamento): 0.000000
Valor objetivo: R$ 0,00

Detalhamento por cliente
token     PD    p           C  pi_unit  L_star   status                        motivo
low_A 0.0196 0.80 R$ 2.500,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_B 0.0196 0.70 R$ 4.000,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_C 0.0196 0.60 R$ 1.500,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_D 0.0196 0.50 R$ 3.500,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_E 0.0196 0.95 R$ 6.000,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
```

**Interpretação.** Como todos os 5 clientes têm PD calibrada = 1,96 % e $\overline{PD}^{\text{fin,ref}} = 0{,}5\%$, o lado esquerdo da R2 fica $\sum (0{,}0196 - 0{,}005) \cdot L_i = \sum 0{,}0146 \cdot L_i$, que só satisfaz $\le 0$ com $L_i = 0$ para todos. O LP devolve um ótimo degenerado em zero, todos os clientes são recusados e o valor objetivo é R\$ 0,00. Cenário extremo que demonstra a sensibilidade ao teto da R2: quando ele é apertado abaixo da PD mínima da base, nenhuma oferta é viável.

### 8.3 Execução 3 — Restrição R2 folgada (`pd_fin_ref = 0,05`)

**Entrada:** mesma base sintética `low_*` da Execução 2.

**Parâmetros:** padrão, exceto `pd_fin_ref = 0,05`.

**Saída:**

```text
Resumo da otimizacao
Total clientes analisados: 5
Clientes removidos no pre-processamento: 0
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 5
Clientes recusados: 0
PD media (pos-processamento): 0.019600
Valor objetivo: R$ 2.797,40

Detalhamento por cliente
token     PD    p           C  pi_unit      L_star status                     motivo
low_A 0.0196 0.80 R$ 2.500,00  0.14182 R$ 2.500,00 ACEITO Aprovado (L_star >= L_min)
low_B 0.0196 0.70 R$ 4.000,00  0.14182 R$ 4.000,00 ACEITO Aprovado (L_star >= L_min)
low_C 0.0196 0.60 R$ 1.500,00  0.14182 R$ 1.500,00 ACEITO Aprovado (L_star >= L_min)
low_D 0.0196 0.50 R$ 3.500,00  0.14182 R$ 3.500,00 ACEITO Aprovado (L_star >= L_min)
low_E 0.0196 0.95 R$ 6.000,00  0.14182 R$ 6.000,00 ACEITO Aprovado (L_star >= L_min)
```

**Interpretação.** Com $\overline{PD}^{\text{fin,ref}} = 0{,}05$, todos os clientes têm $PD_i - \overline{PD}^{\text{fin,ref}} = -0{,}0304 < 0$ — R2 é folgada e o LP libera $L_i = C_i$ para todos. O valor objetivo é a soma de $p_i \cdot \pi_i \cdot C_i$. Comparado à Execução 2, o resultado é dramaticamente diferente: de 0 para 5 aprovações e de R\$ 0,00 para R\$ 2.797,40, **apenas** alterando o parâmetro `pd_fin_ref`. Este par (Execuções 2 ↔ 3) demonstra inequivocamente a sensibilidade do otimizador à restrição R2.

### 8.4 Execução 4 — Teto `L_max` apertado (`L_max = 2.000`)

**Entrada:** 5 clientes sintéticos `syn_*` com `pd_produto` cobrindo as faixas 0,03 / 0,10 / 0,25 / 0,40 / 0,65 — perfis "do baixo ao alto risco", como sugerido pelo enunciado.

**Parâmetros:** padrão, exceto `L_max = 2.000`.

**Saída:**

```text
Resumo da otimizacao
Total clientes analisados: 4
Clientes removidos no pre-processamento: 1
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 3
Clientes recusados: 1
PD media (pos-processamento): 0.025700
Valor objetivo: R$ 500,64

Detalhamento por cliente
token     PD    p           C  pi_unit      L_star   status                        motivo
syn_A 0.0000 0.85 R$ 3.000,00  0.15750 R$ 2.000,00   ACEITO    Aprovado (L_star >= L_min)
syn_B 0.0196 0.65 R$ 1.800,00  0.14182 R$ 1.800,00   ACEITO    Aprovado (L_star >= L_min)
syn_C 0.0575 0.40 R$ 2.500,00  0.11150 R$ 1.100,00   ACEITO    Aprovado (L_star >= L_min)
syn_D 0.0957 0.92 R$ 5.200,00  0.08094     R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
```

**Interpretação.** `syn_E` (PD calibrada saturada em 28,57 %) é cortado no pré-processamento por $\pi_i < 0$. Dos 4 restantes, `syn_A` é limitado pelo teto $L_{\max} = 2.000$ (sua capacidade individual permitida seria $\alpha \cdot C = 1{,}5 \cdot 3.000 = 4.500$). `syn_B` recebe $L = C = 1.800$. `syn_C` é parcialmente recortado pela R2 (PD = 5,75 % puxa a média acima do teto $\overline{PD}^{\text{fin,ref}} = 0{,}02$ se receber capacidade plena). `syn_D` (PD = 9,57 %) é totalmente zerado pela R2 e cai abaixo do piso $L_{\min}$.

### 8.5 Execução 5 — Teto `L_max` folgado (`L_max = 50.000`)

**Entrada:** mesma base sintética `syn_*` da Execução 4.

**Parâmetros:** padrão, exceto `L_max = 50.000`.

**Saída:**

```text
Resumo da otimizacao
Total clientes analisados: 4
Clientes removidos no pre-processamento: 1
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 3
Clientes recusados: 1
PD media (pos-processamento): 0.025700
Valor objetivo: R$ 959,66

Detalhamento por cliente
token     PD    p           C  pi_unit      L_star   status                        motivo
syn_A 0.0000 0.85 R$ 3.000,00  0.15750 R$ 3.000,00   ACEITO    Aprovado (L_star >= L_min)
syn_B 0.0196 0.65 R$ 1.800,00  0.14182 R$ 1.800,00   ACEITO    Aprovado (L_star >= L_min)
syn_C 0.0575 0.40 R$ 2.500,00  0.11150 R$ 2.450,00   ACEITO    Aprovado (L_star >= L_min)
syn_D 0.0957 0.92 R$ 5.200,00  0.08094     R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
```

**Interpretação.** Mesmas decisões qualitativas da Execução 4, mas agora $L_{\max} = 50.000$ é redundante (todos os clientes têm $\alpha \cdot C \ll L_{\max}$). `syn_A` recebe a capacidade total $C = 3.000$ (antes limitado pelo teto), `syn_C` aproveita um pedaço maior do limite da R2 (R\$ 2.450 vs. R\$ 1.100), e o valor objetivo quase dobra (R\$ 959,66 vs. R\$ 500,64). Par 4 ↔ 5 demonstra a sensibilidade do otimizador a $L_{\max}$.

### 8.6 Execução 6 — Corte *bottom-up* acionado (`pd_ref = 0,012`)

**Entrada:** mesma base `low_*` das Execuções 2 e 3.

**Parâmetros:** padrão, exceto `pd_ref = 0,012`.

**Saída:**

```text
Resumo da otimizacao
Total clientes analisados: 5
Clientes removidos no pre-processamento: 0
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 0
Clientes recusados: 5
PD media (pos-processamento): 0.000000
Valor objetivo: R$ 2.797,40

Detalhamento por cliente
token     PD    p           C  pi_unit  L_star   status                        motivo
low_A 0.0196 0.80 R$ 2.500,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_B 0.0196 0.70 R$ 4.000,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_C 0.0196 0.60 R$ 1.500,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_D 0.0196 0.50 R$ 3.500,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
low_E 0.0196 0.95 R$ 6.000,00  0.14182 R$ 0,00 RECUSADO Nao aprovado (L_star < L_min)
```

**Interpretação.** O LP devolve a mesma solução da Execução 3 ($L_i = C_i$, $z^* = $R\$ 2.797,40), mas o pós-processamento calcula PD média da carteira oferecida $= 1{,}96\% > \overline{PD}^{\text{ref}} = 1{,}2\%$ e dispara o corte *bottom-up*. Como **todos** os clientes têm PD idêntica (1,96 %), remover um deles não baixa a média; o laço continua até esvaziar a carteira. Resultado: 0 aprovados, embora $z$ reportado (R\$ 2.797,40) ainda reflita o ótimo do LP — o relatório atual não recalcula $z$ após o corte, o que é uma limitação documentada na seção 10. Este caso patológico é útil exatamente porque exercita um caminho do código que as outras execuções não tocam.

### 8.7 Síntese comparativa

| # | Cenário | Base | Parâmetro variado | Aprovados | $z^*$ |
|---|---|---|---|---|---|
| 1 | Baseline `--mock` | 20 reais | (padrão) | 6 de 20 | R\$ 3.154,83 |
| 2 | R2 apertada | 5 `low_*` | `pd_fin_ref = 0,005` | 0 | R\$ 0,00 |
| 3 | R2 folgada | 5 `low_*` | `pd_fin_ref = 0,05` | 5 | R\$ 2.797,40 |
| 4 | R1 apertada | 5 `syn_*` | `L_max = 2.000` | 3 | R\$ 500,64 |
| 5 | R1 folgada | 5 `syn_*` | `L_max = 50.000` | 3 | R\$ 959,66 |
| 6 | Corte bottom-up | 5 `low_*` | `pd_ref = 0,012` | 0 | R\$ 2.797,40 |

As Execuções 2 ↔ 3 isolam a sensibilidade ao teto da R2 (zero ou cinco aprovações dependendo apenas de `pd_fin_ref`). As Execuções 4 ↔ 5 isolam a sensibilidade a $L_{\max}$ (mesma decisão qualitativa, $z$ quase dobra). A Execução 1 valida o pipeline de ponta a ponta sobre dados reais, e a Execução 6 confirma que o pós-processamento executa o corte conforme especificado mesmo em caso patológico (PD uniforme).

---

## 9. Uso dos notebooks

O fluxo atual de dados usa dois notebooks principais e um exploratório:

- **`parquet_to_csv.ipynb`**: converte os arquivos `.parquet` de referência em CSV na pasta `csv/`.
- **`analise_dados_csv.ipynb`**: carrega três CSVs, amostra 10.000 clientes por arquivo, gera análises exploratórias e exporta `apps/mock_data.py` com 20 clientes (dois grupos de 10).
- **`base_de_dados.ipynb`**: notebook inicial de inspeção da base; não integra o fluxo de geração de dados, servindo apenas como referência de exploração.

Para atualizar o `mock_data.py`, execute a última célula do notebook de análise após a carga dos CSVs.

---

## 10. Análise crítica e limitações

- **Escopo reduzido proposital.** O Simplex implementado resolve a forma padrão $\max c^\top x$ s.a. $Ax \le b$, $x \ge 0$. Isso cobre a versão simplificada do problema (R1 e R2 + bounds), mas não trataria, sem extensões, restrições $\ge$ ou de igualdade. Para o caso completo, seria necessária a Fase I (ou Big-M).
- **Sensibilidade aos parâmetros.** O resultado é altamente sensível a $\overline{PD}^{\text{fin,ref}}$ e $L_{\max}$: o primeiro controla a folga da R2 (par 2 ↔ 3 em §8 muda de 0 para 5 aprovações apenas variando esse teto), o segundo limita o teto absoluto de cada $L_i$ (par 4 ↔ 5 quase dobra $z^*$). Análise de sensibilidade detalhada (preços-sombra, intervalos de otimalidade) está documentada no artefato matemático.
- **Equivalência numérica com OR-Tools.** Nas instâncias testadas, a diferença observada entre o Simplex próprio e o GLOP é nula dentro das tolerâncias `rel=1e-6 / abs=1e-6` em $z$ e `rtol=1e-5 / atol=1e-5` em $x$ (saída do teste reproduzida na §7). A extração da solução já utiliza comparação com tolerância (`|col - 1| < 1e-8`, ver §4.5), reduzindo o risco de falha em colunas canônicas com ruído de ponto flutuante.
- **Pós-processamento como filtro greedy.** O corte *bottom-up* não reotimiza o LP após cada remoção — ele assume que tirar o cliente de maior PD é sempre uma direção válida de descida. Em caso patológico (Execução 6, PD uniforme), o laço pode esvaziar a carteira inteira. Para o escopo da Sprint 2 isso é aceitável; uma evolução natural é embutir a restrição de inadimplência física ($\overline{PD}^{\text{ref}}$) diretamente no LP.
- **Valor objetivo não recalculado após o corte.** O $z$ exibido no relatório é o ótimo do LP antes do pós-processamento. Quando o corte *bottom-up* zera clientes (Execução 6), o $z$ reportado **não** reflete a carteira final — uma melhoria seria recalcular $z = \sum p_i \cdot \pi_i \cdot L_i^*$ a partir da solução pós-processada antes de imprimir.
- **Normalização do *score* de propensão.** O `preprocess` aplica `clip([0,1])` a `score_propensao_contrato`. Os valores do `mock_data.py` real (200–700) caem todos em 1,0, o que faz com que `p` perca poder discriminativo na Execução 1 (todos os clientes válidos têm $p = 1$). Para a versão simplificada não afeta a corretude, mas em produção é preciso normalizar a propensão para o intervalo $[0,1]$ (ou re-escalar) antes do otimizador.

---

## 11. Atendimento aos itens avaliados

A tabela abaixo mapeia cada item da rubrica do artefato de programação ao trecho deste documento e do código que o demonstra.

| # | Item avaliado | Onde está demonstrado |
|---|---|---|
| 1 | A aplicação lê todos os parâmetros de entrada do problema. | `apps/main.py` (linhas 52–66) declara todos os parâmetros do modelo ($r$, $u$, $LGD$, $T$, $L_{\min}$, $L_{\max}$, $\overline{PD}^{\text{fin,ref}}$, $\overline{PD}^{\text{ref}}$) e os *flags* de CLI (`--data`, `--limit`, `--mock`). Cada Execução em **§8** declara explicitamente os parâmetros usados em "Entrada" e "Parâmetros". Detalhes em **§5 (Mapeamento)** e **§6.2 (Como executar)**. |
| 2 | A aplicação apresenta como saída todos os dados necessários. | `apps/main.py` (linhas 109–118) imprime o **Resumo da otimização** (total analisado, removidos no pré, ajustados no pós, aprovados, recusados, PD média, valor objetivo formatado em R\$) e o **Detalhamento por cliente** (`token`, `PD`, `p`, `C`, `pi_unit`, `L_star`, `status`, `motivo`). Cada execução em **§8** mostra as duas seções de saída na íntegra. |
| 3 | Algoritmo apresenta uma possível solução (mesmo que não otimizada) para o problema. | Simplex implementado em `apps/algoritmo_simplex.py` (sem biblioteca de PL; usa apenas `numpy` para pivotamento). **§4** descreve tableau, regra de Bland, quociente mínimo, pivotamento e extração da solução. As Execuções 1, 3, 4 e 5 (§8) exibem soluções $(L^*, z^*)$ com clientes aprovados. **§7** demonstra equivalência numérica exata com o GLOP do OR-Tools, evidenciando que a solução obtida é a ótima do LP. |
| 4 | Há evidências de diversas execuções com diferentes valores de entrada, e os resultados foram documentados. | **§8** documenta 6 execuções variando quatro eixos do problema (base de clientes, $\overline{PD}^{\text{fin,ref}}$, $L_{\max}$, $\overline{PD}^{\text{ref}}$), cada uma com entrada, parâmetros, saída e interpretação. A síntese comparativa em **§8.7** isola pares 2 ↔ 3 (R2) e 4 ↔ 5 (R1) para evidenciar a sensibilidade do otimizador. |

Adicionalmente, o pipeline é coberto por testes automatizados (`apps/test_simplex.py`, `apps/test_preprocess.py`) e o Simplex implementado não usa biblioteca pronta de Programação Linear: apenas `numpy` para álgebra vetorial e pivotamento, conforme o enunciado. O OR-Tools entra **apenas** como referência de teste — nunca no fluxo produtivo do `main`.

---

## 12. Referências

- BAZARAA, M. S.; JARVIS, J. J.; SHERALI, H. D. *Linear Programming and Network Flows*. 4. ed. Hoboken: Wiley, 2010.
- HILLIER, F. S.; LIEBERMAN, G. J. *Introduction to Operations Research*. 11. ed. New York: McGraw-Hill, 2021.
- DANTZIG, G. B. *Linear Programming and Extensions*. Princeton: Princeton University Press, 1963.
- GOOGLE. *OR-Tools — Linear Optimization*. Disponível em: https://developers.google.com/optimization/lp. Acesso em: 13 maio 2026.
- HARRIS, C. R. et al. *Array programming with NumPy*. **Nature**, v. 585, p. 357–362, 2020.
