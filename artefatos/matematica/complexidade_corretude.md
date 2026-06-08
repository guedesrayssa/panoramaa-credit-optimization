# Análise de Complexidade e Corretude do Algoritmo

## Índice

- [1. Visão geral do algoritmo](#1-visão-geral-do-algoritmo)
- [2. Invariante do laço principal](#2-invariante-do-laço-principal)
- [3. Demonstração formal por indução](#3-demonstração-formal-por-indução)
  - [3.1 Base da indução](#31-base-da-indução)
  - [3.2 Passo indutivo](#32-passo-indutivo)
  - [3.3 Terminação](#33-terminação)
  - [3.4 Conclusão da corretude](#34-conclusão-da-corretude)
- [Referências](#referências)

---

## 1. Visão geral do algoritmo

O algoritmo implementado é o **Simplex Tabular com extensão Bounded Variable**, conforme `algoritmo_simplex.py`. Resolve LPs da forma:

$$\max\ c^\top x \quad \text{s.a.} \quad Ax \leq b,\quad 0 \leq x_j \leq u_j \ \forall\, j$$

O laço principal (linhas 97–139) a cada iteração: (1) seleciona a variável entrante pela regra de Bland, (2) executa o ratio test com bounds, e (3) aplica bound flip ou pivotamento normal.

---

## 2. Invariante do laço principal

> No início de cada iteração $k$ do laço, o tableau codifica uma **solução básica viável** (SBV):
>
> **(I1) Forma canônica:** cada variável básica tem coeficiente 1 em sua linha pivô e 0 nas demais.
>
> **(I2) Viabilidade:** todos os valores do RHS são não-negativos: $\text{tableau}[i, -1] \geq 0$ para $i \in \{0, \ldots, m-1\}$.
>
> **(I3) Monotonicidade:** o valor objetivo $Z_k = \text{tableau}[-1, -1]$ satisfaz $Z_k \geq Z_{k-1}$.
>
> **(I4) Consistência com `at_upper`:** se `at_upper[j] = True`, a coluna $j$ reflete a substituição $x_j = u_j - y_j$ e o valor real é $x_j = u_j$; caso contrário, $x_j = 0$ (não-básica no lower bound).

**Por que este é o invariante correto:** captura a essência do Simplex — manter viabilidade (I1, I2, I4) com objetivo não-decrescente (I3). Quando o laço termina sem custos reduzidos negativos, o teorema de otimalidade do Simplex (Bertsimas e Tsitsiklis, 1997) garante que a SBV é ótima.

---

## 3. Demonstração formal por indução

### 3.1 Base da indução ($k = 1$)

O tableau inicial (linhas 68–72) define as variáveis de folga como base:

- **(I1):** As folgas $s_1, \ldots, s_m$ formam $I_m$ nas primeiras $m$ linhas. ✓
- **(I2):** RHS $= b \geq 0$ (pré-condição verificada na linha 46). ✓
- **(I3):** $Z_0 = 0$ (solução $x = 0$). ✓
- **(I4):** `at_upper` inicializado como `False` para todas as variáveis (linha 65). ✓

A inicialização esperta (linhas 80–91) preserva INV: só flipa variáveis com $A[:, j] \leq 0$ (não diminui RHS → I2 ✓), sem alterar a base (I1 ✓), com `at_upper` atualizado (I4 ✓) e objetivo melhorado (I3 ✓).

### 3.2 Passo indutivo ($k \to k+1$)

**Hipótese:** INV vale no início da iteração $k$. A variável entrante $j^*$ tem $\bar{c}_{j^*} < 0$.

**Caso 1 — Bound flip** (linhas 125–129): a variável entrante atinge $u_{j^*}$ antes das básicas atingirem 0.

- **(I1):** Sem troca de base; negar coluna e ajustar RHS equivale a $x_{j^*} = u_{j^*} - y_{j^*}$. ✓
- **(I2):** O ratio test garantiu $u_{j^*} \leq \text{RHS}[i]/\text{col}[i]$ para $\text{col}[i] > 0$, logo $\text{RHS}'[i] \geq 0$. Para $\text{col}[i] \leq 0$, $\text{RHS}'[i] \geq \text{RHS}[i] \geq 0$. ✓
- **(I3):** $Z'_k = Z_k - u_{j^*} \cdot \bar{c}_{j^*} > Z_k$ (pois $\bar{c}_{j^*} < 0$ e $u_{j^*} > 0$). ✓
- **(I4):** `at_upper[j*]` invertido corretamente. ✓

**Caso 2 — Pivotamento** (linhas 132–139): eliminação de Gauss troca a variável básica.

- **(I1):** Eliminação de Gauss produz nova forma canônica na coluna $j^*$. ✓
- **(I2):** Linha pivô: $\text{RHS}'[r^*] = \text{RHS}[r^*]/\text{pivot} \geq 0$. Demais linhas: para $\text{col}[i] > 0$, $r^*$ minimiza o ratio, logo $\text{RHS}'[i] \geq 0$; para $\text{col}[i] \leq 0$, $\text{RHS}'[i] \geq \text{RHS}[i] \geq 0$. ✓
- **(I3):** $Z'_k = Z_k - \bar{c}_{j^*} \cdot (\text{RHS}[r^*]/\text{pivot}) \geq Z_k$. ✓
- **(I4):** `at_upper` inalterado no pivotamento. ✓

Em ambos os casos, **INV vale na iteração $k+1$**. $\square$

### 3.3 Terminação

A **regra de Bland** (linha 109) garante ausência de ciclagem (Bland, 1977). Como o número de configurações (base, `at_upper`) é finito, o algoritmo termina.

### 3.4 Conclusão da corretude

Quando o laço termina por ausência de custos reduzidos negativos, INV garante que a solução é uma SBV (I1, I2, I4) com objetivo não-decrescente (I3). Pelo **teorema de otimalidade do Simplex**, a ausência de custos reduzidos negativos em uma SBV implica **otimalidade**. $\square$

---

## Referências

- BERTSIMAS, D.; TSITSIKLIS, J. N. *Introduction to Linear Optimization*. Athena Scientific, 1997.
- BLAND, R. G. New finite pivoting rules for the simplex method. *Mathematics of Operations Research*, v. 2, n. 2, p. 103–107, 1977.
