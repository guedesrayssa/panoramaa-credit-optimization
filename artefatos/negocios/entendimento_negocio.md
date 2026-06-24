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

<img src="../../assets/CurvaDeValor.png" width="600" alt="Curva de Valor comparando Prática Tradicional, Regras Fixas e Solução Proposta"/>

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

#### Critérios de Classificação de Impacto

&ensp; O impacto de cada risco foi classificado em quatro níveis, com base nas consequências esperadas sobre a qualidade das decisões de crédito, a rentabilidade da carteira e a conformidade regulatória do modelo:

| Nível de Impacto | Definição no contexto do projeto | Exemplo |
|---|---|---|
| **Muito Alto** | Comprometimento estrutural do modelo, como a falha invalida o propósito central da solução ou gera perdas financeiras sistêmicas para o banco.| Função objetivo errada (decisões equivocadas em escala) 
| **Alto** | Degradação relevante da qualidade das decisões de concessão ou da rentabilidade da carteira, exigindo intervenção imediata. | Limites excessivos a clientes de alto risco ou variáveis preditivas inadequadas |
| **Médio** | Impacto operacional ou de credibilidade do modelo, sem inviabilizá-lo, mas exigindo retrabalho técnico ou recalibração.  | Simplificações que reduzem aderência à realidade, dificuldade de integração com os sistemas do banco. |
| **Baixo** | Efeito pontual e contornável, que não compromete a adoção nem a qualidade estrutural do modelo. | Baixa explicabilidade para gestores (resistência de adoção) ou descumprimento regulatório de menor gravidade. |

#### Critérios de Classificação de Probabilidade

&ensp; A probabilidade de ocorrência foi estimada com base  nas características específicas do escopo deste projeto e nas limitações declaradas no TAPI (ausência de dados históricos completos, integração com sistemas legados, contexto acadêmico de desenvolvimento):

| Faixa de Probabilidade | Interpretação |
|---|---|
| **90%** | Quase certo — o risco vem de uma limitação estrutural do modelo ou do escopo do projeto e tende a se manifestar sem intervenção ativa. |
| **70%** | Provável — o risco é esperado na maioria dos cenários de implementação similares, mas pode ser mitigado com ações preventivas. |
| **50%** | Moderado — a ocorrência depende de decisões de calibração ou de integração ainda não definidas, tornando o cenário incerto. |
| **30%** | Improvável — o risco existe mas requer a combinação de múltiplos fatores adversos para se materializar. |
| **10%** | Raro — ocorrência possível em cenários extremos, mantida no radar por seu impacto potencial caso se concretize. |

<div align="center">

<sup>Figura 2: Visão Geral — Matrizes de Risco e Oportunidade</sup>

<img src="../../assets/VisaoGeral.png" alt="Visão Geral das Matrizes de Risco e Oportunidade"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

### 2.2 Matriz de Risco

<div align="center">

<sup>Figura 3: Matriz de Risco</sup>

<img src="../../assets/MatrizDeRisco.png" alt="Matriz de Risco"/>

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

<sup>Figura 4: Matriz de Oportunidade</sup>

<img src="../../assets/MatrizOportunidades.png" alt="Matriz de Oportunidade"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

| #   | Oportunidade                                                       | Descrição                                                                                                                     | Causa provável                                                                                                        | Impacto | Probabilidade | Posição na Matriz                    | Justificativa                                                                                                                 |
| --- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ------- | ------------- | ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| O01 | Personalização e Granularidade do Limite (Fim da Régua Única)      | Concessão de crédito ajustada à realidade individual de cada correntista, podendo operar por cliente ou clusters segmentados. | O modelo de programação linear calcula a decisão ótima para cada perfil financeiro com base em variáveis específicas. | Alto    | 90%           | Quadrante de Ouro (Alta / Alto)      | Eleva a satisfação do cliente, aumenta competitividade comercial e reduz evasão de bons pagadores para fintechs concorrentes. |
| O02 | Agilidade Extrema perante Choques Econômicos                       | Capacidade de reajustar rapidamente o portfólio de cartões e a política de crédito em cenários adversos.                      | A política de crédito deixa de depender de planilhas manuais e passa a ser parametrizada em scripts automatizados.    | Alto    | 70%           | Quadrante de Ouro (Alta / Alto)      | Reduz retrabalho analítico e permite recalcular aprovações em horas ou dias diante de crises ou mudanças macroeconômicas.     |
| O03 | Inclusão Financeira Responsável (Barreira ao Superendividamento)   | Oferta segura de crédito para classes C, D e E, reduzindo exposição ao crédito rotativo excessivo.                            | Uso de variáveis de capacidade de pagamento e multiplicadores de contenção que limitam alavancagem do cliente.        | Alto    | 70%           | Quadrante de Ouro (Alta / Alto)      | Atende diretrizes ESG e ODS, amplia inclusão financeira e protege famílias de endividamento incompatível com renda.           |
| O04 | Maximização da Receita Ajustada ao Risco (ROI Explosivo)           | Aumento do lucro marginal por meio da definição mais precisa do limite ideal de crédito.                                      | A função objetivo do modelo prioriza maximização do retorno financeiro via receitas transacionais.                    | Médio   | 30%           |  Quadrante de atenção (médio / Baixo)      | O projeto tende a se pagar moderadamente.                              |
| O05 | Prevenção Massiva de Sangria de Caixa (Cost Avoidance por Calotes) | Redução da exposição excessiva a perfis com alta probabilidade de inadimplência.                                              | Restrições de inadimplência física e financeira obrigam equilíbrio entre crescimento e risco da carteira.             | Médio    | 70%           |  Quadrante de atenção (Médio/ Alto)      | Evita perdas relevantes com provisões e pode gerar economia anual expressiva, ampliada conforme escala do modelo.             |
| O06 | Transparência Regulatória e Auditoria Perfeita (Explicabilidade)   | Todo limite sugerido possui lógica clara, auditável e justificável para compliance e reguladores.                             | A programação linear utiliza inequações rastreáveis, evitando decisões de caixa-preta.                                | Baixo   | 10%           | Quadrante de Atenção (Baixo / 10%)   | Facilita comprovação regulatória, reduz riscos jurídicos e fortalece aderência à LGPD e metas ESG.                            |
| O07 | Escalabilidade Massiva e Continuidade Operacional                  | Crescimento do volume processado sem aumento proporcional de custos fixos ou headcount.                                       | Operação automatizada em infraestrutura elástica de nuvem, como AWS ou Azure.                                         | Médio   | 90%           | Quadrante de Ouro (Médio / 90%)      | Permite processar milhões de clientes com expansão eficiente de receita e custos operacionais moderados.                      |

### 2.4 Conclusão

A análise conjunta das Matrizes de Risco e Oportunidade evidencia que o projeto de otimização de limites de crédito do Banco Pan apresenta um perfil estratégico equilibrado, com riscos controláveis e oportunidades de alto valor agregado.

Do lado dos riscos, os itens de maior criticidade concentram-se em falhas técnicas do modelo como a modelagem excessivamente simplificada para a realidade do negócio (R03) e o desalinhamento da função objetivo (R12) — concessão de Limites Excessivos a Clientes de Alto Risco (R05) e potenciais vieses discriminatórios (R04). Esses riscos demandam atenção prioritária e planos de mitigação robustos desde as fases iniciais de desenvolvimento.

Por outro lado, as oportunidades mapeadas reforçam o potencial transformador da solução. A personalização granular de limites (O01), a agilidade frente a choques econômicos (O02) e a inclusão financeira responsável (O03) compõem um conjunto de ganhos estratégicos de alto impacto e alta probabilidade, capazes de posicionar o Banco Pan de forma competitiva no mercado de crédito.

Em síntese, a adoção do modelo de otimização linear pode gerar ganhos expressivos de eficiência, rentabilidade e conformidade regulatória, desde que os riscos técnicos e de governança identificados sejam devidamente gerenciados ao longo do ciclo de desenvolvimento e implantação da solução.



## 3. Canvas de Proposta de Valor

&ensp; O presente Canvas da Proposta de Valor foi construído com o objetivo de mapear, de forma estruturada, o valor gerado pela solução proposta para o desafio do Banco PAN: desenvolver um modelo de otimização linear para a definição de limites pré-aprovados de cartão de crédito. 

&ensp; A ferramenta é utilizada como instrumento analítico aplicado diretamente ao contexto do projeto, partindo das dores reais dos times internos do banco, das restrições de negócio descritas no TAPI e do cenário macroeconômico atual do crédito no Brasil.

&ensp; A análise considera dois níveis de cliente: o cliente direto, representado pelos times de Data Science, Estratégia e Políticas de Crédito que utilizarão o modelo operacionalmente; e o cliente final, os correntistas elegíveis ao cartão, que são impactados indiretamente pela qualidade das decisões de concessão. O Canvas é apresentado na figura a seguir, com cada campo detalhado e justificado nas seções subsequentes. 

&ensp; O grande foco é apoiar a definição ótima de limites pré-aprovados, equilibrando risco e retorno, e garantindo que a solução seja não apenas eficaz, mas também auditável, escalável e alinhada às necessidades estratégicas do banco.

<div align="center">

<sup>Figura 3: Canvas Proposta de valor</sup>

<img src="../../assets/value-proposition.png" alt="Canvas Proposta de Valor"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

### 3.1. Segmento de Cliente
&ensp; O Canvas da Proposta de Valor parte da premissa de que qualquer solução bem desenhada deve ser ancorada em uma compreensão precisa de quem é o cliente, quais tarefas ele precisa realizar, quais dores enfrenta e quais ganhos busca. No contexto deste projeto, o segmento de cliente opera em dois níveis distintos, ambos relevantes para a avaliação da proposta de valor.

**Cliente Direto: Times Internos do Banco PAN**
&ensp; O usuário principal da solução é o time de Data Science da área de crédito, que utilizará o modelo no motor de crédito interno, em conjunto com o time de estratégia e políticas de crédito. São eles que alimentam o modelo com dados, calibram parâmetros, interpretam os resultados e decidem pela implantação. O TAPI confirma esse papel ao afirmar que "o uso da solução é feito de maneira conjunta entre o time de Data Science e o time de estratégia de crédito, todos inseridos dentro da estrutura de crédito do banco". Times de TI e Segurança da Informação também são stakeholders relevantes na etapa de integração e governança.
**Cliente Final: Correntistas Elegíveis ao Cartão**
&ensp; O cliente final é impactado indiretamente: a qualidade do limite pré-aprovado que cada correntista recebe depende diretamente da eficácia do modelo. Um limite bem calibrado aumenta a atratividade do produto e reduz o risco de superendividamento. Ainda que esse nível não seja o foco da análise do canvas, seu reconhecimento reforça o impacto sistêmico da solução proposta.

### 3.2. Tarefas do Cliente
&ensp; O time de crédito do Banco PAN executa, de forma contínua, um conjunto de tarefas que orientam toda a operação de concessão de cartão. A primeira e mais central delas é definir o limite pré-aprovado para cada cliente elegível, transformando dados de risco, renda e comportamento em uma decisão financeira concreta. Essa definição exige equilibrar risco de inadimplência e retorno esperado da carteira de forma simultânea — não como etapas sequenciais, mas como parte de uma mesma decisão.

&ensp; Além disso, o time tem a responsabilidade de monitorar continuamente os indicadores de inadimplência da carteira, tanto em sua dimensão física (média da probabilidade de default dos clientes ofertados) quanto financeira (probabilidade de default ponderada pelo limite concedido). Esse monitoramento é uma exigência explícita do parceiro, conforme descrito no TAPI. Por fim, dado que as decisões de crédito operam dentro de um ambiente regulado e auditável, garantir a governança e a rastreabilidade das decisões é também parte estrutural do trabalho dessas equipes, o que se torna ainda mais relevante diante de exigências regulatórias como as da Lei nº 14.181/2021, que obriga as instituições a avaliarem a real capacidade de pagamento do cliente antes de conceder crédito.

### 3.3. Dores
&ensp; O processo atual tem um problema central: os limites são definidos por regras construídas ao longo do tempo, com base em experiência acumulada, e não por uma lógica matemática que otimize risco e retorno simultaneamente. Na prática, as regras existentes pertencem a duas categorias que operam de forma desconectada: restrições de risco, como cortes de score e faixas de probabilidade de default que elegibilizam ou bloqueiam clientes, e regras de capacidade de pagamento, como múltiplos de renda ou tetos de comprometimento que definem o intervalo do limite concedido. Essas duas dimensões são tratadas em etapas sequenciais, primeiro o filtro de risco, depois a definição do limite, sem que haja uma formulação que capture a interdependência entre elas. O resultado é que a decisão final não é ótima por construção: ela reflete a ordem em que as regras foram aplicadas, não a combinação que maximizaria retorno dado o risco aceito.

&ensp; O resultado mais visível desse processo é a concessão inadequada, ou seja, clientes bons recebem limites menores do que poderiam, e clientes mais arriscados recebem limites que não deveriam ter. Dados do Observatório do Sistema Financeiro da UFRJ mostram que a inadimplência de tomadores de até dois salários mínimos é cerca de 40% maior do que a de tomadores de três a cinco salários, evidência de que esse descompasso entre perfil de risco e limite concedido é um problema estrutural, não pontual. Por fim, sem uma formulação explícita, o processo não escala e não se audita, o que é cada vez mais um risco regulatório real.

### 3.4. Ganhos
&ensp; Em essência, o banco ganha três coisas com a solução. Primeiro, limites mais adequados ao perfil de cada cliente, o que reduz o risco de superendividamento e aumenta a chance de o produto ser bem utilizado. Segundo, uma carteira com inadimplência controlada: as restrições do modelo garantem que os indicadores de inadimplência física e financeira não piorem em relação ao patamar atual, algo especialmente relevante num cenário em que o endividamento das famílias brasileiras atingiu 80,2% em março de 2026, o maior índice da série histórica desde 2010. Terceiro, um processo padronizado, rastreável e integrável ao motor de crédito interno, que transforma uma decisão que hoje depende de julgamento individual em algo replicável, auditável e escalável.

### 3.5. Produtos e Serviços
&ensp;  A solução proposta é um software de otimização linear desenvolvido em Python, que recebe a base de clientes elegíveis e devolve, para cada um, o limite pré-aprovado ótimo. O modelo pode operar de forma individualizada ou em clusters e tem como função objetivo a maximização do retorno esperado líquido de perda: as receitas são modeladas com base nas taxas de interchange, o que mantém o problema linear, e a perda esperada é calculada a partir da probabilidade de inadimplência (pd_produto) ponderada pela exposição ao risco representada pelo limite concedido.
&ensp; O modelo respeita um conjunto de restrições formalizadas de risco, capacidade de pagamento e política de crédito: teto de inadimplência física e financeira da carteira ofertada, alavancagem diferenciada por perfil de risco, limite mínimo de R$200 e discretização dos valores sugeridos em múltiplos de R$50. Todas as restrições são documentadas com justificativa econômica, o que permite ao time de políticas compreendê-las, validá-las e apresentá-las a stakeholders executivos. A entrega em Python garante compatibilidade direta com o ambiente tecnológico do banco, viabilizando a integração ao motor de crédito sem necessidade de reescrita ou adaptação de linguagem.

### 3.6. Aliviadores de Dor 

&ensp; A formulação matemática explícita e auditável substitui o processo empírico de definição de limites. A partir do momento em que a função objetivo e as restrições estão definidas, qualquer revisão de política se torna uma questão de ajustar parâmetros, não de reconstruir a lógica do zero — o que torna o processo rastreável e passível de auditoria.
&ensp; A função objetivo unifica risco e retorno em uma única decisão estruturada, eliminando a necessidade de avaliações sequenciais e desconectadas. Risco e retorno deixam de ser dimensões tratadas em etapas separadas e passam a ser considerados conjuntamente em cada decisão de limite.
&ensp; As restrições de alavancagem diferenciadas por perfil de risco impedem que clientes mais arriscados recebam limites incompatíveis com sua capacidade de pagamento, e garantem que clientes de melhor perfil não sejam penalizados com ofertas excessivamente conservadoras. Isso resolve diretamente o problema da concessão inadequada identificado na análise das dores.
&ensp; Por fim, o código Python configurável e integrável ao motor de crédito resolve o problema de escalabilidade operacional. A solução pode ser executada sobre a base completa de clientes elegíveis, com parâmetros ajustáveis para diferentes ciclos de política, sem depender de reprocessamento manual a cada revisão.

### 3.7. Criadores de Ganho

&ensp; A alavancagem diferenciada por faixa de risco é um dos principais diferenciais do modelo. Ao aplicar multiplicadores distintos sobre a capacidade de pagamento conforme o perfil de risco do cliente, a solução garante que a oferta seja ao mesmo tempo atraente para bons pagadores e conservadora para clientes com maior probabilidade de inadimplência, o que contribui diretamente para a qualidade e a sustentabilidade da carteira.
&ensp; A maximização do interchange líquido de perda esperada é o mecanismo central de geração de valor financeiro. A função objetivo garante que, dentro das restrições estabelecidas, o banco sempre esteja ofertando o limite que maximiza o retorno esperado, algo que não é possível assegurar de forma sistemática em uma política baseada em regras fixas.
&ensp; As restrições de PD físico e financeiro embutidas no modelo funcionam também como criadoras de ganho: ao garantir que a inadimplência da carteira ofertada não supere o patamar atual, a solução entrega uma carteira que pode ser defendida estrategicamente perante a liderança e instâncias de governança. Não se trata apenas de evitar deterioração, trata-se de oferecer ao time de políticas um resultado mensurável e apresentável.
&ensp; Por fim, a formulação documentada e auditável por variável transforma a solução em um ativo institucional. Cada restrição tem uma justificativa econômica clara, o que permite ao time apresentar e defender as escolhas do modelo para stakeholders executivos, para o time de TI responsável pela integração e para qualquer instância de auditoria interna ou regulatória.

## 4. Análise Financeira do Projeto

### Introdução

&ensp; Esta seção apresenta uma análise financeira preliminar da solução proposta, com horizonte de 1 ano após a implantação. O objetivo é demonstrar a viabilidade econômica do modelo de otimização de limites pré-aprovados de crédito do Banco PAN, a partir de premissas justificadas e ancoradas em dados públicos de mercado.

&ensp; Como o TAPI não disponibiliza um orçamento fechado para o projeto, todos os valores foram construídos a partir de premissas justificadas, descritas explicitamente ao longo do texto. Nenhum número foi assumido de forma arbitrária — cada estimativa está ancorada em dados públicos do Banco Pan, referências do mercado de tecnologia e características descritas no escopo do próprio projeto.


### 4.1 Premissas adotadas

#### Motivação dos valores escolhidos

&ensp; O projeto é, essencialmente, uma solução de software analítico desenvolvida internamente. O principal custo é, portanto, o tempo de trabalho de cientistas de dados e engenheiros de sistemas e não aquisição de equipamentos ou obras físicas.

&ensp; **Base de cálculo adotada:** cientistas de dados sênior com salário de R\$16.000/mês (ponto médio da faixa de R\$14.000–R\$18.000 do Portal Salário, 2026), acrescido de encargos trabalhistas de 70% em regime CLT, resultando em um custo efetivo de R\$27.200/mês por profissional. A partir dessa base, cada linha do investimento foi estimada da seguinte forma:

- **Desenvolvimento do modelo (R\$180.000):** 2 profissionais alocados integralmente por 3 meses, acrescido de custos de infraestrutura de desenvolvimento (ambiente cloud e licença de solver). Mão de obra: 2 x 3 x R\$27.200 = R\$163.200. Infraestrutura estimada em R\$17.000. Total: aprox. R\$180.000.
- **Integração com dados e sistemas (R\$120.000):** 2 profissionais alocados integralmente por 2 meses, com margem para imprevistos de integração. Mão de obra: 2 x 2 x R\$27.200 = R\$108.800. Margem de integração estimada em R\$11.200. Total: aprox. R\$120.000.
- **Testes, validação e governança (R\$80.000):** 1 DS sênior dedicado por 2 meses, mais suporte parcial de um analista de conformidade por 1 mês. DS sênior: 1 x 2 x R\$27.200 = R\$54.400. Analista de conformidade (regime parcial, remuneração inferior): aprox. R\$25.600. Total: aprox. R\$80.000.
- **Monitoramento e ajustes do modelo — custo anual (R\$60.000):** 1 profissional com aproximadamente 18% de dedicação ao longo de 12 meses, correspondente a recalibrações trimestrais e suporte pontual ao time de políticas de crédito. 0,18 x 12 x R\$27.200 = R\$58.752 aprox. R\$60.000.

&ensp; Os benefícios foram estimados a partir de dois vetores principais, ancorados no volume da carteira do Banco PAN divulgado em seus relatórios públicos (Jornal de Brasília, 2025): a redução de perdas por inadimplência, via melhor calibração de limites ao perfil de risco do cliente, e o aumento incremental de receita de interchange, via maior adequação do limite à capacidade de uso. Ambos operam por mecanismos distintos e independentes, o que os torna aditivos sem risco de dupla contagem.

#### Delimitação da carteira piloto

&ensp; Os benefícios foram calculados sobre uma carteira piloto de R\$ 100 milhões, e não sobre a carteira total do banco. Essa escolha reflete a realidade de implantações de modelos analíticos em instituições financeiras. A solução é validada primeiro em produção nova (novos clientes aprovados no período), antes de ser estendida à base consolidada. A produção anual de novos cartões representa uma fração da carteira total, estimar 100 milhões como escopo do piloto é compatível com uma instituição do porte do Banco PAN e com o horizonte de 12 meses do projeto.


### 4.2 Investimento inicial

&ensp; O investimento inicial contempla tudo o que é necessário para que a solução saia do papel e chegue ao ambiente de produção do banco, do desenvolvimento até a homologação e integração com o motor de crédito interno.

| Item | Descrição | Valor |
|---|---|---|
| Desenvolvimento do modelo e lógica de otimização | Formulação da função objetivo, codificação em Python, testes do solver e ajuste das restrições de negócio | R$ 180.000,00 |
| Integração com dados e sistemas | Conexão com as bases de dados internas, adequação ao motor de crédito e pipelines de ingestão | R$ 120.000,00 |
| Testes, validação e governança | Validação técnica e de negócio, testes de estresse do modelo, adequação à LGPD e documentação de segurança de dados | R$ 80.000,00 |
| **Total do investimento inicial** | | **R$ 380.000,00** |

*Premissa declarada: os profissionais envolvidos no desenvolvimento são do próprio time de Data Science do banco (conforme indicado no TAPI), o que evita o custo adicional de consultorias externas. Os valores acima representam o custo de oportunidade do time dedicado ao projeto durante o período de desenvolvimento, isto é, o valor que esses profissionais deixam de gerar em outras iniciativas do banco enquanto estão alocados neste projeto. Os montantes foram calculados com base nas faixas salariais de cientistas de dados sênior, que variam entre R\$ 14.000 e R\$ 18.000 mensais (Portal Salário, 2026), acrescidas de encargos trabalhistas estimados em 70%, compatíveis com o regime CLT.*


### 4.3 Custos operacionais anuais

&ensp; Após a implantação, a solução exige manutenção contínua para garantir que o modelo permaneça aderente à realidade da carteira e às eventuais mudanças nas políticas de crédito do banco.

| Item | Descrição | Valor |
|---|---|---|
| Monitoramento e ajustes do modelo | Acompanhamento da performance do modelo, recalibrações periódicas dos parâmetros e restrições, e suporte ao time de políticas de crédito | R$ 60.000,00 |
| Infraestrutura e suporte analítico | Processamento em nuvem para execução do solver, armazenamento de logs e relatórios analíticos para as áreas de negócio | R$ 60.000,00 |
| **Total dos custos anuais** | | **R$ 120.000,00** |

*Premissa declarada: o custo de infraestrutura de R\$ 60.000/ano (aproximadamente R\$ 5.000/mês) é uma estimativa conservadora para cargas computacionais de otimização linear sobre bases de dados de cartão de crédito em ambiente de nuvem, compatível com os preços praticados pelos principais provedores de computação em nuvem no Brasil.*

### 4.4 Benefícios econômicos estimados

&ensp; Os benefícios do projeto se materializam por dois caminhos distintos, ambos diretamente ligados ao problema que o modelo resolve.

#### Benefício 1: Redução de perdas esperadas na carteira piloto

**Premissa:** o modelo de otimização linear, ao calibrar os limites de crédito de forma mais precisa para cada perfil de cliente, reduz a exposição do banco a clientes com maior probabilidade de inadimplência.

&ensp; Considerando a carteira piloto de R$ 100 milhões e uma redução de 0,5 p.p. na inadimplência esperada, resultado modesto para uma solução que substitui uma decisão empírica por um modelo sistemático, o cálculo da redução de perdas é direto:

```
Redução de perdas = Carteira piloto x Redução de inadimplência
Redução de perdas = R$ 100.000.000,00 x 0,5%
Redução de perdas = R$ 500.000,00
```

**Valor estimado: R$ 500.000,00**

#### Benefício 2: Ganho incremental de receita com melhor adequação do limite e uso do cartão

**Premissa:** o TAPI especifica que a receita do modelo deve ser modelada a partir da taxa de interchange, a remuneração do banco emissor sobre o volume transacionado no cartão. No Brasil, para cartão de crédito, essa taxa não possui teto regulatório, com média de mercado que pode superar 1% por transação (E-Commerce Brasil, 2023). Quando o limite ofertado é mais adequado ao perfil e à capacidade de pagamento do cliente, dois efeitos positivos se combinam:

- A taxa de ativação do cartão tende a aumentar, pois o cliente percebe o produto como mais útil.
- Clientes ativos tendem a realizar mais transações dentro de um limite que consideram compatível com sua realidade financeira.

&ensp; O cálculo do ganho incremental parte das seguintes premissas quantitativas, todas conservadoras:

| Parâmetro | Valor assumido | Justificativa |
|---|---|---|
| Novos clientes na carteira piloto | 50.000 clientes | Ticket médio de R\$ 2.000 de limite sobre R$ 100M de carteira |
| Taxa de ativação atual | 65% | Referência de mercado para cartões de renda média (FEBRABAN, 2024) |
| Melhora na taxa de ativação | +3 p.p. (65% → 68%) | Resultado conservador de melhor adequação do limite ao perfil |
| Volume médio transacionado por cliente ativo/mês | R$ 800,00 | Estimativa compatível com cartão de renda média e baixa |
| Aumento no volume transacionado por cliente | +1,5% | Efeito da maior aderência do limite à capacidade de pagamento |
| Taxa de interchange aplicada | 1,75% | Taxa definida pelo parceiro Banco PAN conforme especificação do projeto (TAPI, 2026) |

**Cálculo passo a passo:**

```
Clientes adicionalmente ativados = 50.000 x 3% = 1.500 clientes

Receita de interchange sobre novos ativados (12 meses):
  = 1.500 clientes x R$ 800/mês x 12 meses x 1,75% de interchange
  = R$ 252.000,00

Receita incremental sobre clientes já ativos com maior uso:
  Base de ativos atuais = 50.000 x 65% = 32.500 clientes
  Volume adicional transacionado = 32.500 x R$ 800/mês x 1,5% x 12 meses
  Receita incremental = R$ 800 x 32.500 x 1,5% x 12 x 1,75%
  = R$ 81.900,00 → arredondado para R$ 81.000,00 (conservador)

Receita incremental total de interchange:
  = R$ 252.000,00 + R$ 81.000,00
  = R$ 333.000,00
```

**Valor estimado: R$ 333.000,00**

#### Consolidação dos benefícios

| Origem do benefício | Valor estimado |
|---|---|
| Redução de perdas esperadas na carteira piloto | R$ 500.000,00 |
| Ganho incremental de receita | R$ 333.000,00 |
| **Total de benefícios brutos anuais** | **R$ 833.000,00** |


### 4.5 Cálculo do ROI

&ensp; Com todos os componentes levantados, o cálculo do ROI segue a fórmula padrão:

```
ROI = (Benefício Líquido / Investimento Inicial) x 100
```

**Calcular o benefício líquido:**

```
Benefício Líquido = Benefícios Brutos − Custos Anuais
Benefício Líquido = R$ 833.000,00 − R$ 120.000,00
Benefício Líquido = R$ 713.000,00
```

**Calcular o ROI:**

```
ROI = (R$ 713.000,00 / R$ 380.000,00) x 100
ROI aprox. 188%
```


### 4.6 Interpretação do resultado

&ensp; O ROI estimado de 188% representa um retorno líquido de R\$ 713.000,00 sobre um investimento inicial de R\$ 380.000,00, no horizonte de 1 ano, sob a simplificação didática de que o investimento inicial é integralmente amortizado no primeiro exercício. Traduzido por unidade: para cada R\$ 1,00 investido, o banco recupera o capital e ainda gera R\$ 1,88 adicionais dentro do mesmo período.

&ensp; Esse resultado é financeiramente viável e conservador. Os benefícios foram calculados sobre uma carteira piloto de R\$ 100 milhões. À medida que o modelo for validado e aplicado em escala maior, o potencial de retorno cresce proporcionalmente, enquanto os custos operacionais permanecem praticamente constantes para a escala do piloto.

&ensp; Em um contexto real de contabilidade corporativa, o investimento inicial seria amortizado ao longo de múltiplos exercícios fiscais. Isso reduziria o custo imputado a cada ano e elevaria o ROI anual calculado sobre a parcela amortizada, tornando o projeto ainda mais atrativo do que o número de 188% já sugere.

### 4.7 Análise de sensibilidade

&ensp; Para demonstrar que a viabilidade do projeto não depende de um cenário único e otimista, a tabela abaixo apresenta o ROI sob três cenários distintos, variando apenas a premissa mais sensível do modelo: a redução de inadimplência aplicada à carteira piloto.

| Cenário | Redução de inadimplência | Benefício 1 | Benefício 2 | Benefício bruto | Benefício líquido | ROI |
|---|---|---|---|---|---|---|
| Pessimista | 0,2 p.p. | R$ 200.000,00 | R$ 333.000,00 | R$ 533.000,00 | R$ 413.000,00 | **109%** |
| Base (adotado) | 0,5 p.p. | R$ 500.000,00 | R$ 333.000,00 | R$ 833.000,00 | R$ 713.000,00 | **188%** |
| Otimista | 1,0 p.p. | R$ 1.000.000,00 | R$ 333.000,00 | R$ 1.333.000,00 | R$ 1.213.000,00 | **319%** |

&ensp; Em todos os três cenários, o projeto se paga integralmente dentro do primeiro ano. Nos cenários base e otimista, o ROI alcança 188% e 319% respectivamente. No cenário pessimista, com apenas 0,2 p.p. de redução na inadimplência — um quarto do resultado esperado pelo modelo base —, o ROI de 109% já é suficiente para recuperar o investimento integralmente no primeiro exercício. A maior taxa de interchange (1,75%) eleva o piso de retorno do projeto de forma estrutural, tornando-o robusto mesmo diante de desempenho conservador na redução de inadimplência.

## 5. Conclusão
&ensp; Os quatro frameworks desenvolvidos neste documento não são análises independentes, são camadas complementares de uma mesma tese de que a substituição do processo empírico de concessão de crédito por um modelo de otimização linear representa uma aposta estratégica viável, de alto retorno e baixo custo relativo para o Banco Pan.

&ensp; A Matriz de Avaliação de Valor (Oceano Azul) estabelece o ponto de partida. Ela identifica, de forma estruturada, onde a solução cria diferenciação real. Atributos como personalização do limite, controle de risco da carteira e aderência à capacidade de pagamento, todos avaliados com nota 5 para a solução proposta frente a notas 1 e 2 das abordagens vigentes, definem o espaço estratégico que o modelo ocupa. A lógica ERRC (Eliminar decisões empíricas, Reduzir subjetividade, Aumentar controle e personalização, Criar otimização matemática integrada) não é apenas um exercício analítico: ela é o roteiro de ruptura com o padrão competitivo atual.

&ensp; O Canvas de Proposta de Valor traduz essa diferenciação estratégica para o vocabulário do cliente. As dores mapeadas, concessão inadequada, processo não escalável, ausência de uma formulação que una risco e retorno, são exatamente os atributos que o Oceano Azul aponta como pontos de baixo desempenho das abordagens tradicionais. Os aliviadores de dor e criadores de ganho do Canvas, por sua vez, correspondem ponto a ponto às ações de "aumentar" e "criar" da Matriz ERRC. Os dois frameworks olham para a solução proposta por ângulos diferentes: um pelo ângulo da competição de mercado, o outro pelo ângulo da necessidade do usuário. O fato de convergirem para as mesmas conclusões reforça a coerência da proposta de valor.

&ensp; A Matriz de Riscos e Oportunidades é o contrapeso necessário a esse otimismo estruturado. Ela não contradiz os dois primeiros frameworks, ela os qualifica. O risco R12, de função objetivo desalinhada ao negócio, é exatamente o risco de que o "criar otimização matemática integrada" do Oceano Azul seja implementado de forma errada, destruindo o valor que os outros frameworks prometem. O risco R05, de concessão de limites excessivos a clientes de alto risco, ameaça diretamente os ganhos mapeados no Canvas — redução de inadimplência e carteira com risco controlado. As oportunidades, por outro lado, espelham os atributos de diferenciação: O01 (personalização granular) e O02 (agilidade frente a choques econômicos) são, essencialmente, os atributos A4 e A5 do Oceano Azul vistos pelo lado do impacto positivo. A Matriz de Riscos, portanto, funciona como o teste de realidade dos outros dois frameworks: ela diz quais condições precisam ser atendidas para que a proposta de valor se materialize.

&ensp; A Análise Financeira fecha o argumento ao quantificar o que os três frameworks anteriores descrevem de forma qualitativa. O ROI de 188% no cenário base é, em essência, a monetização dos ganhos do Canvas — a redução de perdas por inadimplência (R$ 500 mil) e o ganho incremental de interchange (R$ 333 mil) são as versões numéricas dos "criadores de ganho" descritos na seção 3.7. A análise de sensibilidade, que mostra ROI acima de 100% mesmo no cenário pessimista (109%), confirma que os riscos identificados na Matriz, mesmo que se materializem parcialmente, não inviabilizam o projeto. E o custo operacional anual de R$ 120 mil valida a oportunidade O07 do Oceano Azul: escalabilidade operacional sem crescimento proporcional de headcount.

&ensp; Em conjunto, os quatro frameworks formam um argumento encadeado. O Oceano Azul mostra onde criar valor, o Canvas mostra para quem e como, a Matriz de Riscos mostra o que pode impedir essa criação de valor, e a Análise Financeira mostra quanto vale o resultado se os riscos forem gerenciados. A solução proposta não é apenas tecnicamente interessante, ela é estrategicamente posicionada, centrada no cliente, com riscos mapeados e retorno financeiro demonstrável, mesmo sob premissas conservadoras.

## Referências

BANCO PAN S.A. Divulgação de Resultados 4T24. São Paulo: Banco PAN, 7 fev. 2025. Disponível em: https://ri.bancopan.com.br. Acesso em: 27 abr. 2026.

E-COMMERCE BRASIL. **Taxas de intercâmbio: saiba o que muda nas tarifas dos cartões de débito e pré-pago em 2023**. E-Commerce Brasil, 2023. Disponível em: https://www.ecommercebrasil.com.br/noticias/taxas-de-intercambio-tarifas-cartoes-adyen. Acesso em: 28 abr. 2026.

JORNAL DE BRASÍLIA. **Banco Pan cresce e registra lucro de R$ 855 milhões em 2024**. Jornal de Brasília, 2025. Disponível em: https://jornaldebrasilia.com.br/blogs-e-colunas/analice-nicolau/banco-pan-cresce-e-registra-lucro-de-r-855-milhoes-em-2024. Acesso em: 28 abr. 2026.

PORTAL SALÁRIO. **Cientista de Dados (Data Scientist) — Salário Brasil**. Portal Salário, 2026. Disponível em: https://www.salario.com.br/profissao/cientista-de-dados-data-scientist. Acesso em: 28 abr. 2026.

ROBERT HALF. **Guia Salarial 2026: tecnologia e dados**. São Paulo: Robert Half Talent Solutions, 2026.

INFOMONEY. Inadimplência no cartão teve recorde em 2025 mesmo com desemprego baixo. Veja motivos. InfoMoney, São Paulo, 9 fev. 2026. Disponível em: https://www.infomoney.com.br/economia/inadimplencia-cartao-credito-rotativo-recorde-2025/. Acesso em: 23 abr. 2026.

IEDI – INSTITUTO DE ESTUDOS PARA O DESENVOLVIMENTO INDUSTRIAL. Carta IEDI n. 1256. IEDI, São Paulo, 2024. Disponível em: https://www.iedi.org.br/cartas/carta_iedi_n_1256.html. Acesso em: 23 abr. 2026.

Management Solutions. Model Risk Management: Aspectos quantitativos e qualitativos da gestão do risco de modelo. Disponível em: https://www.managementsolutions.com/sites/default/files/publicaciones/pt/Risco-de-modelo.pdf

Unicamp. Modelos de Otimização para Administração de Risco de Crédito baseados nos conceitos de Basiléia II. Disponível em: https://repositorio.unicamp.br/Busca/Download?codigoArquivo=488861&tipoMidia=0
