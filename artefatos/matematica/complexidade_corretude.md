# Corretude do Algoritmo Simplex

## Índice

- [1. Descrição do Algoritmo](#1-descrição-do-algoritmo)
- [2. Análise de Complexidade](#2-análise-de-complexidade)
  - [2.1 Identificação das Etapas Dominantes](#21-identificação-das-etapas-dominantes)
  - [2.2 Melhor Caso](#22-melhor-caso)
  - [2.3 Pior Caso](#23-pior-caso)
  - [2.4 Resumo da Complexidade](#24-resumo-da-complexidade)
  - [2.5 Benchmark Empírico com Dados Reais](#25-benchmark-empírico-com-dados-reais)
- [3. Invariante do Laço](#3-invariante-do-laço)
- [4. As cinco condições que sempre devem ser verdade](#4-as-cinco-condições-que-sempre-devem-ser-verdade)
- [5. Prova Formal por Indução no Invariante do Laço](#5-prova-formal-por-indução-no-invariante-do-laço)
  - [5.1 Inicialização: antes de o laço começar](#51-inicialização-antes-de-o-laço-começar)
  - [5.2 Manutenção: de k para k + 1](#52-manutenção-de-k-para-k--1)
  - [5.3 Término: depois que o laço termina](#53-término-depois-que-o-laço-termina)
- [6. Simulação Passo a Passo](#6-simulação-passo-a-passo)
  - [6.1 Estado inicial](#61-estado-inicial)
  - [6.2 Iteração 1: Bound flip](#62-iteração-1-bound-flip)
  - [6.3 Iteração 2: Pivotamento](#63-iteração-2-pivotamento)
  - [6.4 Fim do laço](#64-fim-do-laço)
- [7. Por que o laço sempre termina?](#7-por-que-o-laço-sempre-termina)
- [8. Conclusão](#8-conclusão)
- [Referências](#referências)


## 1. Descrição do Algoritmo

O algoritmo está dividido em quatro módulos (`preprocess.py`, `lp_builder.py`, `algoritmo_simplex.py` e `postprocess.py`), orquestrados por `main.py`. Um ponto importante para a leitura das seções seguintes: a construção da função objetivo e das restrições **não** é feita por um laço explícito sobre os clientes. Ela é vetorizada com `pandas`/`numpy`, aplicando as mesmas operações elemento a elemento sobre as N linhas do DataFrame, o que é semanticamente equivalente a iterar `i = 1..N`, mas sem um laço Python literal. O único laço sequencial e *stateful* de todo o pipeline está no Simplex (Etapa 5), e é esse laço interno, responsável pelas iterações de pivotamento, que será analisado na Seção 5.

**Etapa 1: Pré-filtragem de elegibilidade (R1)**, em `preprocess.py`: se a flag `flag_enabled` estiver ativa, remove do DataFrame todas as linhas em que `flag_filtros == 1`.

**Etapa 2: Recalibração de PD e cálculo de atributos derivados**, também em `preprocess.py`, aplicada de forma vetorizada às N linhas restantes:
- `PD_i` é obtido recalibrando `pd_produto_i` por busca em uma tabela fixa de faixas (seção 5.1.2 da modelagem);
- `p_i` é o score de propensão ao contrato, limitado ao intervalo [0, 1] (`clip`);
- `C_i` é a capacidade de pagamento do cliente;
- `alpha_i` é o multiplicador de alavancagem de risco, obtido a partir de faixas fixas de PD (seção 5.1.3).

**Etapa 3: Filtro de consistência e de retorno esperado positivo (R1, seção 5.1.4)**, fechando `preprocess.py`: descarta linhas com `PD`, `p` ou `C` ausentes e calcula `pi_unit_i = T·r·u − PD_i·lgd`; mantém apenas os clientes com `pi_unit_i > 0`. O resultado é `df_s`, com **N' ≤ N** clientes elegíveis.

**Etapa 4: Construção do problema LP**, em `lp_builder.py`, vetorizada sobre as N' linhas de `df_s`:
- coeficientes da função objetivo (maximização): `c_i = p_i · pi_unit_i`;
- limite superior de cada variável (R3/R4): `cap_i = min(alpha_i · C_i, l_max)`, usado em `bounds_i = (0, cap_i)` (o lower bound 0 corresponde a R2);
- restrição única de acoplamento de carteira (R5): `A = [PD_1 − pd_fin_ref, …, PD_N' − pd_fin_ref]` (matriz 1 × N') e `b = [0]`.
- Se N' = 0, a função retorna `None` e o `main` encerra sem chamar o solver.

**Etapa 5: Chamada ao solver LP**, em `algoritmo_simplex.py`: resolve `(x*, z) = simplex(c, A, b, bounds, max_iter = 3·N')`. Trata-se de um Simplex tabular com suporte a *bounded variables*. Variáveis que atingiriam seu limite superior antes de qualquer variável básica sair da base são "flipadas" (substituição `x_j = u_j − y_j`), o que evita adicionar linhas à matriz `A`. A escolha de coluna/linha de pivô segue uma regra de pivoteamento anti-ciclagem, garantindo terminação finita sem ciclagem.

**Etapa 6: Pós-processamento e discretização**, em `postprocess.py`:
1. `L_star_i = x*_i` (solução bruta do solver);
2. zera `L_star_i` quando `0 < L_star_i < l_min` (piso de limite);
3. limita `L_star_i` a `C_i` (nunca excede a capacidade de pagamento);
4. arredonda `L_star_i` para o múltiplo de R$ 50 mais próximo, recuando para o múltiplo inferior caso o arredondamento ultrapasse `C_i`;
5. reaplica o piso `l_min`;
6. **laço de corte bottom-up**: se a PD média da carteira ofertada (`L_star ≥ l_min`) exceder `pd_ref`, os clientes ofertados são ordenados por PD decrescente **uma única vez** (`sort_values`) e o laço percorre essa ordem fixa, zerando um cliente por vez (do maior para o menor PD) e recalculando o filtro de ofertados e a PD média a cada remoção, até que a média volte a ficar ≤ `pd_ref`;
7. recalcula `z_final = Σ Lᵢ* · pᵢ · piᵢ` sobre a carteira final.

```mermaid
flowchart TD
    A["Etapas 1 a 3: preprocess.py\nFiltra flag_filtros, recalibra PD,\nderiva p, C, alpha e pi_unit;\nmantém apenas pi_unit > 0 → df_s (N')"]
    A --> B{"N' = 0?"}
    B -- sim --> Z["Retorna 'nenhum cliente elegível'\n(sem chamar o solver)"]
    B -- não --> C["Etapa 4: lp_builder.py\nMonta c, cap, bounds (R2 a R4)\ne restrição única A, b (R5)"]
    C --> D["Etapa 5: algoritmo_simplex.py\nResolve o LP com simplex(c, A, b, bounds)"]
    D --> E["Etapa 6: postprocess.py\nAplica piso l_min, limita por C,\narredonda para múltiplo de 50"]
    E --> F["Laço de corte bottom-up:\nremove o cliente de maior PD\nenquanto média PD ofertada > pd_ref"]
    F --> G["Recalcula z_final\nRetorna L*_i, z_final, PD média"]
```

---

## 2. Análise de Complexidade

Seja **N** o número de clientes na base de entrada e **N' ≤ N** o número de clientes que sobrevivem ao pré-processamento (Etapas 1 a 3) e chegam ao solver.

### 2.1 Identificação das Etapas Dominantes

| Etapa | Operação | Custo |
|---|---|---|
| Pré-filtragem R1 (`flag_filtros`) | Máscara booleana sobre N linhas | O(N) |
| Recalibração de PD | Para cada uma das ~14 faixas fixas, aplica máscara vetorizada sobre N linhas → O(14·N) | O(N) |
| Cálculo de `p`, `C`, `alpha` | Operações elemento a elemento (`clip`, `apply`) sobre N linhas | O(N) |
| Filtro de `pi_unit > 0` (R1) | Cálculo vetorizado + máscara sobre N linhas | O(N) |
| Montagem da função objetivo (`c = p · pi_unit`) e de `cap` | Operações vetorizadas `numpy` sobre N' linhas | O(N') |
| Montagem da restrição única R5 (`A`, 1 × N') | Subtração vetorizada `PD − pd_fin_ref` | O(N') |
| Chamada ao solver Simplex (bounded variables) | m = 1 restrição, N' variáveis, total = N' + 1; tableau 2 × (N'+2); cada pivô custa O(N'); iterações limitadas a `max_iter = 3·N'` | O(N'²) (no limite configurado) |
| Pós-processamento: piso, cap por `C`, arredondamento | Operações vetorizadas sobre N' linhas | O(N') |
| Pós-processamento: laço de corte bottom-up por PD | Até N' iterações; cada iteração refaz o filtro `out[out["L_star"] >= l_min]` e recalcula a média (O(N') cada) | O(N'²) (pior caso) |

> **Observação sobre o laço bottom-up.** A ordem de remoção é obtida com uma única ordenação por PD (`sort_values`); o custo O(N'²) vem do refiltro dos ofertados e do recálculo da média sobre toda a carteira a cada remoção (O(N') por iteração), e não de reencontrar o maior PD.

A etapa do solver é, em tese, a candidata natural a dominar, mas, nesta implementação, ela é limitada explicitamente por `max_iter = len(df_s) * 3` (linha 59 de `main.py`), com cada pivô custando O(N') (apenas m+1 = 2 linhas do tableau são atualizadas). Isso a coloca em **O(N'²)**, na mesma ordem do laço de corte bottom-up do pós-processamento, que recalcula um filtro e uma média sobre toda a carteira a cada cliente removido. Assim, **as duas etapas potencialmente quadráticas (solver e corte bottom-up) co-dominam** o custo total; as demais etapas são lineares e não competem assintoticamente.

Vale uma observação sobre a diferença entre as duas: o Simplex tipicamente executa Θ(N') iterações de custo O(N') cada, enquanto o laço bottom-up só é acionado quando a PD média da carteira excede `pd_ref`. Por isso, ainda que ambos sejam O(N'²) no pior caso, na prática o **solver é quem domina** o tempo — na base real ele respondeu por praticamente toda a execução (~32 min), com o bottom-up sem nenhum corte (Seção 2.5).

Antes do laço principal, o Simplex faz uma pré-passagem O(N') (linhas 80 a 91 de `algoritmo_simplex.py`) que já fixa no limite superior os clientes com PD abaixo da referência financeira (`a_j = PD_j − pd_fin_ref ≤ 0`), sem pressionar a restrição R5. Com parte das variáveis já resolvida na entrada, o número de iterações efetivas costuma ficar bem abaixo do teto `max_iter = 3·N'`, o que mantém o **número de iterações** próximo de linear no caso médio — embora o **tempo** permaneça Θ(N²), pois cada iteração custa O(N') (Seção 2.4).

---

### 2.2 Melhor Caso

Ao analisar o melhor caso, percebemos que existem dois cenários distintos que levam ao menor esforço computacional, e vale separá-los.

**(a) Solver não é executado.** Aqui, **todos os N clientes são eliminados nas Etapas 1 a 3**, seja porque `flag_filtros = 1` para todos (quando `--flag_enabled` está ativo), seja porque nenhum cliente possui `pi_unit = T·r·u − PD·lgd > 0`. Esse segundo gatilho tem um significado direto no problema de crédito: a receita esperada do contrato (`T·r·u`) não chega a cobrir a perda esperada (`PD·lgd`) de nenhum cliente, ou seja, não há ninguém com retorno positivo para ofertar. Nessas condições, `df_s` fica vazio, `build_lp` retorna `None` (linhas 5 a 6 de `lp_builder.py`) e o `main` interrompe a execução **sem chamar o solver e sem executar o pós-processamento** (linhas 55 a 57 de `main.py`). Apenas as filtragens e recalibrações (Etapas 1 a 3), todas vetorizadas em O(N), são executadas.

**(b) Solver é executado, mas de forma trivial.** Mesmo com N' > 0, ainda podemos estar no melhor caso assintótico se duas coisas acontecerem: a solução inicial viável do Simplex já for ótima (com m = 1 restrição e os limites superiores folgados, a base inicial pode já satisfazer o critério de otimalidade sem precisar de pivôs adicionais), e a PD média da carteira ofertada já nascer menor ou igual a `pd_ref`, de modo que o laço de corte bottom-up não remova nenhum cliente. Nesse cenário, todas as etapas, inclusive solver e pós-processamento, são percorridas uma única vez, de forma linear ou vetorizada.

Nos dois cenários o limite inferior é o mesmo, **Ω(N)**, mas eles representam situações bem diferentes: o cenário (a) descreve uma base sem clientes lucrativos, enquanto o (b) descreve uma carteira saudável, em que a PD média já respeita o teto e o problema é resolvido sem trabalho extra.

**Complexidade do melhor caso:** $\Omega(N)$

---

### 2.3 Pior Caso

No pior caso, **nenhum cliente é eliminado nas Etapas 1 a 3** (N' = N): todos passam pelo filtro de `flag_filtros`, todos têm `PD`, `p`, `C` válidos e todos têm `pi_unit > 0`. O problema entregue ao solver tem, portanto, o tamanho máximo possível (N variáveis, m = 1 restrição de acoplamento R5).

- A montagem do LP (Etapa 4) custa O(N).
- O Simplex tabular com *bounded variables* tem, neste código, m = 1 e total = N + 1 variáveis (originais + slack). Cada iteração realiza um pivô que atualiza (m+1) = 2 linhas × (total+1) colunas, custando O(N); o número de iterações é explicitamente limitado a `max_iter = 3·N`. Logo o custo do solver é **O(N · N) = O(N²)**, já que a regra de pivoteamento anti-ciclagem previne ciclos e o `max_iter` impõe um teto explícito de O(N) iterações.
- No pós-processamento, se a PD média da carteira ofertada exceder `pd_ref`, o laço de corte bottom-up (linhas 38 a 43 de `postprocess.py`) pode remover, um a um, até N clientes. Em cada iteração refaz o filtro `out[out["L_star"] >= l_min]` e recalcula `pd_media` sobre toda a carteira, ambos O(N). Isso resulta em **O(N · N) = O(N²)**.

Um ponto que vale detalhar é como as restrições R3/R4 influenciam o esforço do solver. Elas não aparecem como linhas da matriz `A`, e sim como o limite superior de cada variável (`cap_i = min(alpha_i · C_i, l_max)`). No Simplex com *bounded variables*, toda variável que atingiria seu teto antes de uma variável básica sair da base sofre um *flip* (a substituição `x_j = u_j − y_j`). O cenário mais custoso ocorre quando muitos desses limites `cap_i` estão saturados, ou seja, clientes com alta capacidade `C_i` e `alpha_i` encostando em `l_max`. Cada flip é um evento adicional de pivoteamento, o que empurra o número de iterações em direção ao teto `max_iter = 3·N`. Em resumo: R3/R4 próximas do teto não mudam a ordem **O(N²)**, mas maximizam a constante dentro dela, e é exatamente essa a configuração que esgota a margem de `max_iter`.

A complexidade total é dominada conjuntamente pelo Simplex e pelo laço de corte bottom-up, ambos O(N²); as demais etapas (O(N)) não alteram a ordem de grandeza.

**Complexidade do pior caso:** $O(N^2)$

---

### 2.4 Resumo da Complexidade

| Caso | Cenário | Notação |
|---|---|---|
| Melhor caso | Dois regimes levam ao menor esforço: (a) `df_s` vazio (todos eliminados em R1/`pi_unit ≤ 0`), e solver e pós-processamento não são executados; ou (b) carteira saudável (N' > 0), em que o solver resolve sem iterações extras e a PD média já respeita `pd_ref`, de modo que o bottom-up não corta nenhum cliente | $\Omega(N)$ |
| Pior caso | Todos os N clientes são elegíveis (N' = N), o Simplex consome toda a margem de `max_iter = 3N` e o corte bottom-up remove quase todos os clientes um a um | $O(N^2)$ |
| Caso médio | O **número de iterações** do Simplex cresce de forma praticamente linear em N (expoente empírico ≈ 1,02; ver Seção 2.5) — com m = 1, cada variável sofre no máximo poucos flips. Como, porém, **cada iteração custa O(N)** (a regra de Bland varre toda a linha objetivo e o pivô atualiza a linha inteira — Seção 2.1), o **tempo do solver é Θ(N²)** já no caso médio. O laço bottom-up só acrescenta um segundo termo Θ(N²) quando a PD média nasce acima de `pd_ref` e força remover uma fração de Θ(N) clientes — raro em bases saudáveis (na base real, 0 cortes). O solver, portanto, domina o caso médio | Θ(N²) (iterações Θ(N), cada uma O(N)) |

---

### 2.5 Benchmark Empírico com Dados Reais

Para corroborar a análise teórica, conduzimos dois experimentos complementares sobre a base real fornecida pela instituição financeira (aproximadamente 14 milhões de registros): **(A)** uma **varredura de escala**, executando o pipeline completo sobre 12 subamostras aleatórias com N distribuído em escala logarítmica de 500 a 129.024, para medir o crescimento empírico de iterações e tempo; e **(B)** uma **execução única sobre a base completa**, para observar o comportamento em produção. Em ambos instrumentamos o Simplex para contar o número exato de pivôs realizados e o laço bottom-up para contar os clientes removidos.

**(A) Varredura de escala — 12 subamostras:**

| N (entrada) | N' (elegíveis) | Iterações Simplex | Cortes bottom-up | Tempo (s) |
|---|---|---|---|---|
| 500 | 99 | 60 | 0 | 0,00 |
| 828 | 170 | 87 | 0 | 0,00 |
| 1.372 | 280 | 100 | 0 | 0,01 |
| 2.274 | 463 | 212 | 0 | 0,01 |
| 3.767 | 775 | 400 | 0 | 0,01 |
| 6.240 | 1.242 | 646 | 0 | 0,02 |
| 10.338 | 2.070 | 1.119 | 0 | 0,03 |
| 17.127 | 3.423 | 1.850 | 0 | 0,04 |
| 28.375 | 5.727 | 2.589 | 0 | 0,07 |
| 47.009 | 9.271 | 5.955 | 0 | 0,15 |
| 77.880 | 15.163 | 7.098 | 0 | 0,22 |
| 129.024 | 25.492 | 14.368 | 0 | 0,50 |

**(B) Execução sobre a base completa:**

- Solver utilizado: `bounded_simplex`
- Base total (N): 13.808.309 clientes (1.826.035 elegíveis + 11.982.274 removidos no pré-processamento)
- Clientes elegíveis que chegaram ao solver (N'): 1.826.035
- Iterações do Simplex: 979.921
- Clientes ajustados no pós-processamento (piso): 0
- Clientes aprovados: 621.361 — Clientes recusados: 1.204.674
- PD média (pós-processamento): 0,015221 (≤ `pd_ref` = 0,08)
- Valor objetivo: R$ 91.905.840,76
- Filtro de flag (`flag_enabled`): desativado
- Tempo de execução: 1.915.033 ms (≈ 31,9 min)

**Observações:**

- **Iterações crescem linearmente (expoente empírico ≈ 1,02):** ajustando uma reta em escala log-log sobre os pares (N', iterações) da varredura (A), obtém-se inclinação de 1,02. A execução completa (B) é coerente com essa reta: 979.921 ≈ 0,54 · 1.826.035. As iterações são, portanto, **Θ(N')**, e não constantes — com m = 1, o número de pivôs acompanha de perto o número de variáveis que sofrem flip ou entram na base.
- **O tempo de parede cresce de forma ~quadrática:** nas subamostras pequenas (A) o tempo (0–0,5 s) é dominado pelo overhead de carregamento e parece linear, mas a execução completa (B) revela o termo **O(N'²)**: cada um dos ~Θ(N') pivôs custa O(N') (Seção 2.1), e a extrapolação quadrática da tabela (A) prevê algo da ordem de 2 a 3 mil segundos para N' ≈ 1,83 milhão — na mesma ordem dos 1.915 s medidos. Ou seja, **as iterações são lineares, mas o tempo do solver é O(N'²)**, exatamente como a Seção 2.1 antecipa.
- **Bottom-up sem cortes:** a PD média da carteira elegível já nasce abaixo de `pd_ref = 0,08` em todas as 12 subamostras (coluna "Cortes bottom-up" da tabela A, toda zerada); na base completa, a PD média pós-processamento permanece em 0,015221, bem abaixo do teto, indicando que o laço de corte também não foi acionado. Isso corrobora que o bottom-up quadrático só dispara na cauda desfavorável da distribuição de risco, que não ocorre nesta base.

O gráfico abaixo refere-se à varredura (A): à esquerda, iterações do Simplex em escala log-log comparadas às referências O(N) e O(N²) (as iterações acompanham a reta O(N)); à direita, tempo de execução no intervalo medido (até N' ≈ 25 mil), ainda na faixa dominada por overhead. A execução completa (B) estende a curva de tempo para o regime O(N'²) descrito acima.

![Gráfico de complexidade empírica vs. teórica](../../assets/grafico_complexidade.png)


## 3. Invariante do Laço

Uma **invariante do laço** é uma afirmação que é verdadeira:
- **antes** de o laço começar
- **no início de cada iteração**
- **depois** que o laço termina

O laço principal analisado é o laço de iterações do Simplex (Etapa 5), responsável por sucessivos pivoteamentos até atingir a otimalidade. Para esse laço, a invariante é:

> **A cada iteração, o tableau representa uma solução válida: todos os limites de empréstimo são respeitados e o lucro nunca diminui.**

## 4. As cinco condições que sempre devem ser verdade

**O que é `at_upper` e por que "flipar"?**

O código mantém uma lista chamada `at_upper` (linha 65) que marca quais clientes estão emprestando o valor máximo permitido. Quando um cliente é "flipado", o tableau para de guardar o valor absoluto do empréstimo `x` e passa a guardar `u - x`, ou seja, *quanto falta para chegar no teto*.

Isso pode parecer estranho à primeira vista, mas tem uma razão prática: o algoritmo Simplex só sabe lidar com variáveis que partem de zero. Se um cliente já está no limite máximo `u`, a variável "quanto falta para o teto" começa em zero, e o Simplex consegue trabalhar com ela normalmente.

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

- **Representabilidade:** I1 e I3 garantem que o tableau é uma representação fiel e legível do estado atual do problema. Sem elas, as operações matriciais não teriam semântica definida.
- **Admissibilidade:** I2 e I4 garantem que a solução representada é sempre viável, respeitando as restrições lineares (I2) e os limites individuais de empréstimo (I4). Uma solução viável a cada passo implica que, quando o algoritmo para, a solução final também é viável.
- **Progresso monótono:** I5 garante que o algoritmo não regride, ou seja, o lucro nunca cai. Combinada com a finitude do espaço de bases (há no máximo $\binom{n}{m}$ bases possíveis), I5 é a propriedade que sustenta o argumento de término.

Juntas, I1–I5 formam uma invariante **fechada sob as operações do algoritmo** (bound flip e pivotamento) e **suficiente para concluir corretude** no momento em que a condição de parada é atingida.

## 5. Prova Formal por Indução no Invariante do Laço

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

### 5.1 Inicialização: antes de o laço começar

O objetivo aqui é mostrar que, **antes de executar qualquer iteração** (ou seja, em `k = 0`), todas as cinco condições já são verdadeiras. Esse passo é necessário porque, sem um ponto de partida válido, os passos seguintes não têm base para se apoiar.

Na notação acadêmica, escrevemos simplesmente:

> **I(0) é verdade.**

No nosso Simplex, a inicialização acontece nas linhas 67 a 91. O estado inicial é:
- Todos os empréstimos valem zero → tableau em forma canônica com variáveis de folga (**I1** ✓)
- RHS inicial é `b`, que representa os limites das restrições, todos não-negativos (**I2** ✓)
- `at_upper` começa como `False` para todos, exceto os clientes com PD ≤ 0 que são flipados imediatamente, e o flip preserva I1 e I2 (**I3** ✓)
- Empréstimos em zero ou no limite máximo estão dentro de `[l_min, l_max]` (**I4** ✓)
- Lucro inicial Z ≥ 0, e o flip inicial só aumenta Z (**I5** ✓)

Portanto, **I1–I5 valem antes da primeira iteração.**

### 5.2 Manutenção: de k para k + 1

**Hipótese de indução:** suponha que, para algum $k \geq 0$ arbitrário, a invariante $I(k)$ é verdadeira, ou seja, I1, I2, I3, I4 e I5 valem simultaneamente no início da iteração $k$. Mostraremos que, após executar o corpo do laço, $I(k+1)$ também é verdadeira.

Na notação acadêmica:

> **Se I(k) é verdade e o laço não terminou, então I(k + 1) é verdade.**

O corpo do laço executa exatamente uma de duas operações. Analisamos cada caso:

**Caso 1: Bound flip** (o cliente vai direto para o limite máximo sem entrar na base)

As duas operações realizadas são:
- **(a)** ajuste do RHS: `tableau[:, -1] -= θ · tableau[:, entering]`, com `θ = u_j`
- **(b)** negação da coluna: `tableau[:, entering] *= -1`

Exemplo de intuição: se o Cliente B tem limite `u_B = 3.000` e seu coeficiente na restrição de PD é `0.02`, então o RHS da restrição cai de `0.08` para `0.08 - 3.000 × 0.02 = 0.02`. Como o ratio test verificou antes que `3.000 ≤ 0.08 / 0.02 = 4.0`, o RHS nunca fica negativo.

- **I1 mantida:** a operação (b) nega só a coluna da variável entrante, que é não-básica. As colunas das variáveis já na base, que formam uma submatriz identidade, não são tocadas. A estrutura canônica permanece.
- **I2 mantida:** para toda linha $i$ com $col[i] > 0$, o ratio test garantiu $\theta \leq \frac{\text{RHS}[i]}{col[i]}$, portanto $\text{RHS}[i] - \theta \cdot col[i] \geq 0$. Para linhas com $col[i] \leq 0$, o RHS só cresce. Nenhum RHS fica negativo.
- **I3 mantida:** a negação da coluna (b) e a inversão de `at_upper[entering]` ocorrem juntas. Como o mapeamento é $x_j = u_j - \bar{x}_j$ quando `at_upper[j] = True`, inverter a flag e negar a coluna simultaneamente preserva a correspondência entre o tableau e o valor real de empréstimo.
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

### 5.3 Término: depois que o laço termina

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

## 6. Simulação Passo a Passo

Vamos usar **3 clientes fictícios** para ilustrar. Cada cliente tem:
- `c[j]`: lucro unitário (coeficiente na função objetivo)
- `u[j]`: limite máximo de empréstimo (`l_max`)
- Uma restrição de PD (probabilidade de inadimplência)

```
Cliente A: lucro = 0.10, limite = 5.000
Cliente B: lucro = 0.07, limite = 3.000
Cliente C: lucro = 0.03, limite = 8.000
```

### 6.1 Estado inicial

**Código correspondente: linhas 67 a 72**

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

**Inicialização esperta (linhas 80 a 91):** antes de entrar no laço, o código olha se algum cliente pode ir direto para o limite máximo **sem prejudicar nenhuma restrição**. Clientes com coeficiente de PD ≤ 0 (ou seja, que *melhoram* a carteira) são elegíveis.

No nosso exemplo, o Cliente C tem coeficiente `-0.01` na restrição de PD, o que significa que ele *reduz* a PD média. O código o flipa imediatamente:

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

### 6.2 Iteração 1: Bound flip

**Código correspondente: linhas 104 a 129**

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

### 6.3 Iteração 2: Pivotamento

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

### 6.4 Fim do laço

```python
# linhas 106-108
neg_cols = np.where(obj_row < -tol)[0]
if len(neg_cols) == 0:
    break  # nenhum custo reduzido negativo → solução ótima
```

Nenhum cliente tem mais custo reduzido negativo. Aumentar qualquer empréstimo agora só piora ou não muda o lucro. O algoritmo para.

**Solução final:**
```
xA = 3.200   (dentro de [0, 5.000])  ✓
xB = 3.000   (no limite máximo)       ✓
xC = 8.000   (no limite máximo)       ✓
Z  = 770.00  (lucro total máximo)
```

**Como o código reconstrói os valores reais (linhas 146 a 156):**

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

## 7. Por que o laço sempre termina?

> **Atenção:** O argumento de **término** é independente do argumento de **corretude**. A invariante I1–I5 (especialmente I5) contribui para o término, mas a corretude da solução final é estabelecida separadamente pela condição de parada combinada com I2, I4 e o critério de otimalidade do Simplex (seção 5.3).

**Argumento principal: Regra de Bland elimina ciclagem**

O único cenário em que o Simplex poderia não terminar é a **ciclagem**: repetir indefinidamente a mesma sequência de bases sem progredir. A **Regra de Bland** (linha 109) impede isso com uma escolha determinística:
- Na seleção da variável entrante: sempre escolhe o **menor índice** com custo reduzido negativo (`neg_cols[0]`).
- No ratio test com empate: sempre escolhe a linha de **menor índice** (`candidate_rows[0]`).

Bland (1977) provou que essa regra garante que nenhuma base se repete, logo o algoritmo sempre termina em tempo finito, pois há no máximo $\binom{n+m}{m}$ bases distintas possíveis.

**Papel de I5 no término (caso não-degenerado)**

Em instâncias sem degeneração (em que $\theta > 0$ a cada passo), a condição I5 fornece um argumento de término mais simples: como $Z$ estritamente cresce a cada iteração e o conjunto de bases viáveis é finito, nenhuma base pode se repetir. Contudo, na presença de degeneração ($\theta = 0$), I5 não estritamente cresce e esse argumento não se sustenta, daí a necessidade da Regra de Bland.

**Salvaguarda numérica `max_iter` (linhas 99 a 102)**

Caso ocorra degeneração numérica severa em dados reais (por exemplo, erros de ponto flutuante acumulados), o algoritmo para com erro em vez de rodar infinitamente:

```python
if it > max_iter:
    raise RuntimeError("Numero maximo de iteracoes atingido (possivel ciclagem)")
```

## 8. Conclusão

Quando o laço para (nenhum custo reduzido negativo), as cinco condições da invariante garantem que:

1. **A solução é viável** — todos os empréstimos respeitam os limites e as restrições de PD.
2. **A solução é ótima** — nenhuma outra combinação de valores produziria mais lucro.
3. **A reconstrução via `at_upper` está correta** — independentemente de quem foi flipado, o valor real de `x[j]` é calculado corretamente nas linhas 146 a 156.

> **Resumindo com uma frase:** a invariante garante que em cada passo do Simplex a solução "faz sentido" (é viável e o lucro só cresce), e quando não há mais como melhorar, essa solução viável é também a melhor possível.

## Referências

- BERTSIMAS, D.; TSITSIKLIS, J. N. *Introduction to Linear Optimization*. Athena Scientific, 1997.
- BLAND, R. G. New finite pivoting rules for the simplex method. *Mathematics of Operations Research*, v. 2, n. 2, p. 103–107, 1977.
- MURTY, K. G. *Linear Programming*. Wiley, 1983.
