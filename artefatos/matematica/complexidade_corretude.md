# Análise de Complexidade e Corretude do Algoritmo de Otimização de Limites de Crédito
---

## Sumário

1. [Descrição do Algoritmo](#1-descrição-do-algoritmo)
2. [Análise de Complexidade](#2-análise-de-complexidade)
   - 2.1 [Identificação das Etapas Dominantes](#21-identificação-das-etapas-dominantes)
   - 2.2 [Melhor Caso](#22-melhor-caso)
   - 2.3 [Pior Caso](#23-pior-caso)
   - 2.4 [Resumo da Complexidade](#24-resumo-da-complexidade)
   - 2.5 [Benchmark Empírico com Dados Reais](#25-benchmark-empírico-com-dados-reais)
3. [Análise de Corretude](#3-análise-de-corretude)
   - 3.1 [Identificação do Laço Principal](#31-identificação-do-laço-principal)
   - 3.2 [Invariante do Laço](#32-invariante-do-laço)
   - 3.3 [Demonstração por Indução](#33-demonstração-por-indução)
   - 3.4 [Terminação](#34-terminação)
   - 3.5 [Conclusão da Corretude](#35-conclusão-da-corretude)

---

## 1. Descrição do Algoritmo

O algoritmo está dividido em quatro módulos — `preprocess.py`, `lp_builder.py`, `algoritmo_simplex.py` e `postprocess.py` —, orquestrados por `main.py`. Um ponto importante para a leitura das seções seguintes: a construção da função objetivo e das restrições **não** é feita por um laço explícito sobre os clientes. Ela é vetorizada com `pandas`/`numpy`, aplicando as mesmas operações elemento a elemento sobre as N linhas do DataFrame — o que é semanticamente equivalente a iterar `i = 1..N`, mas sem um laço Python literal. O único laço sequencial e *stateful* de todo o pipeline está no pós-processamento (corte bottom-up por PD média), e é ele que será analisado na Seção 3.

A seguir, cada etapa é descrita em prosa, na ordem em que ocorre, seguida do pseudocódigo consolidado.

**Etapa 1 — Pré-filtragem de elegibilidade (R1)**, em `preprocess.py`: se a flag `flag_enabled` estiver ativa, remove do DataFrame todas as linhas em que `flag_filtros == 1`.

**Etapa 2 — Recalibração de PD e cálculo de atributos derivados**, também em `preprocess.py`, aplicada de forma vetorizada às N linhas restantes:
- `PD_i` é obtido recalibrando `pd_produto_i` por busca em uma tabela fixa de faixas (seção 5.1.2 da modelagem);
- `p_i` é o score de propensão ao contrato, limitado ao intervalo [0, 1] (`clip`);
- `C_i` é a capacidade de pagamento do cliente;
- `alpha_i` é o multiplicador de alavancagem de risco, obtido a partir de faixas fixas de PD (seção 5.1.3).

**Etapa 3 — Filtro de consistência e de retorno esperado positivo (R1, seção 5.1.4)**, fechando `preprocess.py`: descarta linhas com `PD`, `p` ou `C` ausentes e calcula `pi_unit_i = T·r·u − PD_i·lgd`; mantém apenas os clientes com `pi_unit_i > 0`. O resultado é `df_s`, com **N' ≤ N** clientes elegíveis.

**Etapa 4 — Construção do problema LP**, em `lp_builder.py`, vetorizada sobre as N' linhas de `df_s`:
- coeficientes da função objetivo (maximização): `c_i = p_i · pi_unit_i`;
- limite superior de cada variável (R3/R4): `cap_i = min(alpha_i · C_i, l_max)`, usado em `bounds_i = (0, cap_i)` — o lower bound 0 corresponde a R2;
- restrição única de acoplamento de carteira (R5): `A = [PD_1 − pd_fin_ref, …, PD_N' − pd_fin_ref]` (matriz 1 × N') e `b = [0]`.
- Se N' = 0, a função retorna `None` e o `main` encerra sem chamar o solver.

**Etapa 5 — Chamada ao solver LP**, em `algoritmo_simplex.py`: resolve `(x*, z) = simplex(c, A, b, bounds, max_iter = 3·N')`. Trata-se de um Simplex tabular com suporte a *bounded variables* — variáveis que atingiriam seu limite superior antes de qualquer variável básica sair da base são "flipadas" (substituição `x_j = u_j − y_j`), o que evita adicionar linhas à matriz `A`. A escolha de coluna/linha de pivô segue uma regra de pivoteamento anti-ciclagem, garantindo terminação finita sem ciclagem.

**Etapa 6 — Pós-processamento e discretização**, em `postprocess.py`:
1. `L_star_i = x*_i` (solução bruta do solver);
2. zera `L_star_i` quando `0 < L_star_i < l_min` (piso de limite);
3. limita `L_star_i` a `C_i` (nunca excede a capacidade de pagamento);
4. arredonda `L_star_i` para o múltiplo de R$ 50 mais próximo, recuando para o múltiplo inferior caso o arredondamento ultrapasse `C_i`;
5. reaplica o piso `l_min`;
6. **laço de corte bottom-up**: se a PD média da carteira ofertada (`L_star ≥ l_min`) exceder `pd_ref`, os clientes ofertados são ordenados por PD decrescente **uma única vez** (`sort_values`) e o laço percorre essa ordem fixa, zerando um cliente por vez (do maior para o menor PD) e recalculando o filtro de ofertados e a PD média a cada remoção, até que a média volte a ficar ≤ `pd_ref`;
7. recalcula `z_final = Σ Lᵢ* · pᵢ · piᵢ` sobre a carteira final.

```mermaid
flowchart TD
    A["Etapas 1–3 — preprocess.py\nFiltra flag_filtros, recalibra PD,\nderiva p, C, alpha e pi_unit;\nmantém apenas pi_unit > 0 → df_s (N')"] --> B{"N' = 0 ?"}
    B -- sim --> Z["Retorna 'nenhum cliente elegível'\n(sem chamar o solver)"]
    B -- não --> C["Etapa 4 — lp_builder.py\nMonta c, cap, bounds (R2–R4)\ne restrição única A, b (R5)"]
    C --> D["Etapa 5 — algoritmo_simplex.py\nResolve o LP: (x*, z) = simplex(c, A, b, bounds)"]
    D --> E["Etapa 6 — postprocess.py\nAplica piso l_min, limita por C,\narredonda para múltiplo de 50"]
    E --> F["Laço de corte bottom-up:\nremove o cliente de maior PD\nenquanto média(PD ofertada) > pd_ref"]
    F --> G["Recalcula z_final\nRetorna {L*_i}, z_final, PD média"]
```

---

## 2. Análise de Complexidade

Seja **N** o número de clientes na base de entrada e **N' ≤ N** o número de clientes que sobrevivem ao pré-processamento (Etapas 1–3) e chegam ao solver.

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
| Pós-processamento — piso, cap por `C`, arredondamento | Operações vetorizadas sobre N' linhas | O(N') |
| Pós-processamento — laço de corte bottom-up por PD | Até N' iterações; cada iteração refaz o filtro `out[out["L_star"] >= l_min]` e recalcula a média (O(N') cada) | O(N'²) (pior caso) |

> **Observação sobre o laço bottom-up.** A ordem de remoção é obtida com uma única ordenação por PD (`sort_values`); o custo O(N'²) vem do refiltro dos ofertados e do recálculo da média sobre toda a carteira a cada remoção (O(N') por iteração), e não de reencontrar o maior PD.

A etapa do solver é, em tese, a candidata natural a dominar — mas, nesta implementação, ela é limitada explicitamente por `max_iter = len(df_s) * 3` (linha 59 de `main.py`), com cada pivô custando O(N') (apenas m+1 = 2 linhas do tableau são atualizadas). Isso a coloca em **O(N'²)**, na mesma ordem do laço de corte bottom-up do pós-processamento — que recalcula um filtro e uma média sobre toda a carteira a cada cliente removido. Assim, **as duas etapas potencialmente quadráticas (solver e corte bottom-up) co-dominam** o custo total; as demais etapas são lineares e não competem assintoticamente.

Vale uma observação sobre a diferença entre as duas: o Simplex está limitado de forma artificial pelo `max_iter`, enquanto o laço bottom-up acompanha a distribuição real de PD da carteira. Por isso, ainda que ambos sejam O(N'²), entendemos o bottom-up como o dominante na prática e o que de fato se observa ao rodar o algoritmo — e é justamente esse laço, e não o solver, que escolhemos para a prova de corretude da Seção 3.

Antes do laço principal, o Simplex faz uma pré-passagem O(N') (linhas 80–91 de `algoritmo_simplex.py`) que já fixa no limite superior os clientes com PD abaixo da referência financeira (`a_j = PD_j − pd_fin_ref ≤ 0`), sem pressionar a restrição R5. Com parte das variáveis já resolvida na entrada, o número de iterações efetivas costuma ficar bem abaixo do teto `max_iter = 3·N'`, o que sustenta o comportamento próximo de linear do caso médio (Seção 2.4).

---

### 2.2 Melhor Caso

Ao analisar o melhor caso, percebemos que existem dois cenários distintos que levam ao menor esforço computacional, e vale separá-los.

**(a) Solver não é executado.** Aqui, **todos os N clientes são eliminados nas Etapas 1–3** — seja porque `flag_filtros = 1` para todos (quando `--flag_enabled` está ativo), seja porque nenhum cliente possui `pi_unit = T·r·u − PD·lgd > 0`. Esse segundo gatilho tem um significado direto no problema de crédito: a receita esperada do contrato (`T·r·u`) não chega a cobrir a perda esperada (`PD·lgd`) de nenhum cliente, ou seja, não há ninguém com retorno positivo para ofertar. Nessas condições, `df_s` fica vazio, `build_lp` retorna `None` (linhas 5–6 de `lp_builder.py`) e o `main` interrompe a execução **sem chamar o solver e sem executar o pós-processamento** (linhas 55–57 de `main.py`). Apenas as filtragens e recalibrações (Etapas 1–3), todas vetorizadas em O(N), são executadas.

**(b) Solver é executado, mas de forma trivial.** Mesmo com N' > 0, ainda podemos estar no melhor caso assintótico se duas coisas acontecerem: a solução inicial viável do Simplex já for ótima (com m = 1 restrição e os limites superiores folgados, a base inicial pode já satisfazer o critério de otimalidade sem precisar de pivôs adicionais), e a PD média da carteira ofertada já nascer menor ou igual a `pd_ref`, de modo que o laço de corte bottom-up não remova nenhum cliente. Nesse cenário, todas as etapas — inclusive solver e pós-processamento — são percorridas uma única vez, de forma linear ou vetorizada.

Nos dois cenários o limite inferior é o mesmo, **Ω(N)**, mas eles representam situações bem diferentes: o cenário (a) descreve uma base sem clientes lucrativos, enquanto o (b) descreve uma carteira saudável, em que a PD média já respeita o teto e o problema é resolvido sem trabalho extra.

**Complexidade do melhor caso:** $\Omega(N)$

---

### 2.3 Pior Caso

No pior caso, **nenhum cliente é eliminado nas Etapas 1–3** (N' = N): todos passam pelo filtro de `flag_filtros`, todos têm `PD`, `p`, `C` válidos e todos têm `pi_unit > 0`. O problema entregue ao solver tem, portanto, o tamanho máximo possível (N variáveis, m = 1 restrição de acoplamento R5).

- A montagem do LP (Etapa 4) custa O(N).
- O Simplex tabular com *bounded variables* tem, neste código, m = 1 e total = N + 1 variáveis (originais + slack). Cada iteração realiza um pivô que atualiza (m+1) = 2 linhas × (total+1) colunas, custando O(N); o número de iterações é explicitamente limitado a `max_iter = 3·N`. Logo o custo do solver é **O(N · N) = O(N²)**, já que a regra de pivoteamento anti-ciclagem previne ciclos e o `max_iter` impõe um teto explícito de O(N) iterações.
- No pós-processamento, se a PD média da carteira ofertada exceder `pd_ref`, o laço de corte bottom-up (linhas 38–43 de `postprocess.py`) pode remover, um a um, até N clientes — em cada iteração refazendo o filtro `out[out["L_star"] >= l_min]` e recalculando `pd_media` sobre toda a carteira, ambos O(N). Isso resulta em **O(N · N) = O(N²)**.

Um ponto que vale detalhar é como as restrições R3/R4 influenciam o esforço do solver. Elas não aparecem como linhas da matriz `A`, e sim como o limite superior de cada variável (`cap_i = min(alpha_i · C_i, l_max)`). No Simplex com *bounded variables*, toda variável que atingiria seu teto antes de uma variável básica sair da base sofre um *flip* (a substituição `x_j = u_j − y_j`). O cenário mais custoso ocorre quando muitos desses limites `cap_i` estão saturados — ou seja, clientes com alta capacidade `C_i` e `alpha_i`, encostando em `l_max`. Cada flip é um evento adicional de pivoteamento, o que empurra o número de iterações em direção ao teto `max_iter = 3·N`. Em resumo: R3/R4 próximas do teto não mudam a ordem **O(N²)**, mas maximizam a constante dentro dela, e é exatamente essa a configuração que esgota a margem de `max_iter`.

A complexidade total é dominada conjuntamente pelo Simplex e pelo laço de corte bottom-up, ambos O(N²); as demais etapas (O(N)) não alteram a ordem de grandeza.

**Complexidade do pior caso:** $O(N^2)$

---

### 2.4 Resumo da Complexidade

| Caso | Cenário | Notação |
|---|---|---|
| Melhor caso | Dois regimes levam ao menor esforço: (a) `df_s` vazio (todos eliminados em R1/`pi_unit ≤ 0`), e solver e pós-processamento não são executados; ou (b) carteira saudável (N' > 0), em que o solver resolve sem iterações extras e a PD média já respeita `pd_ref`, de modo que o bottom-up não corta nenhum cliente | $\Omega(N)$ |
| Pior caso | Todos os N clientes são elegíveis (N' = N), o Simplex consome toda a margem de `max_iter = 3N` e o corte bottom-up remove quase todos os clientes um a um | $O(N^2)$ |
| Caso médio | Empiricamente próximo de **Θ(N)**. Dois motivos sustentam isso: (i) o Simplex resolve problemas práticos em um número de iterações da ordem de m a m·log N — e como aqui m = 1, isso costuma ser um número praticamente constante de pivôs, deixando o solver efetivamente linear em N; (ii) o laço bottom-up só degrada para Θ(N²) quando a PD média nasce bem acima de `pd_ref` e exige remover uma fração de Θ(N) clientes, o que é raro em bases saudáveis, onde a maioria já respeita o teto. A degradação para Θ(N²) aparece apenas nessa cauda desfavorável | Θ(N) típico, Θ(N²) na cauda |

---

### 2.5 Benchmark Empírico com Dados Reais

Para corroborar a análise teórica, executamos o pipeline completo sobre 12 subamostras aleatórias da base real `amostra.parquet` (129.024 registros), com tamanhos de N distribuídos em escala logarítmica de 500 a 129.024. Em cada rodada instrumentamos o Simplex para contar o número exato de pivôs realizados e o laço bottom-up para contar o número de clientes removidos.

**Resultados:**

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

**Observações:**

- **Expoente empírico do Simplex ≈ 1,02**: ajustando uma reta em escala log-log sobre os pares (N', iterações), obtém-se inclinação de 1,02 — ou seja, o crescimento é praticamente linear em N', confirmando o caso médio Θ(N) documentado na seção 2.4.
- **Bottom-up com 0 cortes em todos os pontos**: a PD média da carteira elegível (calculada após o pré-processamento) já nasceu abaixo de `pd_ref = 0,08` em toda a base. Isso corrobora a observação de que o laço bottom-up quadrático só é ativado na cauda desfavorável da distribuição de risco, que não ocorre nesta base.
- **Tempo sub-linear até N' ≈ 5.000**: para subamostras menores, o tempo de parede (~0,00–0,07 s) é dominado pelo overhead de carregamento, com o Simplex terminando em milissegundos. A partir de N' > 5.000, o crescimento do tempo acompanha o ajuste linear.

O gráfico abaixo apresenta os dois painéis do benchmark: à esquerda, iterações do Simplex em escala log-log comparadas às referências O(N) e O(N²); à direita, tempo de execução com ajuste linear e quadrático sobrepostos.

![Gráfico de complexidade empírica vs. teórica](../../assets/grafico_complexidade.png)

---

## 3. Análise de Corretude

### 3.1 Identificação do Laço Principal

> **[PLACEHOLDER]** Identifique o laço principal do algoritmo que será analisado. Em geral, é o loop que itera sobre os N clientes para construir a função objetivo e as restrições. Apresente o trecho de código (ou pseudocódigo) correspondente e indique:
> - Qual é a variável de controle do laço (ex: índice `i`, iterando de 1 a N)?
> - O que é computado/acumulado a cada iteração?
> - Quais estruturas de dados são atualizadas (ex: vetor de coeficientes, matriz de restrições)?
>
> ```python
> # [PLACEHOLDER] — Cole aqui o trecho real de código do laço principal
> for i in range(N):
>     # construção da função objetivo e restrições para o cliente i
>     ...
> ```

---

### 3.2 Invariante do Laço

> **[PLACEHOLDER]** Enuncie formalmente o invariante do laço. O invariante é uma propriedade que deve ser verdadeira:
> - **Antes** da primeira iteração (inicialização)
> - **Após cada iteração** k (manutenção)
> - **Ao final do laço** (útil para provar corretude)
>
> Estruture o invariante de forma a capturar que, após processar os primeiros `k` clientes, o subproblema de otimização construído até aquele ponto é consistente com as restrições R1–R5 para esses k clientes.
>
> **Exemplo de enunciado esperado:**
> "Ao final da k-ésima iteração do laço principal, o subproblema LP construído contém exatamente as variáveis de decisão $(L_i, x_i)$ e os coeficientes da função objetivo $p_i \cdot \pi_i$ para todo $i \leq k$, e todas as restrições R2–R5 relativas aos clientes $1, \ldots, k$ estão corretamente representadas na matriz de restrições."
>
> **Invariante formal:**
>
> $$I(k): \text{[escrever a propriedade matemática formal aqui]}$$
>
> **Justificativa:** explique por que essa propriedade é semanticamente relevante para o problema de crédito — ou seja, por que manter essa propriedade ao longo do laço garante que, ao final, o problema entregue ao solver representa fielmente o modelo de otimização descrito na modelagem matemática.

---

### 3.3 Demonstração por Indução

#### Base da Indução (k = 0)

> **[PLACEHOLDER]** Demonstre que o invariante vale antes da primeira iteração, ou seja, para k = 0.
> - Antes de qualquer cliente ser processado, a função objetivo está vazia (soma zero), a matriz de restrições é vazia e nenhuma variável de decisão foi criada.
> - Mostre que I(0) é trivialmente verdadeiro nesse estado inicial.
>
> **Demonstração:**
> [Escrever aqui]

#### Passo Indutivo (k → k+1)

> **[PLACEHOLDER]** Assuma que o invariante I(k) vale após k iterações (hipótese de indução). Demonstre que, após a (k+1)-ésima iteração, I(k+1) também vale.
>
> Para isso, analise o que acontece na iteração k+1:
> 1. O cliente k+1 é verificado contra R1 (`flag_filtros`). Se inelegível, nenhuma variável é criada — mostrar que I(k+1) ainda vale.
> 2. Se elegível, as variáveis $(L_{k+1}, x_{k+1})$ são criadas, o coeficiente $p_{k+1} \cdot \pi_{k+1}$ é adicionado à função objetivo, e as restrições R2–R5 relativas ao cliente k+1 são acrescentadas à matriz.
> 3. Mostre que o estado resultante satisfaz I(k+1).
>
> **Demonstração:**
> [Escrever aqui]

---

### 3.4 Terminação

> **[PLACEHOLDER]** Demonstre que o laço termina. Apresente uma função de progresso (também chamada de variante ou função de limitante) que:
> - É um inteiro não-negativo ao início de cada iteração.
> - Decresce estritamente a cada iteração.
> - Não pode decrescer indefinidamente, logo o laço para.
>
> **Exemplo esperado:** "A variante é $N - k$, onde $k$ é o índice corrente. A cada iteração, $k$ incrementa de 1, portanto $N - k$ decresce de 1. Como $N$ é finito e $k$ começa em 0, o laço termina após exatamente $N$ iterações."
>
> **Demonstração:**
> [Escrever aqui]

---

### 3.5 Conclusão da Corretude

> **[PLACEHOLDER]** Una os três passos anteriores em um argumento final de corretude. A estrutura esperada é:
>
> 1. O invariante I(k) vale para k = 0 (base).
> 2. Se I(k) vale, então I(k+1) vale (passo indutivo).
> 3. O laço termina após N iterações (terminação).
> 4. Portanto, I(N) vale ao final do laço.
> 5. I(N) implica que o problema LP entregue ao solver representa corretamente o modelo de otimização descrito nas seções 5 e 6 da modelagem matemática — função objetivo e restrições R1–R5 — para todos os N clientes.
> 6. Dado que o solver LP encontra a solução ótima do problema (ou declara inviabilidade), e o pós-processamento apenas discretiza os valores sem violar as restrições, o algoritmo completo é **correto**.
>
> **Conclusão:**
> [Escrever aqui]
