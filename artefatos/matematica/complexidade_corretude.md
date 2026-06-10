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

## 1. O que é a invariante do laço?

Uma **invariante do laço** é uma afirmação que é verdadeira:
- **antes** de o laço começar
- **no início de cada iteração**
- **depois** que o laço termina

Para o nosso Simplex, a invariante é:

> **A cada iteração, o tableau representa uma solução válida: todos os limites de empréstimo são respeitados e o lucro nunca diminui.**

## 2. As cinco condições que sempre devem ser verdade

**O que é `at_upper` e por que "flipar"?**

O código mantém uma lista chamada `at_upper` (linha 65) que marca quais clientes estão emprestando o valor máximo permitido. Quando um cliente é "flipado", o tableau para de guardar o valor absoluto do empréstimo `x` e passa a guardar `u - x`, ou seja, *quanto falta para chegar no teto*.

Isso pode parecer estranho à primeira vista, mas tem uma razão prática: o algoritmo Simplex só sabe lidar com variáveis que partem de zero. Se um cliente já está no limite máximo `u`, a variável "quanto falta para o teto" começa em zero — e o Simplex consegue trabalhar com ela normalmente.

**Exemplo concreto:** o Cliente C tem limite máximo `u_C = 8.000`. Antes do flip, o tableau guarda `xC = 8.000`. Depois do flip, o tableau guarda `u_C - xC = 8.000 - 8.000 = 0`. Para saber o empréstimo real de volta, basta calcular `u_C - 0 = 8.000`. A informação não se perde; só muda a forma de representá-la.

Com isso em mente, as cinco condições são:

| # | Nome | O que significa na prática |
|---|------|---------------------------|
| **I1** | Forma canônica | O tableau está organizado corretamente: cada variável básica tem coeficiente 1 na sua linha e 0 nas outras |
| **I2** | Viabilidade | Nenhuma linha do tableau tem valor negativo no lado direito (RHS ≥ 0) |
| **I3** | Reconstrução correta | Saber se `at_upper[j]` é `True` ou `False` é suficiente para saber o valor real de empréstimo do cliente `j` |
| **I4** | Bounds respeitados | Todo valor de empréstimo reconstruído está entre `l_min` e `l_max` |
| **I5** | Lucro não diminui | O valor objetivo (`Z`) só cresce ou fica igual, nunca diminui |

**Por que essas cinco condições são suficientes?**

Esse conjunto é suficiente porque cobre exatamente as três propriedades que um algoritmo Simplex correto precisa manter a cada passo:

- **Representabilidade:** I1 e I3 garantem que o tableau é uma representação fiel e legível do estado atual do problema — sem elas, as operações matriciais não teriam semântica definida.
- **Admissibilidade:** I2 e I4 garantem que a solução representada é sempre viável — respeita as restrições lineares (I2) e os limites individuais de empréstimo (I4). Uma solução viável a cada passo implica que, quando o algoritmo para, a solução final também é viável.
- **Progresso monótono:** I5 garante que o algoritmo não regride — o lucro nunca cai. Combinada com a finitude do espaço de bases (há no máximo $\binom{n}{m}$ bases possíveis), I5 é a propriedade que sustenta o argumento de término.

Juntas, I1–I5 formam uma invariante **fechada sob as operações do algoritmo** (bound flip e pivotamento) e **suficiente para concluir corretude** no momento em que a condição de parada é atingida.

## 3. Prova formal da invariante do laço

A forma acadêmica de provar uma invariante de laço segue três obrigações: **inicialização**, **manutenção** e **término**.

Para facilitar a leitura, a tabela abaixo traduz cada condição para o português direto antes de entrar na prova:

| Condição | O que ela diz em palavras simples |
|----------|----------------------------------|
| **I1** Forma canônica | O tableau está legível para o algoritmo: a coluna de cada variável básica tem 1 na sua linha e 0 nas demais. Sem essa estrutura, as operações de pivô não funcionam corretamente. |
| **I2** Viabilidade | Nenhum RHS (lado direito) do tableau é negativo. O RHS mede a "folga" que ainda resta em cada restrição; um RHS negativo significa que a restrição foi violada. |
| **I3** Consistência de `at_upper` | O vetor `at_upper` sempre reflete a realidade: se `at_upper[j] = True`, o tableau guarda `u_j - x_j`; se `False`, guarda `x_j`. Em qualquer caso, o valor real de `x_j` pode ser recuperado sem ambiguidade. |
| **I4** Limites individuais | O empréstimo real de cada cliente, reconstruído via I3, está dentro do intervalo permitido `[l_min, l_max]`. Sem isso, a solução não é admissível para o problema de negócio. |
| **I5** Lucro não regride | O lucro total Z nunca diminui de uma iteração para a outra. Isso garante progresso: o algoritmo não volta a estados já visitados. |

Os três passos da prova são:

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

### 3.2 Manutenção: de k para k + 1

**Hipótese de indução:** suponha que, para algum $k \geq 0$ arbitrário, a invariante $I(k)$ é verdadeira — ou seja, I1, I2, I3, I4 e I5 valem simultaneamente no início da iteração $k$. Mostraremos que, após executar o corpo do laço, $I(k+1)$ também é verdadeira.

Na notação acadêmica:

> **Se I(k) é verdade e o laço não terminou, então I(k + 1) é verdade.**

O corpo do laço executa exatamente uma de duas operações. Analisamos cada caso:

**Caso 1: Bound flip** (o cliente vai direto para o limite máximo sem entrar na base)

As duas operações realizadas são:
- **(a)** ajuste do RHS: `tableau[:, -1] -= θ · tableau[:, entering]`, com `θ = u_j`
- **(b)** negação da coluna: `tableau[:, entering] *= -1`

Exemplo de intuição: se o Cliente B tem limite `u_B = 3.000` e seu coeficiente na restrição de PD é `0.02`, então o RHS da restrição cai de `0.08` para `0.08 - 3.000 × 0.02 = 0.02`. Como o ratio test verificou antes que `3.000 ≤ 0.08 / 0.02 = 4.0`, o RHS nunca fica negativo.

- **I1 mantida:** a operação (b) nega só a coluna da variável entrante, que é não-básica. As colunas das variáveis já na base — que formam uma submatriz identidade — não são tocadas. A estrutura canônica permanece.
- **I2 mantida:** para toda linha $i$ com $col[i] > 0$, o ratio test garantiu $\theta \leq \frac{\text{RHS}[i]}{col[i]}$, portanto $\text{RHS}[i] - \theta \cdot col[i] \geq 0$. Para linhas com $col[i] \leq 0$, o RHS só cresce. Nenhum RHS fica negativo.
- **I3 mantida:** a negação da coluna (b) e a inversão de `at_upper[entering]` ocorrem juntas. Como o mapeamento é `x_j = u_j - \bar{x}_j` quando `at_upper[j] = True`, inverter a flag e negar a coluna simultaneamente preserva a correspondência entre o tableau e o valor real de empréstimo.
- **I4 mantida:** após o flip, o valor real do cliente é $x_j = u_j$, que por definição pertence a $[l_{\min}, l_{\max}]$. Os demais clientes não foram alterados; I4 segue valendo.
- **I5 mantida:** a variável foi escolhida por ter custo reduzido $\bar{c}_j < 0$. Aumentar $x_j$ de $0$ para $u_j$ produz $\Delta Z = -\bar{c}_j \cdot u_j > 0$. Logo $Z(k+1) \geq Z(k)$.

**Caso 2: Pivotamento** (um cliente entra na base e uma variável de folga sai)

As duas operações são:
- **(a)** normalização da linha pivô $p$: `tableau[p, :] /= tableau[p, entering]`
- **(b)** eliminação de Gauss nas demais linhas, com passo $\theta = \text{min\_basic}$

Exemplo de intuição: se o Cliente A tem `min_basic = 3.200`, significa que a restrição de PD fica justa exatamente quando `xA = 3.200`. Após o pivô, o RHS dessa linha vira zero (a restrição está no limite), e todos os outros RHS se mantêm não-negativos porque 3.200 é o *mínimo* do ratio test.

- **I1 mantida:** a eliminação de Gauss transforma a coluna `entering` em vetor unitário: 1 na linha $p$, 0 nas demais. As colunas das outras variáveis básicas continuam unitárias porque as operações de linha são lineares e preservam a estrutura de identidade.
- **I2 mantida:** o ratio test escolheu $p$ tal que $\theta = \min_{i:\,col[i]>0} \frac{\text{RHS}[i]}{col[i]}$. Na linha pivô: $\text{RHS}'[p] = \text{RHS}[p]/col[p] - \theta = 0 \geq 0$. Nas demais linhas $i$: $\text{RHS}'[i] = \text{RHS}[i] - \theta \cdot col[i] \geq 0$ pela definição de mínimo. Todos os RHS ficam não-negativos.
- **I3 mantida:** o pivotamento não altera `at_upper`. A variável entrante passa a ser básica (com `at_upper[j] = False`) e a que sai fica não-básica em zero (também `at_upper = False`). O mapeamento continua correto.
- **I4 mantida:** como $\theta = \text{min\_basic} < u_j$ e $\theta \geq 0$ (garantido por I2 em $k$), o empréstimo real do cliente entrante é $x_j = \theta \in [0,\, u_j] \subseteq [l_{\min}, l_{\max}]$. Os demais não foram tocados.
- **I5 mantida:** custo reduzido $\bar{c}_j < 0$ e $\theta > 0$ dão $\Delta Z = -\bar{c}_j \cdot \theta > 0$, logo $Z(k+1) > Z(k)$.

Em ambos os casos, partindo de $I(k)$, chegamos a $I(k+1)$. Como $k$ foi escolhido arbitrariamente, o passo de indução está completo: **I(k) vale para todo $k \geq 0$ enquanto o laço estiver executando.**

### 3.3 Término: depois que o laço termina

Seja $k^*$ a iteração em que o laço para. Pela prova de manutenção, $I(k^*)$ é verdade. A **condição de parada** acrescenta uma informação extra que, combinada com a invariante, permite concluir **viabilidade** e **otimalidade** da solução.

Na notação acadêmica:

> **I(k\*) é verdade e a condição de parada implica correção.**

O laço termina quando `len(neg_cols) == 0`, ou seja, $\bar{c}_j \geq 0$ para toda variável não-básica $j$. Esse é exatamente o **critério de otimalidade do Simplex** (equivalente às condições KKT para programação linear): numa solução de base viável, a ausência de custo reduzido negativo implica que não existe nenhuma direção de melhoria.

**Viabilidade** — demonstrada pelas condições da invariante:
- **I2** garante que todas as restrições lineares estão satisfeitas: $Ax \leq b$ com $\text{RHS} \geq 0$.
- **I4** garante que todos os limites individuais $x_j \in [l_{\min,j},\, l_{\max,j}]$ são respeitados.

**Otimalidade** — demonstrada pela condição de parada:
- Para toda variável não-básica $j$: $\bar{c}_j \geq 0$, logo nenhuma direção simplex admissível aumenta $Z$.
- Pelo **Teorema Fundamental da Programação Linear**, uma solução de base viável sem custos reduzidos negativos é ótima global para problemas LP.

Combinando os dois, a solução retornada em $k^*$ é simultaneamente **viável** (respeita todas as restrições do problema) e **ótima** (nenhuma outra solução viável produziria lucro maior).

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

**Como o código reconstrói os valores reais (linhas 146–156):**

Cada cliente pode estar em um de três estados ao final. O código identifica o estado e desfaz o flip se necessário:

```python
for j in range(n):
    col = tableau[:-1, j]
    nz  = np.where(np.abs(col) > tol)[0]
    if len(nz) == 1 and ...:          # variável básica: valor está no RHS
        val  = max(0.0, tableau[nz[0], -1])
        x[j] = (upper[j] - val) if at_upper[j] else val  # desfaz o flip se necessário
    elif at_upper[j]:
        x[j] = upper[j]              # não-básica flipada → emprestando o máximo
    # else: x[j] = 0                 # não-básica normal → emprestando zero
```

| Cliente | Estado | `at_upper` | Cálculo | Resultado |
|---------|--------|-----------|---------|----------|
| A | Básico (entrou pela restrição de PD) | `False` | lê RHS diretamente | `xA = 3.200` |
| B | Não-básico flipado (foi ao teto pelo bound flip) | `True` | `x = upper[B]` | `xB = 3.000` |
| C | Não-básico flipado (inicialização esperta) | `True` | `x = upper[C]` | `xC = 8.000` |

## 5. Por que o laço sempre termina?

> **Atenção:** O argumento de **término** é independente do argumento de **corretude**. A invariante I1–I5 (especialmente I5) contribui para o término, mas a corretude da solução final é estabelecida separadamente pela condição de parada combinada com I2, I4 e o critério de otimalidade do Simplex (seção 3.3).

**Argumento principal: Regra de Bland elimina ciclagem**

O único cenário em que o Simplex poderia não terminar é a **ciclagem**: repetir indefinidamente a mesma sequência de bases sem progredir. A **Regra de Bland** (linha 109) impede isso com uma escolha determinística:
- Na seleção da variável entrante: sempre escolhe o **menor índice** com custo reduzido negativo (`neg_cols[0]`).
- No ratio test com empate: sempre escolhe a linha de **menor índice** (`candidate_rows[0]`).

Bland (1977) provou que essa regra garante que nenhuma base se repete, logo o algoritmo sempre termina em tempo finito — há no máximo $\binom{n+m}{m}$ bases distintas possíveis.

**Papel de I5 no término (caso não-degenerado)**

Em instâncias sem degeneração (em que $\theta > 0$ a cada passo), a condição I5 fornece um argumento de término mais simples: como $Z$ estritamente cresce a cada iteração e o conjunto de bases viáveis é finito, nenhuma base pode se repetir. Contudo, na presença de degeneração ($\theta = 0$), I5 não estritamente cresce e esse argumento não se sustenta — daí a necessidade da Regra de Bland.

**Salvaguarda numérica `max_iter` (linhas 99–102)**

Caso ocorra degeneração numérica severa em dados reais (e.g., erros de ponto flutuante acumulados), o algoritmo para com erro em vez de rodar infinitamente:

```python
if it > max_iter:
    raise RuntimeError("Numero maximo de iteracoes atingido (possivel ciclagem)")
```

## 6. Conclusão

Quando o laço para (nenhum custo reduzido negativo), as cinco condições da invariante garantem que:

1. **A solução é viável** — todos os empréstimos respeitam os limites e as restrições de PD.
2. **A solução é ótima** — nenhuma outra combinação de valores produziria mais lucro.
3. **A reconstrução via `at_upper` está correta** — independentemente de quem foi flipado, o valor real de `x[j]` é calculado corretamente nas linhas 146–156.

> **Resumindo com uma frase:** a invariante garante que em cada passo do Simplex a solução "faz sentido" (é viável e o lucro só cresce), e quando não há mais como melhorar, essa solução viável é também a melhor possível.

## Referências

- BERTSIMAS, D.; TSITSIKLIS, J. N. *Introduction to Linear Optimization*. Athena Scientific, 1997.
- BLAND, R. G. New finite pivoting rules for the simplex method. *Mathematics of Operations Research*, v. 2, n. 2, p. 103–107, 1977.
- MURTY, K. G. *Linear Programming*. Wiley, 1983.
