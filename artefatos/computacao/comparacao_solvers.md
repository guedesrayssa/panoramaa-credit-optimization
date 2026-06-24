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
