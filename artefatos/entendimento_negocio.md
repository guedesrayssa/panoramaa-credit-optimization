# Entendimento do Negócio
___
 O projeto desenvolvido em parceria com o Banco Pan tem como objetivo é desenvolver um modelo de otimização linear, cujo desafio consiste em criar uma solução para determinar, de forma ótima, os limites de crédito pré-aprovados, considerando critérios de risco, retorno e capacidade de pagamento.

Atualmente, o processo de aprovação de limites pré-aprovados de crédito tanto no mercado e o banco utilizam matrizes de risco formuladas empiricamente, além de outros metodos, por analistas de políticas de crédito, o que confere uma altíssima subjetividade à tomada de decisão.

A solução proposta consiste no desenvolvimento de um sistema automatizado que integra algoritmos de Pesquisa Operacional para realizar a alocação inteligente de limites pré-aprovados de cartão de crédito, processar os dados de perfil dos clientes e regras de negócio em um modelo matemático linear e disponibilizar o motor de decisão (preferencialmente estruturado em Python) para integração com os sistemas e motores internos de concessão do banco.

Esse sistema permitirá um balanceamento mais eficiente entre a rentabilidade esperada e o risco da carteira, a redução da subjetividade analítica e das perdas com inadimplência financeira, o aumento da assertividade das ofertas em relação à capacidade real de pagamento dos correntistas e a geração de sugestões de limites estruturados para a tomada de decisão estratégica das áreas de risco e Data Science da instituição

### Artefatos Desenvolvidos

* **1. Matriz de Avaliação de Valor**
  Estruturada com base na estratégia do Oceano Azul, essa matriz destaca os atributos mais relevantes para o cliente e orienta decisões estratégicas por meio das ações de **reduzir**, **eliminar**, **aumentar** e **criar**.

* **2. Matriz de Riscos**
  Apresenta os principais riscos identificados no projeto, incluindo suas respectivas classificações e as justificativas que fundamentam cada avaliação.

* **3. Canvas de Proposta de Valor**
  Detalha as dores atuais do cliente e explicita os ganhos esperados com a implementação da solução proposta, evidenciando a relação entre problema e valor entregue.

* **4. Análise Financeira do Projeto**
  Apresenta uma ánalise preliminar financeira da solução proposta, detalhando investimento inicial, custos operacionais anuais, benefícios ecônomicos estimados e calculo de ROI.

---

## 1. Matriz de Avaliação de Valor — Oceano Azul

### 1.1. Curva de Valor

A Curva de Valor a seguir sintetiza graficamente a comparação entre as três abordagens. O eixo horizontal representa os 8 atributos definidos e o eixo vertical a intensidade de entrega de cada atributo (escala 1–5). A divergência acentuada entre a curva da solução proposta (azul) e as demais evidencia a inovação de valor alcançada.

<div align="center">

<sup>Figura 1: Curva de Valor — Comparação entre Abordagens de Concessão de Crédito</sup>

<img src="assets/CurvaDeValor.png" width="600" alt="Curva de Valor comparando Prática Tradicional, Regras Fixas e Solução Proposta"/>

<br>

<div align="left" style="display: inline-block; text-align: left;">
<b>Legenda:</b><br>
<b>A1</b> - Subjetividade Decisória<br>
<b>A2</b> - Controle de Risco da Carteira<br>
<b>A3</b> - Explicabilidade e Governança<br>
<b>A4</b> - Agilidade de Atualização<br>
<b>A5</b> - Personalização do Limite<br>
<b>A6</b> - Retorno Ajustado ao Risco<br>
<b>A7</b> - Escalabilidade Operacional<br>
<b>A8</b> - Aderência à Capacidade de Pagamento<br>
</div>
<br><br>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

**Análise da Curva:** A curva da solução proposta (azul) apresenta formato claramente divergente em relação às práticas tradicional (coral) e de regras fixas (cinza). Os pontos de maior diferenciação concentram-se em Agilidade de Atualização (A4), Personalização do Limite (A5) e Aderência à Capacidade de Pagamento (A8) — atributos onde as abordagens vigentes entregam valor mínimo. Em contrapartida, a Subjetividade Decisória (A1) é o único atributo onde a solução proposta registra o menor valor, o que é desejável, pois indica a eliminação de vieses humanos do processo.

### 1.2. Contexto e Comparação

A Estratégia do Oceano Azul, proposta por W. Chan Kim e Renée Mauborgne (2005), fundamenta-se na premissa de que organizações podem romper o *trade-off* entre diferenciação e baixo custo, criando novos espaços de mercado onde a concorrência se torna irrelevante. A Matriz de Avaliação de Valor (ou Curva de Valor) é a ferramenta gráfica central dessa estratégia, comparando visualmente os fatores de competição entre abordagens concorrentes.

No contexto do projeto de otimização de limites de crédito do Banco Pan, a comparação é realizada entre três abordagens distintas para a definição de limites pré-aprovados de cartão de crédito:

| Abordagem | Descrição |
|---|---|
| **Prática Tradicional (Heurística)** | Método predominante no mercado bancário brasileiro. Analistas de políticas de crédito definem limites com base em matrizes empíricas, intuição profissional e segmentação demográfica genérica. A decisão é altamente subjetiva e dependente da experiência individual do analista. |
| **Regras Fixas (Scorecards Estáticos)** | Evolução parcial do modelo tradicional. Utiliza scorecards baseados em *credit scoring* (ex.: FICO, Serasa) com faixas fixas de concessão. Reduz a subjetividade, mas opera com segmentação rígida e não otimiza o balanceamento entre risco e retorno da carteira como um todo. |
| **Solução Proposta (Otimização Linear)** | Motor de Pesquisa Operacional prescritiva que formula a concessão de limites como um problema de programação linear, maximizando o retorno ajustado ao risco da carteira inteira, sujeito a restrições de inadimplência, capacidade de pagamento e regras regulatórias. |

### 1.3. Definição e Justificativa dos 8 Atributos de Valor

Os 8 atributos foram selecionados com base na sua relevância direta para o problema de negócio do Banco Pan e para a proposta de valor entregue ao cliente final. A escala de avaliação varia de 1 (muito baixo) a 5 (muito alto).

| # | Atributo | Definição | Prática Tradicional | Regras Fixas | Solução Proposta | Justificativa da Diferença |
|---|----------|-----------|:---:|:---:|:---:|---|
| A1 | Subjetividade Decisória | Nível de interferência humana e vieses cognitivos na definição do limite de crédito. Quanto maior o valor, mais subjetivo é o processo. | 5 | 3 | 1 | A prática tradicional depende integralmente do julgamento humano. Scorecards reduzem a subjetividade, mas ainda dependem de faixas definidas por analistas. O modelo de otimização elimina a subjetividade ao basear cada decisão em cálculos matemáticos com função objetivo explícita. |
| A2 | Controle de Risco da Carteira | Capacidade de manter a inadimplência dentro dos tetos definidos pelo apetite de risco da tesouraria, considerando tanto o risco físico (volume de defaults) quanto o risco financeiro (PDD). | 2 | 3 | 5 | Heurísticas não garantem equilíbrio global da carteira. Scorecards aplicam travas por faixa, mas não otimizam a carteira como um todo. O modelo proposto impõe restrições matemáticas que garantem que o portfólio inteiro respeite os limites de risco definidos pelo banco. |
| A3 | Explicabilidade e Governança | Facilidade de rastrear, auditar e justificar cada decisão de limite perante áreas de compliance, auditorias do Bacen e requisitos da LGPD. | 2 | 3 | 5 | Decisões empíricas são difíceis de documentar e justificar. Scorecards possuem rastreabilidade parcial. A programação linear gera inequações perfeitamente dedutíveis: cada limite sugerido pode ser explicado pela combinação das restrições ativas, o que é um diferencial para *model risk management*. |
| A4 | Agilidade de Atualização | Velocidade com que a política de crédito pode ser recalibrada diante de choques macroeconômicos (ex.: alta da Selic, crise setorial). | 1 | 2 | 5 | Revisar matrizes empíricas exige semanas de análise manual. Scorecards precisam de recalibração estatística. O modelo de otimização ajusta milhares de limites em horas, alterando apenas os vetores de restrição (ex.: novo teto de inadimplência ou nova taxa de retorno mínima). |
| A5 | Personalização do Limite | Grau de adequação do crédito à realidade financeira individual do cliente, ao invés de agrupamentos demográficos genéricos. | 1 | 2 | 5 | A prática tradicional utiliza segmentação por faixas amplas (ex.: renda A, B, C). Scorecards refinam, mas ainda operam por bandas fixas. O otimizador calcula o limite ótimo contínuo para cada perfil, integrando múltiplas variáveis simultaneamente na função objetivo. |
| A6 | Retorno Ajustado ao Risco | Capacidade de maximizar a receita da carteira (via interchange e juros) garantindo que o retorno esperado compense o risco assumido em cada concessão. | 2 | 3 | 5 | Heurísticas não possuem mecanismo formal de maximização. Scorecards controlam risco, mas não otimizam retorno. A solução proposta resolve explicitamente o problema de maximização de retorno sujeito a restrições de risco — o que é, por definição, a função da programação linear. |
| A7 | Escalabilidade Operacional | Viabilidade de expandir o volume de concessões sem crescimento proporcional de custos fixos ou *headcount* de analistas. | 2 | 3 | 4 | O modelo tradicional escala linearmente com o número de analistas. Scorecards automatizam parcialmente. O motor de otimização processa milhares de clientes por execução, mas recebe nota 4 (e não 5) pelo custo computacional do solver em escala muito grande, que exige infraestrutura de nuvem. |
| A8 | Aderência à Capacidade de Pagamento | Proteção contra superendividamento do cliente, integrando o fluxo de caixa e comprometimento de renda nas decisões de limite. | 1 | 2 | 5 | Modelos tradicionais raramente incorporam dados de capacidade de pagamento em tempo real. Scorecards utilizam renda declarada como proxy estático. O modelo proposto integra multiplicadores de contenção e restrições de comprometimento de renda como variáveis diretas do problema de otimização. |


### 1.4. Matriz ERRC (Eliminar, Reduzir, Aumentar, Criar)

A Matriz ERRC sistematiza as quatro ações estratégicas que fundamentam a inovação de valor proposta, reconstruindo a fronteira de competição do produto de crédito pré-aprovado:

<div align="center">

<sup>Figura 2: Matriz ERRC — Ações Estratégicas da Solução Proposta</sup>

<img src="assets/MatrizERRC.png" alt="Matriz ERRC com as ações Eliminar, Reduzir, Aumentar e Criar"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

#### Eliminar
- **Decisões empíricas sem fundamentação matemática:** A prática de conceder crédito com base exclusivamente na intuição de analistas ou em agrupamentos demográficos genéricos é completamente suprimida. Cada limite sugerido pelo modelo é resultado de uma solução ótima do problema de programação linear.
- **Concessão padronizada sem segmentação por perfil:** Elimina-se o conceito de "régua única" de crédito, onde clientes com perfis distintos recebem o mesmo limite baseado apenas na faixa de renda declarada.
- **Critérios subjetivos e não rastreáveis:** Remove-se o risco de critérios ocultos ou inconsistentes, garantindo que toda decisão seja explicável pelas restrições e pela função objetivo do modelo.

#### Reduzir
- **Subjetividade na definição de limites:** A interferência humana na ponta do processo de concessão é drasticamente reduzida, restringindo-se à definição dos parâmetros e restrições do modelo (responsabilidade estratégica), e não à decisão caso a caso.
- **Exposição desnecessária a riscos de inadimplência:** Reduz-se a parcela da carteira exposta a clientes de alto risco com limites inflacionados, por meio de restrições matemáticas que impedem o estouro de tetos de PDD.
- **Retrabalho analítico e recálculos manuais:** A equipe de Risco e Data Science deixa de gastar milhares de horas em recálculos de tabelas estáticas e passa a focar na calibração estratégica do modelo e na análise de resultados.

#### Aumentar
- **Personalização do limite por perfil do cliente:** O grau de adequação do crédito à realidade financeira individual é elevado substancialmente, com o otimizador calculando o limite ótimo contínuo para cada perfil, resultando em maior satisfação do cliente e redução de evasão para concorrentes.
- **Controle de risco da carteira:** O monitoramento e equilíbrio entre risco físico e risco financeiro da carteira é aumentado para níveis sem precedentes, com restrições que garantem diversificação e respeito aos tetos regulatórios.
- **Uso de dados na tomada de decisão:** A transição de um modelo reativo (baseado em experiência) para um modelo prescritivo (baseado em dados e otimização) eleva a qualidade da decisão em todas as faixas de risco.

#### Criar
- **Otimização matemática de limites de crédito:** O modelo cria uma capacidade inexistente no processo atual: a definição simultânea e ótima de limites para toda a carteira, balanceando risco e retorno em uma única formulação matemática.
- **Balanceamento simultâneo entre risco e retorno:** Cria-se a possibilidade de maximizar a receita (interchange, juros) sujeita a restrições de inadimplência — algo que não é possível com heurísticas ou scorecards isolados, que otimizam apenas um dos lados.
- **Restrições de negócio explícitas e auditáveis:** Inaugura-se uma cultura onde políticas de crédito abstratas (ex.: "não expor mais de X% da carteira ao risco Y") são traduzidas em restrições formais do modelo, verificáveis por compliance e auditoria a qualquer momento.

### 1.5. Conclusão da Diferenciação Estratégica

A aplicação da Matriz de Avaliação de Valor evidencia que a solução proposta afasta o Banco Pan do "Oceano Vermelho" — caracterizado pela competição baseada em práticas homogêneas de concessão de crédito — e o posiciona em um "Oceano Azul" de inovação de valor. A curva divergente demonstra que o modelo de otimização linear não compete nos mesmos termos das abordagens tradicionais: enquanto estas investem em subjetividade e padronização, a solução proposta entrega personalização, controle de risco e explicabilidade em níveis que as práticas vigentes não alcançam.

A combinação das quatro ações ERRC (Eliminar decisões empíricas, Reduzir exposição ao risco, Aumentar personalização e controle, Criar otimização matemática integrada) produz uma proposta de valor que atende simultaneamente às necessidades do Banco Pan (rentabilidade, conformidade regulatória, eficiência operacional) e do cliente final (crédito justo, adequado à capacidade de pagamento e transparente).

---

## 2. Matriz de Riscos e Oportunidade

### 2.1 Introdução
A Matriz de Riscos desempenha um papel central na elaboração de projetos e soluções, ao possibilitar a identificação das principais ameaças e oportunidades associadas ao desenvolvimento. A partir desse mapeamento, torna-se viável analisar cenários e definir ações estratégicas para mitigar riscos ou potencializar oportunidades. Além disso, essa ferramenta contribui para que os stakeholders avaliem de forma mais precisa o nível de risco envolvido no projeto.

No projeto de otimização de limites do Banco Pan, a Matriz de Riscos é essencial na construção da solução, a partir da identificação das principais ameaças e oportunidades envolvendo o modelo de Pesquisa Operacional. Essa identificação leva à análise de ações a serem tomadas pelo time de Data Science para mitigar vulnerabilidades técnicas, como a inviabilidade matemática ou ofertas inadequadas de crédito, ao mesmo tempo que auxilia os principais stakeholders a mensurarem os impactos financeiros e operacionais do desenvolvimento.

<div align="center">

<sup>Figura 3: Visão Geral — Matrizes de Risco e Oportunidade</sup>

<img src="assets/matrix-visao-geral.png" alt="Visão Geral das Matrizes de Risco e Oportunidade"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

### 2.2 Matriz de Risco

<div align="center">

<sup>Figura 4: Matriz de Risco</sup>

<img src="assets/MatrizDeRisco.png" alt="Matriz de Risco"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

| # | Risco | Descrição | Causa provável | Impacto | Probabilidade | Posição na Matriz | Justificativa |
|---|------|-----------|----------------|---------|---------------|-------------------|---------------|
| R01 | Dificuldade de Integração com Sistemas do Banco | O modelo, desenvolvido em Python, pode ser incompatível com os pipelines e APIs da esteira interna de crédito do Banco Pan. | Diferenças de arquitetura entre o ambiente acadêmico de desenvolvimento e a infraestrutura produtiva do banco, incluindo restrições de versão, protocolos de segurança e formatos de dados. | Médio | 50% | Quadrante de Alerta (Médio / 50%) | Impede a adoção prática da solução e pode exigir retrabalho extenso de engenharia de software para viabilizar a integração, comprometendo prazos e retorno do investimento. |
| R02 | Concessão de Limites Muito Baixos para Bons Clientes | O modelo atribui limites excessivamente conservadores a clientes de baixo risco, reduzindo a atratividade comercial do produto. | O algoritmo pode sacrificar os limites de clientes fiéis e seguros para criar folga na média de risco global da carteira, ou por má calibração dos pesos das variáveis de perfil. | Alto | 50% | Quadrante de Alerta (Alto / 50%) | Bons pagadores migrarão para concorrentes, erodindo receita de interchange e comprometendo a retenção de clientes de maior valor para o banco. |
| R03 | Simplificações do Modelo com Baixa Aderência à Realidade | As premissas de linearidade do modelo podem não capturar a natureza não-linear do risco de crédito, tornando as previsões economicamente inconsistentes. | O uso de programação linear assume relações proporcionais entre variáveis que, na prática, apresentam comportamento não-linear — como a relação entre limite concedido e probabilidade de default. | Médio | 50% | Quadrante de Alerta (Médio / 50%) | Prejudica a interpretação econômica das saídas do modelo pelas áreas de Cobrança e Risco, que operam com dinâmicas reais não-lineares, podendo gerar decisões sistematicamente enviesadas. |
| R04 | Viés Discriminatório nas Decisões do Modelo | O modelo pode restringir crédito sistematicamente a determinados perfis demográficos, configurando discriminação indireta. | Uso de variáveis correlacionadas a características protegidas (como CEP como proxy de raça ou renda) sem tratamento adequado de fairness no processo de modelagem. | Alto | 30% | Quadrante de Alerta (Alto / 30%) | Expõe o banco a multas regulatórias do Bacen, sanções da LGPD e danos reputacionais, além de comprometer metas ESG da instituição. |
| R05 | Concessão de Limites Excessivos a Clientes de Alto Risco | O modelo aprova limites elevados para clientes com alta probabilidade de inadimplência, aumentando a exposição financeira da carteira. | Restrições de risco mal calibradas ou função objetivo excessivamente orientada à maximização de receita, sem penalização suficiente do risco de default. | Alto | 90% | Quadrante Crítico (Alto / 90%) | Eleva diretamente a inadimplência da carteira, aumenta o custo de provisão (PDD) e compromete a rentabilidade do portfólio, impactando o resultado financeiro do banco. |
| R06 | Inconsistência entre Risco Físico e Risco Financeiro na Carteira | O modelo pode equilibrar as métricas de risco financeiro (PD, LGD) sem garantir equilíbrio no risco físico da carteira (concentração setorial, geográfica ou por faixa de renda). | Função objetivo focada exclusivamente em indicadores financeiros, ignorando restrições de diversificação de portfólio que limitam concentração de risco em grupos específicos. | Médio | 30% | Quadrante Moderado (Médio / 30%) | Carteiras concentradas em perfis específicos estão mais expostas a choques sistêmicos (como crises setoriais ou regionais), elevando a volatilidade da inadimplência de forma não prevista pelo modelo. |
| R07 | Inviabilidade Matemática do Modelo (Infeasibility) | O solver de otimização não encontra solução viável, retornando erro ou resultado vazio ao invés de uma sugestão de limite. | Restrições de negócio conflitantes ou excessivamente rígidas (ex: limite mínimo maior que o limite máximo permitido para um perfil de risco) que tornam o espaço de soluções vazio. | Médio | 10% | Quadrante de Atenção (Médio / 10%) | Em ambiente produtivo, a ausência de output bloquearia a concessão de crédito para o cliente afetado, exigindo intervenção manual e gerando atrasos operacionais. |
| R08 | Uso Inadequado ou Seleção Incorreta de Variáveis Preditivas | O modelo utiliza variáveis com baixo poder preditivo ou que introduzem ruído, degradando a qualidade das decisões de limite. | Ausência de análise exploratória robusta e de validação estatística das variáveis antes da incorporação ao modelo, levando ao uso de proxies inadequados para risco de crédito. | Alto | 30% | Quadrante de Alerta (Alto / 30%) | Variáveis inadequadas reduzem a capacidade preditiva do modelo, gerando limites mal calibrados que aumentam tanto a inadimplência quanto a rejeição indevida de bons clientes. |
| R09 | Dependência Excessiva de Premissas Não Justificadas | O modelo opera sobre parâmetros definidos arbitrariamente (ex: taxas de retorno esperadas, pesos de risco), sem validação empírica ou embasamento nos dados históricos do banco. | Ausência de dados históricos suficientes para calibrar os parâmetros do modelo, levando a escolhas subjetivas que não refletem o comportamento real da carteira. | Médio | 30% | Quadrante Moderado (Médio / 30%) | Premissas não validadas comprometem a credibilidade do modelo junto às áreas de Risco e Data Science, reduzindo a confiança nas recomendações e dificultando a adoção em produção. |
| R10 | Baixa Explicabilidade da Solução para os Decisores | Os analistas de crédito e gestores não conseguem interpretar ou auditar as sugestões de limite geradas pelo modelo. | A natureza matemática da programação linear, embora auditável em tese, pode não ser comunicada de forma acessível às áreas de negócio que precisam validar e homologar as decisões. | Baixo | 30% | Quadrante Moderado (Baixo / 30%) | Modelos de baixa explicabilidade enfrentam resistência de adoção. Decisores que não compreendem a lógica tendem a ignorar o output ou a substituí-lo por julgamento subjetivo, anulando o valor da solução. |
| R11 | Descumprimento de Restrições Regulatórias de Risco da Carteira | O modelo gera uma distribuição de limites que viola tetos regulatórios de exposição ou índices mínimos de capital exigidos pelo Bacen. | Restrições regulatórias não mapeadas ou incorretamente parametrizadas no modelo matemático, resultando em outputs que atendem ao objetivo financeiro mas violam normas prudenciais. | Baixo | 70% | Quadrante de Atenção (Baixo / 70%) | Além de multas regulatórias, o descumprimento pode exigir reajuste emergencial de toda a carteira, gerando custo operacional elevado e danos reputacionais junto ao Bacen. |
| R12 | Função Objetivo Desalinhada ao Negócio | O modelo maximiza uma métrica que não corresponde ao objetivo real do banco (ex: maximizar volume de crédito concedido ao invés de retorno ajustado ao risco). | Definição imprecisa da função objetivo na fase de modelagem, por falta de alinhamento com as áreas de Risco e Finanças do Banco Pan sobre o que deve ser efetivamente otimizado. | Muito Alto | 30% | Quadrante Crítico (Muito Alto / 30%) | Um modelo com função objetivo errada tomará decisões sistematicamente equivocadas em escala, comprometendo a rentabilidade da carteira e gerando perdas financeiras estruturais para o banco. |

### 2.3 Matriz de Oportunidade

<div align="center">

<sup>Figura 5: Matriz de Oportunidade</sup>

<img src="assets/MatrizOportunidades.png" alt="Matriz de Oportunidade"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

| #   | Oportunidade                                                       | Descrição                                                                                                                     | Causa provável                                                                                                        | Impacto | Probabilidade | Posição na Matriz                    | Justificativa                                                                                                                 |
| --- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ------- | ------------- | ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| O01 | Personalização e Granularidade do Limite (Fim da Régua Única)      | Concessão de crédito ajustada à realidade individual de cada correntista, podendo operar por cliente ou clusters segmentados. | O modelo de programação linear calcula a decisão ótima para cada perfil financeiro com base em variáveis específicas. | Alto    | 90%           | Quadrante de Ouro (Alta / Alto)      | Eleva a satisfação do cliente, aumenta competitividade comercial e reduz evasão de bons pagadores para fintechs concorrentes. |
| O02 | Agilidade Extrema perante Choques Econômicos                       | Capacidade de reajustar rapidamente o portfólio de cartões e a política de crédito em cenários adversos.                      | A política de crédito deixa de depender de planilhas manuais e passa a ser parametrizada em scripts automatizados.    | Alto    | 70%           | Quadrante de Ouro (Alta / Alto)      | Reduz retrabalho analítico e permite recalcular aprovações em horas ou dias diante de crises ou mudanças macroeconômicas.     |
| O03 | Inclusão Financeira Responsável (Barreira ao Superendividamento)   | Oferta segura de crédito para classes C, D e E, reduzindo exposição ao crédito rotativo excessivo.                            | Uso de variáveis de capacidade de pagamento e multiplicadores de contenção que limitam alavancagem do cliente.        | Alto    | 70%           | Quadrante de Ouro (Alta / Alto)      | Atende diretrizes ESG e ODS, amplia inclusão financeira e protege famílias de endividamento incompatível com renda.           |
| O04 | Maximização da Receita Ajustada ao Risco (ROI Explosivo)           | Aumento do lucro marginal por meio da definição mais precisa do limite ideal de crédito.                                      | A função objetivo do modelo prioriza maximização do retorno financeiro via receitas transacionais.                    | Médio   | 30%           |  (médio / Baixo)      | O projeto tende a se pagar rapidamente e pode entregar ROI superior a 37% já no primeiro ano.                                 |
| O05 | Prevenção Massiva de Sangria de Caixa (Cost Avoidance por Calotes) | Redução da exposição excessiva a perfis com alta probabilidade de inadimplência.                                              | Restrições de inadimplência física e financeira obrigam equilíbrio entre crescimento e risco da carteira.             | Médio    | 70%           |  (Médio/ Alto)      | Evita perdas relevantes com provisões e pode gerar economia anual expressiva, ampliada conforme escala do modelo.             |
| O06 | Transparência Regulatória e Auditoria Perfeita (Explicabilidade)   | Todo limite sugerido possui lógica clara, auditável e justificável para compliance e reguladores.                             | A programação linear utiliza inequações rastreáveis, evitando decisões de caixa-preta.                                | Baixo   | 10%           | Quadrante de Atenção (Baixo / 10%)   | Facilita comprovação regulatória, reduz riscos jurídicos e fortalece aderência à LGPD e metas ESG.                            |
| O07 | Escalabilidade Massiva e Continuidade Operacional                  | Crescimento do volume processado sem aumento proporcional de custos fixos ou headcount.                                       | Operação automatizada em infraestrutura elástica de nuvem, como AWS ou Azure.                                         | Médio   | 90%           | Quadrante de Ouro (Médio / 90%)      | Permite processar milhões de clientes com expansão eficiente de receita e custos operacionais moderados.                      |

### 2.4 Conclusão

A análise conjunta das Matrizes de Risco e Oportunidade evidencia que o projeto de otimização de limites de crédito do Banco Pan apresenta um perfil estratégico equilibrado, com riscos controláveis e oportunidades de alto valor agregado.

Do lado dos riscos, os itens de maior criticidade concentram-se em falhas técnicas do modelo como a modelagem excessivamente simplificada para a realidade do negócio (R03) e o desalinhamento da função objetivo (R12) — e em vulnerabilidades de governança, como violações de segurança de dados (R05) e potenciais vieses discriminatórios (R04). Esses riscos demandam atenção prioritária e planos de mitigação robustos desde as fases iniciais de desenvolvimento.

Por outro lado, as oportunidades mapeadas reforçam o potencial transformador da solução. A personalização granular de limites (O01), a agilidade frente a choques econômicos (O02) e a inclusão financeira responsável (O03) compõem um conjunto de ganhos estratégicos de alto impacto e alta probabilidade, capazes de posicionar o Banco Pan de forma competitiva no mercado de crédito.

Em síntese, a adoção do modelo de otimização linear pode gerar ganhos expressivos de eficiência, rentabilidade e conformidade regulatória, desde que os riscos técnicos e de governança identificados sejam devidamente gerenciados ao longo do ciclo de desenvolvimento e implantação da solução.

## Refêrencias

Management Solutions. Model Risk Management: Aspectos quantitativos e qualitativos da gestão do risco de modelo. Disponível em: https://www.managementsolutions.com/sites/default/files/publicaciones/pt/Risco-de-modelo.pdf

Unicamp. Modelos de Otimização para Administração de Risco de Crédito baseados nos conceitos de Basiléia II. Disponível em: https://repositorio.unicamp.br/Busca/Download?codigoArquivo=488861&tipoMidia=0