# Bounded Variable Simplex — documentação técnica

## Contexto

O pipeline de otimização de limite de crédito resolve um LP com uma variável por
cliente (o limite ótimo L_i*). Com o crescimento da base analisada para 200 mil
clientes ou mais, o solver passou a falhar por esgotamento de memória antes de
iniciar o simplex.
Este documento descreve o problema identificado, a solução adotada e o plano de
implementação das mudanças.

Histórico de validação:

| Escala | Resultado |
|---|---|
| 100.000 clientes | ✓ Validado |
| 500.000 clientes | ✗ Interrompido — limite de iteracoes insuficiente (ajustado, ver seção 3) |

---

## 1. Raiz do problema de memória

No `lp_builder.py`, os limites individuais `L_i ≤ cap_i` eram expressos como
linhas explícitas na matriz de restrições:

```python
A_cap = np.eye(n)              # n × n densa — O(n²)
A     = np.vstack([A_cap, A_pd])   # (n+1) × n
```

Isso transformava um problema com **uma restrição real** (PD da carteira) em um
problema com **n + 1 restrições**, forçando o tableau a crescer com `O(n²)`.
Para `n = 200k` a alocação de `np.eye(n)` exige ~320 GB antes de qualquer
pivotamento.

Resultando na seguinte projeção de memória apenas para o tableau:
 
| Clientes (n) | Memória (np.eye) |
|---|---|
| 10.000 | ~800 MB |
| 30.000 | ~7,2 GB |
| 80.000 | ~51 GB |
| 200.000 | ~320 GB |
 
Em testes internos, ~80 mil clientes já esgotavam os ~48 GiB disponíveis apenas
com a alocação da identidade, antes de qualquer pivotamento.

A causa não era o algoritmo de pivotamento em si, mas a formulação do LP. A
solução correta é remover as linhas de bound da matriz e comunicá-los ao solver
como um parâmetro separado — que é exatamente o que o bounded variable simplex
faz nativamente.

Adicionalmente, o campo `bounds` já era calculado e retornado pelo `build_lp`,
mas com um **bug**: usava `l_max` global em vez do cap individualizado por
cliente (`min(alpha_i × C_i, l_max)`). O campo era ignorado pelo solver.

---

## 2. Solução:Bounded variable simplex

### 2.1 Estados das variáveis

Em cada iteração, toda variável `x_j` encontra-se em um de três estados:

| Estado | Sigla | Valor no problema |
|---|---|---|
| Não-básica no limite inferior | NBL | `x_j = 0` |
| Não-básica no limite superior | NBU | `x_j = u_j` |
| Básica | B | `0 ≤ x_j ≤ u_j` (valor livre) |

O tableau representa apenas as variáveis básicas e os coeficientes das não-básicas.
Variáveis NBU não ocupam linhas adicionais — sua contribuição é absorvida no RHS.

### 2.2 Operação de flip

Quando o ratio test indica que a variável entrante atingiria `u_j` antes de
qualquer básica sair, realiza-se um **bound flip**: substituição `x_j = u_j - y_j`
onde `y_j ≥ 0` parte de zero. A variável não entra na base — ela vai de NBL
para NBU (ou vice-versa) sem pivotamento.

No tableau, o flip é atômico:

```python
tableau[:, -1] -= u_j * tableau[:, j]   # absorve u_j no RHS e no objetivo
tableau[:, j]  *= -1                     # nega a coluna (y_j = u_j - x_j)
at_upper[j]     = not at_upper[j]        # registra orientacao atual da variavel
```

O array `at_upper[j]` acompanha se a variável `j` está com orientação flipada.
Na extração final: `x_j = u_j - tableau_val` se `at_upper[j]`, senão `x_j = tableau_val`.

### 2.3 Ratio test estendido

O ratio test padrão mede apenas a distância das variáveis básicas ao lower bound.
Com bounds, inclui-se também a distância da variável **entrante** ao seu upper:

```
ratios_basic = RHS[i] / col[i]   para col[i] > tol
bound_ratio  = upper[entering]

min_ratio = min( min(ratios_basic), bound_ratio )
```

Decisão:
- `bound_ratio ≤ min(ratios_basic)` → flip (sem mudança de base)
- caso contrário → pivotamento normal, linha pivô = `argmin(ratios_basic)`

### 2.4 Inicialização esperta

Antes do laço principal, variáveis que satisfazem simultaneamente:
- `c_j > 0` (aumentar a variável melhora o objetivo)
- `A[:, j] ≤ 0` (aumentar a variável não agrava nenhuma restrição)

são flipadas imediatamente para o upper bound, sem custo de iteração.

Para o LP de crédito, isso captura todos os clientes com `PD_i ≤ pd_fin_ref`:
eles ajudam ou são neutros para a restrição de PD e devem receber o limite
máximo. Após a inicialização, o laço principal aloca apenas o "orçamento de PD"
restante entre os clientes com `PD_i > pd_fin_ref`.

```python
if bounds is not None:
    for j in range(n):
        if not np.isfinite(upper[j]) or upper[j] <= tol:
            continue
        if tableau[-1, j] >= -tol:      # c_j <= 0: nao vale maximizar
            continue
        if np.any(A[:, j] > tol):       # alguma restricao limita: pula
            continue
        tableau[:, -1] -= upper[j] * tableau[:, j]
        tableau[:,  j] *= -1
        at_upper[j] = True
```

### 2.5 Impacto na memória

Com a identidade removida, `m = 1` (apenas a restrição de PD). O tableau tem
dimensão `(m + 1) × (n + m + 1) = 2 × (n + 2)`:

| Formulação | Linhas do tableau | Memória (n = 500k, float64) |
|---|---|---|
| Original com `np.eye(n)` | n + 1 ≈ 500.001 | ~2 TB |
| Bounded simplex | 2 | ~8 MB |

---

## 3. Limite de iterações — diagnóstico e correção

### 3.1 Diagnóstico

Ao rodar com 500.000 clientes, o simplex lançava:

```
RuntimeError: Numero maximo de iteracoes atingido (possivel ciclagem)
```

A mensagem induz a erro: **não era ciclagem**. Com `m = 1` e regra de Bland,
ciclagem é matematicamente improvável nessa estrutura — a base tem tamanho 1
e os coeficientes do ratio test são sempre positivos após a inicialização.

A causa real: o `max_iter=10_000` foi herdado do simplex original, calibrado
para datasets pequenos (testes, mock). No bounded simplex, **cada bound flip
conta como uma iteração**. Com 500k clientes:

- Inicialização esperta: O(n) flips fora do laço (não contam para `max_iter`)
- Laço principal: ~O(k) iterações, onde k = clientes com `PD > pd_fin_ref`

Se k = 300k, o laço precisa de ~300k iterações. O limite de 10k interrompe o
algoritmo em ~3% do caminho.

### 3.2 Correção

O `max_iter` é calculado em `cli.py` **com base no tamanho de `df_s`** —
o dataframe após o pré-processamento, que representa o LP real a ser resolvido.
Usar `df_s` (e não `df` bruto) garante que o limite reflita exatamente o número
de variáveis no tableau, desconsiderando clientes já removidos pelo preprocess.

```python
df_s = preprocess(df, r, u, lgd, T)
lp   = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

max_iter = len(df_s) * 3   # escala com o LP real, nao com a entrada bruta
x, z = s.simplex(lp["c"], lp["A"], lp["b"], bounds=lp["bounds"], max_iter=max_iter)
```

O fator `× 3` cobre: 1 iteração por flip esperado + 2× de margem para
iterações degeneradas, que ocorrem naturalmente quando `b_pd = 0` (ver seção 6).

| n (df_s) | max_iter efetivo |
|---|---|
| 10.000 | 30.000 |
| 100.000 | 300.000 |
| 500.000 | 1.500.000 |

O limite só é atingido em caso de ciclagem real. Com a regra de Bland e `m = 1`,
isso não ocorreu em nenhum teste.

---

## 4. Output para CSV

### 4.1 Problema

Com 100k+ clientes, o bloco `print(view[cols].to_string(index=False))` em
`main.py` despeja centenas de milhares de linhas no terminal — inutilizável e
lento por causa do buffer de I/O do Python.

### 4.2 Solução

O detalhamento por cliente é exportado para CSV via argumento `--output`.
O terminal exibe apenas os KPIs agregados.

Argumento adicionado ao parser em `cli.py`:

```python
parser.add_argument(
    "--output",
    default="resultados_otimizacao.csv",
    help="Caminho do CSV com detalhamento por cliente",
)
```

Substituição do bloco de print:

```python
# Antes
print("\nDetalhamento por cliente")
print(view[cols].to_string(index=False))

# Depois
view[cols].to_csv(args.output, index=False)
print(f"\nDetalhamento por cliente exportado para: {args.output}  ({len(out)} linhas)")
```

Saída no terminal com 500k clientes:

```
Resumo da otimizacao
Total clientes analisados:               500000
Clientes removidos no pre-processamento: 12430
Clientes ajustados no pos-processamento: 847
Clientes aprovados:                      421183
Clientes recusados:                      66387
PD media (pos-processamento):            0.031204
Valor objetivo:                          R$ 4.821.903,47

Detalhamento por cliente exportado para: resultados_otimizacao.csv  (500000 linhas)
```

O arquivo `gerar_csv_resultados.py` torna-se redundante com essa mudança, sendo assim ele foi removido.

---

## 5. Controle do filtro por flag no preprocess

### 5.1 Problema observado

Durante os testes com bases maiores, foi observado que o filtro de elegibilidade
por `flag_filtros` removia um volume elevado de clientes. Isso dificultava a
comparacao entre execucoes com e sem esse criterio.

### 5.2 Solucao adotada

O filtro por flag passou a ser opcional via CLI. Por padrao, o preprocess
nao aplica o filtro; ao habilitar a flag, a limpeza por `flag_filtros=1`
e executada normalmente.

Argumento adicionado:

```python
parser.add_argument(
    "--flag_enabled",
    action="store_true",
    help="Aplica o filtro de flag_filtros no preprocessamento",
)
```

Uso:

```bash
python -m algoritmo --data caminho/para/base_ref_M2_v2.parquet --flag_enabled
```

### 5.3 Evidencia de execucao (com e sem flag)

Execucao com filtro habilitado:

```text
$ python -m algoritmo --data base_ref_M2_v2.parquet --limit 500000 --output resultado_500k.csv --flag_enabled

Resumo da otimizacao
Filtro flag_filtros aplicado: True
Total clientes analisados: 88472
Clientes removidos no pre-processamento: 411528
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 39241
Clientes recusados: 49231
PD media (pos-processamento): 0.014459
Valor objetivo: R$ 10.881.977,11

Detalhamento por cliente exportado para: resultado_500k.csv  (88472 linhas)
```

Execucao sem filtro:

```text
$ python -m algoritmo --data base_ref_M2_v2.parquet --limit 500000 --output resultado_500k_no_flag.csv

Resumo da otimizacao
Filtro flag_filtros aplicado: False
Total clientes analisados: 157583
Clientes removidos no pre-processamento: 342417
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados: 71549
Clientes recusados: 86034
PD media (pos-processamento): 0.022187
Valor objetivo: R$ 14.904.831,76

Detalhamento por cliente exportado para: resultado_500k_no_flag.csv  (157583 linhas)
```

Os resultados confirmam o impacto direto do filtro: ao habilitar `flag_filtros`,
o volume de clientes elegiveis cai de forma significativa, reduzindo o total
otimizado e o valor objetivo. Sem o filtro, a base cresce e o lucro esperado
aumenta, mas a PD media da carteira tambem sobe, evidenciando o trade-off entre
escala e risco.

---

## 6. Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `algoritmo_simplex.py` | Parâmetro `bounds`, `at_upper`, flip, ratio test estendido, extração |
| `lp_builder.py` | Remove `np.eye(n)`, corrige bounds para cap por cliente (bug fix) |
| `cli.py` / `__main__.py` | Substitui `main.py` (deletado). `max_iter` escalado por `len(df_s)`; `--output` para CSV; passa `bounds`; `--flag_enabled`; `--solver` |
| `preprocess.py` | Filtro por `flag_filtros` tornou-se opcional |
| `postprocess.py` | Recalcula z com L_star ajustado |
| `requirements.txt` | Sem alteração |
| `gerar_csv_resultados.py` | Removido (funcionalidade absorvida por `cli.py --output`) |

---

## 6.1 Compatibilidade retroativa

O parâmetro `bounds` é keyword-only com default `None`. Chamadas existentes
`simplex(c, A, b)` mantêm comportamento idêntico ao original.

O parâmetro `max_iter` também é keyword-only com default `10_000`. Testes
unitários existentes que chamam o simplex diretamente continuam válidos — seus
datasets são pequenos e 10k iterações é mais que suficiente.

---

## 7. Considerações sobre degenerescência

O LP tem `b_pd = 0`. Quando todas as variáveis partem do lower bound (antes da
inicialização esperta), o slack da restrição de PD é zero — condição degenerada.
Iterações degeneradas (ratio = 0) não avançam o objetivo mas são necessárias
para rearranjar a base.

A inicialização esperta mitiga isso ao mover imediatamente para o upper bound
todos os clientes com `PD_i ≤ pd_fin_ref`. Após essa etapa, o RHS efetivo torna-se:

```
b_efetivo = Σ (pd_fin_ref − PD_i) × cap_i   para PD_i ≤ pd_fin_ref
```

Esse valor é sempre ≥ 0 e geralmente positivo, quebrando a degenerescência
inicial para a maioria das instâncias reais.

Se degenerescência persistir em bases futuras, a abordagem padrão é perturbação
lexicográfica de `b` com ε na ordem de 1e-8 — matematicamente equivalente ao LP
original para qualquer finalidade prática de negócio.

---

## 8. Evoluções futuras

**Warm start**: A estrutura `at_upper` permite inicializar o solver a partir de
uma solução conhecida. Útil quando o LP é resolvido repetidamente com pequenas
variações de `pd_fin_ref` ou `cap_i` — o estado final da rodada anterior é um
ponto de partida quase-ótimo.

**Fase I para restrições adicionais**: O simplex rejeita `b < 0`. Se novas
restrições forem adicionadas ao LP (ex: cap de exposição por segmento de risco),
o `b` correspondente deve ser verificado antes da chamada. Restrições com `b < 0`
exigem implementação de Fase I ou transformação de variáveis.

**Escala acima de 1M de clientes**: O tableau com `m = 1` é `2 × (n + 2)`.
Para `n = 1M`, o tableau ocupa ~16 MB — ainda trivial. O gargalo passa a ser
o tempo de CPU: O(k) iterações × O(n) por iteração. Para essa escala, considerar
a reformulação analítica (knapsack fracionário) que resolve o mesmo LP em
O(n log n) sem pivotamento.