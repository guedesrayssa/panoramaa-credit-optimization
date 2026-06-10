# Corretude do Algoritmo Simplex

## Índice

- [1. O que é a invariante do laço?](#1-o-que-é-a-invariante-do-laço)
- [2. As cinco condições que sempre devem ser verdade](#2-as-cinco-condições-que-sempre-devem-ser-verdade)
- [3. Prova formal da invariante do laço](#3-prova-formal-da-invariante-do-laço)
- [4. Simulação passo a passo](#4-simulação-passo-a-passo)
  - [4.1 Estado inicial](#41-estado-inicial)
  - [4.2 Iteração 1: Bound flip](#42-iteração-1-bound-flip)
  - [4.3 Iteração 2: Pivotamento](#43-iteração-2-pivotamento)
  - [4.4 Fim do laço](#44-fim-do-laço)
- [5. Por que o laço sempre termina?](#5-por-que-o-laço-sempre-termina)
- [6. Conclusão](#6-conclusão)
- [Referências](#referências)

---

## 1. O que é a invariante do laço?

Uma **invariante do laço** é uma afirmação que é verdadeira:
- **antes** de o laço começar
- **no início de cada iteração**
- **depois** que o laço termina

Para o nosso Simplex, a invariante é:

> **A cada iteração, o tableau representa uma solução válida: todos os limites de empréstimo são respeitados e o lucro nunca diminui.**

---

## 2. As cinco condições que sempre devem ser verdade

O código usa uma variável chamada `at_upper` (linha 65) que diz se um cliente está "flipado" ou não. Flipar significa que em vez de guardar o valor `x` do empréstimo diretamente, o tableau guarda `u - x` (o quanto falta para o limite máximo). Isso é feito para simplificar a matemática interna.

Com isso em mente, as cinco condições são:

| # | Nome | O que significa na prática |
|---|------|---------------------------|
| **I1** | Forma canônica | O tableau está organizado corretamente: cada variável básica tem coeficiente 1 na sua linha e 0 nas outras |
| **I2** | Viabilidade | Nenhuma linha do tableau tem valor negativo no lado direito (RHS ≥ 0) |
| **I3** | Reconstrução correta | Saber se `at_upper[j]` é `True` ou `False` é suficiente para saber o valor real de empréstimo do cliente `j` |
| **I4** | Bounds respeitados | Todo valor de empréstimo reconstruído está entre `l_min` e `l_max` |
| **I5** | Lucro não diminui | O valor objetivo (`Z`) só cresce ou fica igual, nunca diminui |

---

## 3. Prova formal da invariante do laço

A forma acadêmica de provar uma invariante de laço segue três obrigações: **inicialização**, **manutenção** e **término**. Antes de entrar nos passos, vale relembrar o que cada condição da nossa invariante significa na prática:

| Condição | O que ela diz em português direto |
|----------|----------------------------------|
| **I1** Forma canônica | O tableau está organizado de um jeito que o algoritmo consegue ler. Cada variável que está "na base" aparece com coeficiente 1 na sua própria linha e 0 em todas as outras. Sem isso, as contas do Simplex não funcionam. |
| **I2** Viabilidade do tableau | Nenhuma linha do tableau tem o lado direito (RHS) negativo. O RHS representa quanto "folga" ainda existe em cada restrição: se for negativo, a restrição já foi violada. |
| **I3** Consistência de `at_upper` | O vetor `at_upper` registra quais clientes estão emprestando o valor máximo. Essa condição diz que essa informação está sempre certa e é suficiente para reconstruir os valores reais de empréstimo. |
| **I4** Bounds respeitados | O valor real de empréstimo de cada cliente (reconstruído via I3) está dentro do intervalo `[l_min, l_max]`. Sem isso, a solução não seria admissível para o problema de negócio. |
| **I5** Lucro não diminui | A cada iteração, o lucro total Z nunca cai. Isso é fundamental tanto para a correção (chegamos à solução ótima) quanto para o término (o algoritmo não fica em círculos). |

Com isso em mente, os três passos da prova são:

---

### 3.1 Inicialização: antes de o laço começar

O objetivo aqui é mostrar que, **antes de executar qualquer iteração** (ou seja, em `k = 0`), todas as cinco condições já são verdadeiras. Esse passo é necessário porque, sem um ponto de partida válido, os passos seguintes não têm base para se apoiar.

Na notação acadêmica, escrevemos simplesmente:

> **I(0) é verdade.**

No nosso Simplex, a inicialização acontece nas linhas 67–91. O estado inicial é:
- Todos os empréstimos valem zero → tableau em forma canônica com variáveis de folga (**I1** ✓)
- RHS inicial é `b`, que representa os limites das restrições, todos não-negativos (**I2** ✓)
- `at_upper` começa como `False` para todos, exceto os clientes com PD ≤ 0 que são flipados imediatamente — e o flip preserva I1 e I2 (**I3** ✓)
- Empréstimos em zero ou no limite máximo estão dentro de `[l_min, l_max]` (**I4** ✓)
- Lucro inicial Z ≥ 0, e o flip inicial só aumenta Z (**I5** ✓)

Portanto, **I1–I5 valem antes da primeira iteração.**

---

### 3.2 Manutenção: de k para k + 1

Aqui supomos que no início da iteração `k` todas as cinco condições valem, e precisamos provar que elas **continuam valendo no início da iteração `k + 1`**, isto é, após o corpo do laço executar. Esse é o passo mais trabalhoso, porque o laço pode fazer duas coisas distintas: um *bound flip* ou um *pivotamento*.

Na notação acadêmica:

> **Se I(k) é verdade e o laço não terminou, então I(k + 1) é verdade.**

A ideia é analisar cada operação separadamente:

**Caso 1: Bound flip** (o cliente vai direto para o limite máximo sem entrar na base):

O código nega a coluna `entering` e ajusta o RHS. Por que as condições sobrevivem?
- Negar a coluna preserva a estrutura de identidade das demais variáveis → **I1 mantida**
- O ratio test escolheu `bound_ratio ≤ RHS[i]/col[i]` para toda linha positiva, então o novo RHS continua ≥ 0 → **I2 mantida**
- `at_upper[entering]` é invertido junto com a negação da coluna → o mapeamento entre tableau e valor real continua correto → **I3 mantida**
- O valor escolhido `θ = bound_ratio = u_j`, que está no intervalo `[0, u_j]` → **I4 mantida**
- A variável escolhida tinha custo reduzido negativo, logo aumentar o empréstimo nessa direção aumenta Z → **I5 mantida**

**Caso 2: Pivotamento** (um cliente entra na base e uma variável de folga sai):

O código normaliza a linha pivô e aplica eliminação de Gauss para zerar a coluna `entering` nas outras linhas. Por que as condições sobrevivem?
- Eliminação de Gauss é exatamente a operação que mantém a forma canônica → **I1 mantida**
- O ratio test garante `θ = min_basic ≤ RHS[i]/col[i]` → o novo RHS continua ≥ 0 → **I2 mantida**
- `at_upper` não é alterado no pivotamento, e a variável entrante passa a ser básica com `at_upper[j] = False` → **I3 mantida**
- `θ = min_basic < bound_ratio = u_j` → o empréstimo da variável entrante é `θ ≤ u_j`, dentro dos limites → **I4 mantida**
- Custo reduzido negativo na coluna entrante significa que aumentar o empréstimo desse cliente melhora Z → **I5 mantida**

Portanto, em ambos os casos, saímos de I(k) e chegamos a I(k + 1).

---

### 3.3 Término: depois que o laço termina

Quando o laço para, a invariante ainda vale (ela sempre vale, por definição). Mas agora a **condição de parada** acrescenta uma informação extra que, combinada com a invariante, nos permite concluir que a solução é ótima.

Na notação acadêmica:

> **I(k\*) é verdade e a condição de parada implica correção.**

O laço termina quando não existe nenhuma coluna com custo reduzido negativo (linha 108 do código: `if len(neg_cols) == 0: break`). Isso significa que **nenhum cliente pode ter o empréstimo aumentado de forma que melhore o lucro**. Combinando com a invariante:

- **I2** garante que todas as restrições estão satisfeitas (RHS ≥ 0)
- **I4** garante que todos os limites `[l_min, l_max]` são respeitados
- Ausência de custo reduzido negativo garante que nenhuma direção de melhoria existe

Juntos, esses três fatos provam que a solução é ao mesmo tempo **viável** (respeita todas as regras do problema) e **ótima** (nenhuma outra solução viável daria mais lucro).

---

## 4. Simulação passo a passo

Vamos usar **3 clientes fictícios** para ilustrar. Cada cliente tem:
- `c[j]` — lucro unitário (coeficiente na função objetivo)
- `u[j]` — limite máximo de empréstimo (`l_max`)
- Uma restrição de PD (probabilidade de inadimplência)

```
Cliente A: lucro = 0.10, limite = 5.000
Cliente B: lucro = 0.07, limite = 3.000
Cliente C: lucro = 0.03, limite = 8.000
```

### 4.1 Estado inicial

**Código correspondente: linhas 67–72**

```python
tableau[:m, :n]      = A        # coeficientes de restrição
tableau[:m, n:total] = np.eye(m) # variáveis de folga (slacks)
tableau[:m, -1]      = b.copy() # lado direito das restrições
tableau[-1, :n]      = -c       # função objetivo (negada para maximização)
```

No início, todos os empréstimos valem **zero**. O tableau começa assim:

```
         xA      xB      xC    | RHS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Restr.:  [0.05]  [0.02] [-0.01] | 0.08   ← restrição de PD
Obj:     [-0.10] [-0.07] [-0.03]| 0.00   ← negado (maximização vira minimização interna)

at_upper = [False, False, False]   ← ninguém está no limite máximo ainda
Lucro atual (Z) = 0.00
```

**I1–I5:** Todas verdadeiras. Solução viável, porém ainda não ótima.

---

**Inicialização esperta (linhas 80–91):** antes de entrar no laço, o código olha se algum cliente pode ir direto para o limite máximo **sem prejudicar nenhuma restrição**. Clientes com coeficiente de PD ≤ 0 (ou seja, que *melhoram* a carteira) são elegíveis.

No nosso exemplo, o Cliente C tem coeficiente `-0.01` na restrição de PD — significa que ele *reduz* a PD média. O código o flipa imediatamente:

```python
# linha 89-91 — para o Cliente C (j=2):
tableau[:, -1] -= upper[2] * tableau[:, 2]  # ajusta RHS
tableau[:,  2] *= -1                          # nega a coluna
at_upper[2] = True                            # marca como flipado
```

Depois da inicialização esperta:
```
at_upper = [False, False, True]   ← Cliente C está no limite máximo (8.000)
Lucro atual (Z) = 0.03 × 8.000 = 240.00
```

**I5 preservada:** o lucro aumentou de 0 → 240. ✓

---

### 4.2 Iteração 1: Bound flip

**Código correspondente: linhas 104–129**

O código verifica qual cliente pode entrar para melhorar o lucro:

```python
obj_row = tableau[-1, :-1]
neg_cols = np.where(obj_row < -tol)[0]
entering = int(neg_cols[0])   # menor índice com custo reduzido negativo (regra de Bland)
```

Supondo que o Cliente A (`j=0`) seja escolhido. O ratio test calcula:
- Quanto o empréstimo do A pode crescer antes de uma restrição quebrar → `min_basic = 3.200`
- Qual o limite máximo do A → `bound_ratio = 5.000`

Como `bound_ratio (5.000) > min_basic (3.200)`, o limite da restrição vem primeiro. O código faz **pivotamento** (Caso 2). Mas suponha que para o Cliente B:
- `min_basic = 6.000` (restrição não limita antes)
- `bound_ratio = 3.000` (limite máximo vem antes)

Aí acontece o **bound flip**:

```python
# linhas 125-129 — bound flip do Cliente B:
tableau[:, -1] -= bound_ratio * tableau[:, entering]  # ajusta RHS
tableau[:, entering] *= -1                             # nega a coluna
at_upper[entering] = not at_upper[entering]            # inverte flag
continue                                               # não troca base
```

**O que aconteceu na prática:** Cliente B foi direto para o empréstimo máximo de R$ 3.000. O tableau foi ajustado para refletir isso, mas **a base não mudou** (nenhuma variável entrou ou saiu).

```
at_upper = [False, True, True]   ← Clientes B e C no limite máximo
Lucro atual (Z) = 240.00 + 0.07 × 3.000 = 450.00
```

**Verificando I1–I5 após o flip:**
- **I1:** Base não mudou, forma canônica preservada ✓
- **I2:** O ratio test garantiu que `bound_ratio ≤ RHS[i]/col[i]` para todas as linhas positivas → RHS ≥ 0 ✓
- **I3:** `at_upper[B] = True` → o tableau agora guarda `3000 - xB`; para saber xB, basta calcular `3000 - 0 = 3000` ✓
- **I4:** `xB = 3.000 ∈ [l_min, l_max]` ✓
- **I5:** Lucro foi de 240 → 450 ✓

---

### 4.3 Iteração 2: Pivotamento

Agora só o Cliente A ainda tem custo reduzido negativo. O ratio test retorna:
- `min_basic = 3.200` (a restrição de PD quebra quando `xA = 3.200`)
- `bound_ratio = 5.000`

Como `min_basic < bound_ratio`, o código faz **pivotamento normal**:

```python
# linhas 131-139
pivot_row = int(candidate_rows[0])   # linha da restrição que "quebra" primeiro

pivot = tableau[pivot_row, entering]
tableau[pivot_row, :] /= pivot       # normaliza a linha pivô
for i in range(m + 1):
    if i != pivot_row:
        tableau[i, :] -= tableau[i, entering] * tableau[pivot_row, :]  # zera outras linhas
```

**O que aconteceu na prática:** o Cliente A entrou na base com `xA = 3.200`. A variável de folga da restrição de PD saiu (virou zero).

```
at_upper = [False, True, True]   ← at_upper do A não muda no pivotamento
Lucro atual (Z) = 450.00 + 0.10 × 3.200 = 770.00
```

**Verificando I4 para a variável entrante:**
> O ratio test escolheu `θ = 3.200 = min_basic < bound_ratio = 5.000`
> Logo `xA = 3.200 ≤ 5.000 = u_A` ✓ — o limite máximo não foi violado.

---

### 4.4 Fim do laço

```python
# linhas 106-108
neg_cols = np.where(obj_row < -tol)[0]
if len(neg_cols) == 0:
    break  # nenhum custo reduzido negativo → solução ótima
```

Nenhum cliente tem mais custo reduzido negativo — aumentar qualquer empréstimo agora só piora ou não muda o lucro. O algoritmo para.

**Solução final:**
```
xA = 3.200   (dentro de [0, 5.000])  ✓
xB = 3.000   (no limite máximo)       ✓
xC = 8.000   (no limite máximo)       ✓
Z  = 770.00  (lucro total máximo)
```

**Como o código reconstrói os valores (linhas 146–156):**
```python
for j in range(n):
    col = tableau[:-1, j]
    nz  = np.where(np.abs(col) > tol)[0]
    if len(nz) == 1 and ...:          # variável básica: lê o RHS
        val  = max(0.0, tableau[nz[0], -1])
        x[j] = (upper[j] - val) if at_upper[j] else val
    elif at_upper[j]:
        x[j] = upper[j]              # não-básica no upper bound → x = u
    # else: x[j] = 0                 # não-básica no lower bound → x = 0
```

- **Cliente A** (`at_upper=False`, básica): `x = val lido do RHS = 3.200`
- **Cliente B** (`at_upper=True`, não-básica): `x = upper[B] = 3.000`
- **Cliente C** (`at_upper=True`, não-básica): `x = upper[C] = 8.000`

---

## 5. Por que o laço sempre termina?

Duas razões:

**1. O lucro nunca diminui (I5)**, e como há um número finito de combinações possíveis de "quem está na base" e "quem está flipado", o algoritmo não pode ficar andando em círculos indefinidamente — cada estado novo tem lucro ≥ ao anterior, então nunca repete.

**2. Regra de Bland como desempate (linha 109):** quando há empate no ratio test, o código sempre escolhe o **menor índice** (`neg_cols[0]` e `candidate_rows[0]`). Isso impede que o algoritmo fique preso numa mesma configuração degenerada para sempre.

**3. Salvaguarda `max_iter` (linhas 99–102):** caso ocorra degeneração numérica severa em dados reais, o algoritmo para com erro em vez de rodar infinitamente:

```python
if it > max_iter:
    raise RuntimeError("Numero maximo de iteracoes atingido (possivel ciclagem)")
```

---

## 6. Conclusão

Quando o laço para (nenhum custo reduzido negativo), as cinco condições da invariante garantem que:

1. **A solução é viável** — todos os empréstimos respeitam os limites e as restrições de PD.
2. **A solução é ótima** — nenhuma outra combinação de valores produziria mais lucro.
3. **A reconstrução via `at_upper` está correta** — independentemente de quem foi flipado, o valor real de `x[j]` é calculado corretamente nas linhas 146–156.

> **Resumindo com uma frase:** a invariante garante que em cada passo do Simplex a solução "faz sentido" (é viável e o lucro só cresce), e quando não há mais como melhorar, essa solução viável é também a melhor possível.

---

## Referências

- BERTSIMAS, D.; TSITSIKLIS, J. N. *Introduction to Linear Optimization*. Athena Scientific, 1997.
- BLAND, R. G. New finite pivoting rules for the simplex method. *Mathematics of Operations Research*, v. 2, n. 2, p. 103–107, 1977.
- MURTY, K. G. *Linear Programming*. Wiley, 1983.
