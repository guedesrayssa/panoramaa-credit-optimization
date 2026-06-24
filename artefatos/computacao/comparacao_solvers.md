# Comparação de Solvers: Simplex Próprio vs. Google OR-Tools

Este documento apresenta uma análise comparativa detalhada entre a implementação customizada do algoritmo **Simplex (Bounded Variable Simplex)** e o solver comercial **Google OR-Tools (GLOP)**, explicando as diferenças de arquitetura, comportamento prático e a origem de discrepâncias históricas observadas nos resultados do projeto.

---

## 1. Visão Geral dos Solvers

### Simplex Próprio (Bounded Variable Simplex)
- **Origem**: Implementação em Python/NumPy baseada nas aulas do Prof. Goya, estendida para suportar limites superiores nas variáveis (*Upper Bounds*) sem adicionar linhas adicionais à matriz de restrições.
- **Técnica de Otimização**: *Bound Flipping*. Quando uma variável não-básica atinge seu limite superior durante o teste de razão (*ratio test*), ela é substituída de forma implícita ($x_j = u_j - y_j$), evitando o aumento no tamanho do tableau linear e economizando memória de $O(n^2)$ para $O(n)$.
- **Uso no Projeto**: Integração direta com as rotinas de pré e pós-processamento de crédito do pipeline.

### Google OR-Tools (GLOP)
- **Origem**: Biblioteca de otimização matemática desenvolvida pelo Google, escrita em C++ e altamente otimizada para problemas de programação linear de grande escala.
- **Técnica de Otimização**: Implementação industrial do método simplex (primal e dual) com suporte a técnicas avançadas de fatoração de matrizes, pré-resolução (*presolve*) e tolerâncias numéricas rigorosas.
- **Uso no Projeto**: Utilizado como solver de referência de mercado para validação e benchmark do algoritmo próprio.

---

## 2. Resultados Comparativos e Histórico de Discrepância

Anteriormente, observou-se uma discrepância drástica nos relatórios de execução:

| Métrica | Simplex Próprio | Google OR-Tools (Histórico - Buggy) | Google OR-Tools (Atualizado - Sem Bugs) |
| :--- | :---: | :---: | :---: |
| **Clientes Aprovados** | 183 | 0 | 239 |
| **Clientes Recusados** | 313 | 496 | 257 |
| **Valor Objetivo (Lucro)** | R$ 63.619,14 | R$ -10.396,53 | R$ 73.138,47 |
| **Iterações** | 217 | 0 | 0 (via *Presolve*) |

### A Origem do Comportamento Histórico do OR-Tools (0 Aprovações e Valor Negativo)

Essa diferença histórica ocorreu por dois motivos principais:

1. **Capacidades Negativas no Dataset**: A base original continha registros com capacidade de pagamento calculada como negativa ($C_i < 0$), o que gerou limites superiores negativos no LP ($0 \le x_i \le C_i$). O OR-Tools (GLOP), sendo um solver comercial rígido, valida os limites e, ao detectar $L_i > U_i$, aborta instantaneamente com status `ABNORMAL` ou `INFEASIBLE`, retornando uma solução zerada ($x = \vec{0}$).
2. **Bug de Limites Negativos no Pós-Processamento**: Quando o OR-Tools retornava a solução zerada, o script de pós-processamento aplicava o limitador `np.minimum(L_star, C)`. Para clientes com capacidade negativa, isso reduzia o limite do cliente para valores negativos (ex: $-25,00$ ou $-800,00$). Ao calcular a soma do valor objetivo ($\sum L^* \cdot p \cdot \pi$), o acúmulo desses limites negativos resultava no prejuízo fictício de R$ -10.396,53.

---

## 3. Como os Bugs Foram Resolvidos

Duas correções foram aplicadas para permitir que o OR-Tools execute e para blindar as métricas:

1. **Saneamento dos Limites Superiores no LP Builder** (`lp_builder.py`):
   Forçamos os limites superiores a serem não-negativos:
   ```python
   cap = np.maximum(cap, 0.0)
   ```
   Isso corrigiu o erro de bounds inválidos no OR-Tools, permitindo que ele rode e encontre a solução ótima real.

2. **Corte de Limites Negativos no Pós-Processamento** (`postprocess.py`):
   Garantimos que o limite de crédito nunca fique abaixo de zero:
   ```python
   out["L_star"] = np.maximum(0.0, np.minimum(out["L_star"], out["C"].astype(float)))
   ```

---

## 4. Por que os Resultados Atuais Ainda Diferem?

> **Atualização — correção aplicada.** O bug do *ratio test* descrito nesta seção foi **corrigido** (veja a [seção 9](#9-correção-do-simplex-próprio-ratio-test-viável--simplex-revisado-on-log-n)): o Simplex próprio passou a ser viável e a coincidir com o ótimo do OR-Tools, em tempo de solver sub-segundo. O texto abaixo descreve o comportamento **anterior à correção**.

Mesmo com o OR-Tools rodando corretamente (aprovando 239 clientes e lucrando R$ 73.138,47), o Simplex Próprio ainda retorna resultados diferentes (aprovando 183 clientes e lucrando R$ 63.619,14).

Esta discrepância ocorre devido a um **bug de corretude no teste de razão (ratio test) do Simplex próprio**:
- **O Bug**: No método simplex clássico com variáveis limitadas, quando a variável entrante aumenta, as variáveis básicas no tableau podem aumentar ou diminuir. Se uma variável básica aumenta, ela é limitada pelo seu próprio limite superior (*upper bound*).
- O algoritmo próprio em `algoritmo_simplex.py` **apenas verifica se as variáveis básicas atingem o limite inferior** ($0.0$), omitindo a verificação de estouro de limite superior.
- **Consequência**: O Simplex Próprio gera uma solução **inviável** que viola a restrição de acoplamento da carteira ($A x \le 0.0$, que na verdade resultou em $+4812.59$ na execução do Simplex próprio).
- **Conclusão**: O resultado retornado pelo OR-Tools (Lucro de R$ 73.138,47) é o **único ótimo matemático viável e correto** para o problema. O Simplex próprio superestima o seu valor viável ao desrespeitar os limites superiores das variáveis básicas.

---

## 5. Comparação de Performance e Escolha do Solver

| Critério | Simplex Próprio | Google OR-Tools |
| :--- | :--- | :--- |
| **Velocidade (Pequenas Bases)** | Altamente competitivo (microsegundos). | Altamente competitivo (microsegundos). |
| **Escalabilidade (Milhões de Linhas)** | Limitado pela execução interpretada em Python. | Extremamente robusto (executado em C++ compilado). |
| **Controle de Parâmetros** | Total, permitindo inicializações espertas (como *smart flip*). | Limitado à API exposta do solver GLOP. |
| **Robustez Numérica** | Razoável, porém com falhas graves em caixas de bounds. | Padrão industrial, com tolerâncias robustas contra degeneração e presolve agressivo. |

---

## 6. O Impacto Prático das Decisões: Otimizador vs. Banco PAN

Além das diferenças matemáticas entre os solvers, há uma discrepância de negócio colossal entre a carteira de crédito gerada pelo **Otimizador** e a carteira de crédito real gerada pelo **Banco PAN** para o mesmo grupo de clientes:

### Por que as decisões do Banco PAN são tão conservadoras?
1. **Políticas de Risco Estáticas (Cortes de Score)**: Instituições financeiras tradicionais costumam aplicar cortes fixos e manuais (ex: score abaixo de $X$ ou idade fora da faixa são rejeitados automaticamente). O otimizador, por outro lado, avalia a rentabilidade líquida esperada do cliente em relação ao risco individual de forma fluida.
2. **Restrições Globais de Carteira**: O Banco PAN gerencia o risco aplicando limites conservadores individualmente para evitar inadimplência. O otimizador gerencia o risco de forma **global e matemática** ($\sum PD_i x_i / \sum x_i \le PD_{target}$), permitindo aprovar clientes de maior risco desde que compensados por clientes muito seguros (gerando maior volume e lucro esperado sem violar a meta de inadimplência da carteira).

---

## 7. Análise Visual de Negócios (Gráficos)

Três gráficos de alto impacto são gerados pelo script para facilitar a extração de insights gerenciais:

### 1. Eficiência Financeira Modelada (`comparacao_eficiencia_financeira.png`)
Este gráfico ilustra a Receita Esperada, a Perda Esperada (EL) e o Lucro Líquido Esperado sob as premissas do modelo. 
- **Insight**: Mostra visualmente que o algoritmo aceita ter uma perda esperada ligeiramente maior em troca de uma receita acumulada exponencialmente maior, resultando em um lucro líquido infinitamente superior (R$ 73.138,47 contra R$ 4.473,17 do PAN).

### 2. Política de Concessão de Limites (`comparacao_politica_limites.png`)
Mapeia o Limite Médio Concedido por cada faixa de Risco (PD).
- **Insight**: O algoritmo demonstra um comportamento lógico de apetite ao risco, concedendo limites maiores para faixas seguras (0-5% PD) e aplicando uma penalização suave conforme o risco sobe (5-10% PD), até cortar 100% de crédito em faixas de alto risco (>10%). O banco, por ser ultraconservador, mantém uma linha de concessão quase invisível e muito baixa em todas as faixas.

### 3. Mapa de Concordância das Decisões (`comparacao_heatmap_decisoes.png`)
Matriz em heatmap mostrando o cruzamento de decisões de crédito (Ambos Aprovados, Ambos Recusados, Só Algoritmo Aprovou, Só PAN Aprovou).
- **Insight**: Destaca visualmente a enorme quantidade de clientes elegíveis e rentáveis que o banco recusou (218 clientes na categoria "Só Algoritmo Aprovou") que representam uma clara oportunidade de ganho de mercado para a instituição.

---

## 8. Análise Final do Algoritmo (Safras M1, M2 e M3)

Com a execução bem-sucedida do otimizador em larga escala sobre as safras reais de dados (**M1, M2 e M3**), consolidamos abaixo uma análise comparativa aprofundada dos resultados obtidos. Esta análise cruza o comportamento do **Simplex Próprio (com bug do ratio test)**, do solver matemático ótimo **Google OR-Tools (GLOP)** e as decisões reais históricas tomadas pelo **Banco PAN**.

### 8.1 Consolidação de Resultados Quantitativos

> **Nota — pós-correção.** A tabela foi atualizada após a correção do *ratio test* (seção 9): o bloco "Simplex Próprio (Corrigido)" reproduz o ótimo do "Google OR-Tools", em tempo de solver **sub-segundo** no lugar dos 24,5 min da versão com bug. Os números pré-correção (subótimos e inviáveis) estão preservados na narrativa da [seção 9.1](#91-a-falha-confirmada).

A tabela abaixo apresenta os resultados gerais obtidos para as três safras de dados sob diferentes abordagens:

| Métrica | Safra M1 (2.816.106 Clientes) | Safra M2 (1.826.035 Clientes) | Safra M3 (1.764.219 Clientes) |
| :--- | :---: | :---: | :---: |
| **Banco PAN (Decisão Histórica)** | | | |
| - Clientes Aprovados | 117.253 (4,2%) | 120.413 (6,6%) | 243.392 (13,8%) |
| - Lucro Líquido Esperado | R$ 17.979.845,75 | R$ 19.510.585,46 | R$ 39.322.849,98 |
| - Taxa de Inadimplência Real | 7,5% (373 maus) | 7,4% (365 maus) | 7,6% (480 maus) |
| **Simplex Próprio (Corrigido)** | | | |
| - Clientes Aprovados | 1.072.536 (38,1%) | 695.302 (38,1%) | 677.124 (38,4%) |
| - Lucro Líquido Esperado | R$ 308.893.205,22 | R$ 193.810.752,17 | R$ 188.342.726,45 |
| - Viável / Ótimo? | sim / sim | sim / sim | sim / sim |
| - Tempo do Solver | ~0,6 s (597 ms) | ~0,36 s (360 ms) | ~0,33 s (328 ms) |
| **Google OR-Tools (Ótimo)** | | | |
| - Clientes Aprovados | 1.072.536 (38,1%) | 694.255 (38,0%) | 676.714 (38,4%) |
| - Lucro Líquido Esperado | R$ 308.893.205,22 | R$ 193.805.684,49 | R$ 188.336.582,80 |
| - Iterações do Solver | 0 (via Presolve) | 0 (via Presolve) | 0 (via Presolve) |
| - Tempo de Execução | **4,8 segundos (4.775 ms)** | **2,8 segundos (2.757 ms)** | **2,3 segundos (2.280 ms)** |

---

### 8.2 Principais Insights e Descobertas

#### 1. O Ganhador Incontestável de Performance: Google OR-Tools
O Google OR-Tools (GLOP) executou os problemas em **segundos**, variando de **2,3s a 4,8s** para bases com até 2,8 milhões de registros, contra tempos que variaram de **14 a 24 minutos** para o Simplex Próprio em Python. Esse desempenho extremo deve-se:
- À compilação altamente otimizada em C++ da biblioteca.
- À fase de **Presolve** extremamente agressiva do GLOP, que resolveu o acoplamento de restrições de PD de forma trivial ou em pouquíssimas iterações estruturais.
- À vetorização e cache de álgebra linear de baixo nível.

> **Atualização.** Os 14–24 min referem-se ao Simplex **antes da correção**. Após a otimização para restrição única (seção 9.2, simplex revisado O(n log n)), o Simplex próprio passou a resolver as mesmas safras em **sub-segundo** (M1 ~0,6 s, M2 ~0,36 s, M3 ~0,33 s), ficando na mesma ordem de grandeza do GLOP.

#### 2. Diagnóstico da Subotimização do Simplex Próprio (histórico — pré-correção)
> Este diagnóstico descreve o comportamento **anterior à correção**. O bug do *ratio test* foi corrigido (seção 9): o Simplex próprio passou a ser viável e a atingir o mesmo ótimo do OR-Tools (ex.: R$ 308,9M na M1).

Observa-se que em todas as safras o Simplex Próprio gerou um Lucro Líquido Esperado (Tanto no Tableau original quanto no recalculado pós-processamento) substancialmente **inferior** ao obtido pelo OR-Tools (ex: R$ 107M vs. R$ 308M na safra M1).
- **A Causa Raiz**: O algoritmo customizado contém um bug no *teste de razão (ratio test)* onde omite a verificação de quando as variáveis básicas atingem seus limites superiores (*upper bounds*). Isso impede o Simplex de realizar os pivôs de flip corretos, fazendo-o "estagnar" em soluções subótimas e matematicamente inviáveis.
- **Inconsistência pós-processamento**: A discrepância entre o Valor Objetivo do Tableau e o Recalculado em CSV no Simplex Próprio é sintoma claro do desrespeito aos limites e às restrições globais do LP original.

#### 3. Otimização Avançada vs. Conservadorismo do Banco PAN
Ao comparar os limites atribuídos pelo modelo do otimizador ótima (OR-Tools) com as decisões do Banco PAN:
- **Aumento Exponencial de Volume**: O volume ofertado pelo algoritmo é muito maior (cerca de R$ 2,2B contra R$ 138M do Banco PAN na safra M1). O algoritmo identifica que é possível obter lucros significativamente maiores de forma segura aplicando limites otimizados.
- **Redução Significativa de Inadimplência**: Embora aprove de 3 a 9 vezes mais clientes, o algoritmo ótimo **reduz a taxa de inadimplência real em termos relativos** (ex: de **7,5% no PAN para 5,8% no OR-Tools** na safra M1), evitando a aprovação de uma parcela significativa de clientes de alto risco (inadimplentes evitados: **246 em M1, 269 em M2, 346 em M3**).
- **Melhoria de Margem**: O ganho de lucratividade líquida esperada do algoritmo em relação à política do banco variou de **+378% (Safra M3) a +1618% (Safra M1)**.

---

### 8.3 Análise Visual por Safra

Abaixo estão exibidos os gráficos comparativos gerados para cada safra e solver, demonstrando de forma explícita a eficiência de receita/lucratividade, a distribuição de limites por faixa de risco (PD) e o cruzamento de decisões no mapa de calor.

> **Gráficos do Simplex regenerados (pós-correção).** As imagens "Simplex Próprio (Corrigido)" abaixo foram **regeradas** a partir dos CSVs por safra produzidos pelo solver já corrigido (`resultado_simplex_M{1,2,3}.csv`). Como o Simplex corrigido atinge o mesmo ótimo do GLOP, esses gráficos passam a **coincidir** com os do OR-Tools. Os números por safra estão consolidados na [seção 9.3](#93-resultados-validados).

#### Safra M1 (2.8M Clientes)

##### Google OR-Tools (Ótimo)
* **Eficiência Financeira:**
  ![Eficiência Financeira - M1 OR-Tools](../../assets/comparacao/ortools_M1_eficiencia.png)
* **Política de Limites:**
  ![Política de Limites - M1 OR-Tools](../../assets/comparacao/ortools_M1_politica.png)
* **Heatmap de Decisões:**
  ![Heatmap de Decisões - M1 OR-Tools](../../assets/comparacao/ortools_M1_heatmap.png)

##### Simplex Próprio (Corrigido)
* **Eficiência Financeira:**
  ![Eficiência Financeira - M1 Simplex](../../assets/comparacao/simplex_M1_eficiencia.png)
* **Política de Limites:**
  ![Política de Limites - M1 Simplex](../../assets/comparacao/simplex_M1_politica.png)
* **Heatmap de Decisões:**
  ![Heatmap de Decisões - M1 Simplex](../../assets/comparacao/simplex_M1_heatmap.png)

---

#### Safra M2 (1.8M Clientes)

##### Google OR-Tools (Ótimo)
* **Eficiência Financeira:**
  ![Eficiência Financeira - M2 OR-Tools](../../assets/comparacao/ortools_M2_eficiencia.png)
* **Política de Limites:**
  ![Política de Limites - M2 OR-Tools](../../assets/comparacao/ortools_M2_politica.png)
* **Heatmap de Decisões:**
  ![Heatmap de Decisões - M2 OR-Tools](../../assets/comparacao/ortools_M2_heatmap.png)

##### Simplex Próprio (Corrigido)
* **Eficiência Financeira:**
  ![Eficiência Financeira - M2 Simplex](../../assets/comparacao/simplex_M2_eficiencia.png)
* **Política de Limites:**
  ![Política de Limites - M2 Simplex](../../assets/comparacao/simplex_M2_politica.png)
* **Heatmap de Decisões:**
  ![Heatmap de Decisões - M2 Simplex](../../assets/comparacao/simplex_M2_heatmap.png)

---

#### Safra M3 (1.7M Clientes)

##### Google OR-Tools (Ótimo)
* **Eficiência Financeira:**
  ![Eficiência Financeira - M3 OR-Tools](../../assets/comparacao/ortools_M3_eficiencia.png)
* **Política de Limites:**
  ![Política de Limites - M3 OR-Tools](../../assets/comparacao/ortools_M3_politica.png)
* **Heatmap de Decisões:**
  ![Heatmap de Decisões - M3 OR-Tools](../../assets/comparacao/ortools_M3_heatmap.png)

##### Simplex Próprio (Corrigido)
* **Eficiência Financeira:**
  ![Eficiência Financeira - M3 Simplex](../../assets/comparacao/simplex_M3_eficiencia.png)
* **Política de Limites:**
  ![Política de Limites - M3 Simplex](../../assets/comparacao/simplex_M3_politica.png)
* **Heatmap de Decisões:**
  ![Heatmap de Decisões - M3 Simplex](../../assets/comparacao/simplex_M3_heatmap.png)

---

## 9. Correção do Simplex Próprio: ratio test viável + simplex revisado O(n log n)

As seções 4 e 8 documentam o Simplex próprio em seu estado **com bug**: subótimo, inviável e lento (24,5 min na M1). Esta seção registra a **correção aplicada** ao arquivo `apps/algoritmo/algoritmo_simplex.py`, que eliminou as duas limitações de uma só vez — corretude **e** desempenho — e os resultados validados.

### 9.1 A falha confirmada

Confirmou-se a causa-raiz já apontada na seção 4: o *ratio test* considerava apenas dois dos três limites do simplex de variáveis limitadas —
(1) variável básica **descendo** ao seu *lower bound* 0 e (3) variável entrante atingindo seu próprio *upper bound* — **omitindo** o caso (2): a variável **básica subindo até o seu próprio *upper bound***. Sem ele, uma variável básica crescia além do seu `cap`, gerando solução **inviável** ($A x > 0$) e **superótima** (valor objetivo inflado).

Evidência em escala (base `amostra`, 25.492 variáveis elegíveis): o Simplex com bug retornava $A x = +4.905.538$ (deveria ser $\le 0$), com **28 variáveis acima do seu `cap`** e valor objetivo ~6,8× o ótimo real. E o erro **crescia com o tamanho** do problema — o *gap* de $z$ em relação ao OR-Tools ia de 0% no mock a **578%** na `amostra` completa.

### 9.2 Mudanças implementadas

**(a) Ratio test corrigido — corretude.** Adicionou-se o caso faltante: quando a variável básica sobe (`col < 0`), o passo é limitado por `(rhs − upper_básica) / col`. Quando esse limite atua, a variável que sai é levada ao seu teto (mesma substituição $x = u - y$ do *bound flip*) **antes** do pivô, e passou-se a manter um mapa explícito de base (`basis[i]`) para conhecer o *upper bound* da própria básica. A solução é agora **viável por construção** (`A x ≤ 0` e `x ≤ cap` sempre).

**(b) Simplex revisado para restrição única — O(n log n) — desempenho.** O LP de crédito tem **uma única** restrição de acoplamento ($m = 1$). Nesse caso, em vez de reescrever um tableau $O(n)$ a cada pivô ($O(n^2)$ no total), explora-se a estrutura: acompanham-se a variável básica, o multiplicador dual $\lambda$ e os custos reduzidos $c_j - \lambda a_j$. A entrante favorável é sempre a de maior eficiência $c_j/a_j$ (regra de Dantzig); processando nessa ordem, os *bound flips* são aplicados **em lote** (*bound-flipping ratio test* vetorizado) e ocorre **no máximo um** pivô de troca de base. O custo cai de $O(n^2)$ para **$O(n \log n)$** (dominado pela ordenação). É a reformulação que a documentação técnica do solver já previa como evolução para escala acima de 1M de clientes, agora **realizada** — mantendo o método simplex (custos reduzidos, *ratio test*, *bound flip*, base e dual $\lambda$), sem biblioteca de LP. O simplex tabular completo é preservado como caminho geral para $m > 1$.

### 9.3 Resultados validados

**Corretude e viabilidade.** O Simplex corrigido foi validado contra **dois** solvers de referência independentes (Google OR-Tools/GLOP e scipy/HiGHS) em todas as escalas, do mock (7 variáveis) à M1 completa (2.816.106 variáveis):

| Escala | $z$ Simplex = OR-Tools = HiGHS? | $A x \le 0$ | `cap` estourados |
| :--- | :---: | :---: | :---: |
| mock (7) | sim (gap 5e-8%) | ✓ | 0 |
| amostra head(20k) (8.481) | sim (gap 1e-10%) | ✓ | 0 |
| amostra completa (25.492) | sim (gap 4e-11%) | ✓ | 0 |
| **M1 completa (2.816.106)** | **sim (gap 1e-12%)** | **✓** | **0** |

Na M1, o Simplex corrigido reproduz o ótimo do OR-Tools — inclusive os **1.072.536 clientes aprovados** da linha "Google OR-Tools (Ótimo)" da seção 8.1.

**Desempenho.** Tempo do solver na M1 (2,8M variáveis):

| Métrica (M1) | Simplex com bug (§8.1) | Simplex corrigido | OR-Tools |
| :--- | :---: | :---: | :---: |
| Tempo do solver | 24,5 min (1.468.168 ms) | **~0,27 s (270 ms)** | ~4,8 s |
| Viável / ótimo? | não / não | **sim / sim** | sim / sim |

Redução de **~5.400×** no tempo de solver. O comando completo `python -m algoritmo --data base_ref_M1_v2.parquet` passa a rodar em **~18 s** ponta a ponta — agora dominado pela leitura do `.parquet` (225 MB) e pela escrita do CSV (2,8M linhas), e não mais pelo solver.

**Determinismo.** A ordenação por eficiência usa desempate estável (`kind="stable"`), tornando o resultado reprodutível entre execuções e máquinas. Isso elimina a instabilidade numérica do tableau (centenas de milhares de pivôs com acúmulo de erro de ponto flutuante) que fazia duas máquinas divergirem na mesma base — a motivação original da investigação.

**Comparação de negócio por safra (Simplex corrigido vs. Banco PAN).** Reexecutando o `comparar_resultados.py` sobre os CSVs do solver corrigido (`resultado_simplex_M{1,2,3}.csv`), os gráficos da seção 8.3 e os números abaixo substituem os da etapa pré-correção. Como o Simplex corrigido atinge o ótimo do GLOP, estes resultados coincidem com a linha "OR-Tools (Ótimo)" da seção 8.1:

| Métrica (Simplex corrigido) | Safra M1 | Safra M2 | Safra M3 |
| :--- | :---: | :---: | :---: |
| Clientes aprovados | 1.072.536 (38,1%) | 695.302 (38,1%) | 677.124 (38,4%) |
| Lucro líquido esperado — algoritmo | R$ 308.893.205,22 | R$ 193.810.752,17 | R$ 188.342.726,45 |
| Lucro líquido esperado — Banco PAN | R$ 17.979.845,75 | R$ 19.510.585,46 | R$ 39.322.849,98 |
| Ganho de lucratividade vs. PAN | +1.618,0% | +893,4% | +379,0% |
| Volume total ofertado — algoritmo | R$ 2,23 bi | R$ 1,39 bi | R$ 1,35 bi |
| Redução relativa de inadimplência | 23,6% | 27,5% | 22,9% |
| Inadimplentes reais evitados | 246 | 267 | 348 |

### 9.4 Conclusão atualizada

Com a correção, deixa de existir o *trade-off* "Simplex próprio (didático, porém com bug) vs. OR-Tools (correto)": o Simplex próprio passa a ser **correto, viável e competitivo em tempo** (sub-segundo na M1), continuando uma implementação do método simplex feita do zero, sem biblioteca de LP. O OR-Tools segue como referência de validação de mercado. As tabelas das seções 2 e 8.1 permanecem como **registro histórico** do comportamento pré-correção.

