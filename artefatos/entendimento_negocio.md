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
## 2. Matriz de Riscos e Oportunidade

### 2.1 Introdução
A Matriz de Riscos desempenha um papel central na elaboração de projetos e soluções, ao possibilitar a identificação das principais ameaças e oportunidades associadas ao desenvolvimento. A partir desse mapeamento, torna-se viável analisar cenários e definir ações estratégicas para mitigar riscos ou potencializar oportunidades. Além disso, essa ferramenta contribui para que os stakeholders avaliem de forma mais precisa o nível de risco envolvido no projeto.

No projeto de otimização de limites do Banco Pan, a Matriz de Riscos é essencial na construção da solução, a partir da identificação das principais ameaças e oportunidades envolvendo o modelo de Pesquisa Operacional. Essa identificação leva à análise de ações a serem tomadas pelo time de Data Science para mitigar vulnerabilidades técnicas, como a inviabilidade matemática ou ofertas inadequadas de crédito, ao mesmo tempo que auxilia os principais stakeholders a mensurarem os impactos financeiros e operacionais do desenvolvimento.

<div align="center">

<sup>Figura 1: Visão Geral — Matrizes de Risco e Oportunidade</sup>

<img src="assets/matrix-visao-geral.png" alt="Visão Geral das Matrizes de Risco e Oportunidade"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

### 2.2 Matriz de Risco

<div align="center">

<sup>Figura 2: Matriz de Risco</sup>

<img src="assets/matrix-risco.png" alt="Matriz de Risco"/>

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

<sup>Figura 3: Matriz de Oportunidade</sup>

<img src="assets/matrix-oportunidade.png" alt="Matriz de Oportunidade"/>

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