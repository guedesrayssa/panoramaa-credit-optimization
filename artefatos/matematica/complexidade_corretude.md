# Corretude do Algoritmo Simplex

## Índice

- [1. O que é a invariante do laço?](#1-o-que-é-a-invariante-do-laço)
- [2. As cinco condições que sempre devem ser verdade](#2-as-cinco-condições-que-sempre-devem-ser-verdade)
- [3. Prova formal da invariante do laço](#3-prova-formal-da-invariante-do-laço)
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

## Referências

- BERTSIMAS, D.; TSITSIKLIS, J. N. *Introduction to Linear Optimization*. Athena Scientific, 1997.
- BLAND, R. G. New finite pivoting rules for the simplex method. *Mathematics of Operations Research*, v. 2, n. 2, p. 103–107, 1977.
- MURTY, K. G. *Linear Programming*. Wiley, 1983.
