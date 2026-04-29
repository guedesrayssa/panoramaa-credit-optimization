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


## 3. Canvas de Proposta de Valor

&ensp; O presente Canvas da Proposta de Valor foi construído com o objetivo de mapear, de forma estruturada, o valor gerado pela solução proposta para o desafio do Banco PAN: desenvolver um modelo de otimização linear para a definição de limites pré-aprovados de cartão de crédito. 

&ensp; A ferramenta é utilizada como instrumento analítico aplicado diretamente ao contexto do projeto, partindo das dores reais dos times internos do banco, das restrições de negócio descritas no TAPI e do cenário macroeconômico atual do crédito no Brasil.

&ensp; A análise considera dois níveis de cliente: o cliente direto, representado pelos times de Data Science, Estratégia e Políticas de Crédito que utilizarão o modelo operacionalmente; e o cliente final, os correntistas elegíveis ao cartão, que são impactados indiretamente pela qualidade das decisões de concessão. O Canvas é apresentado na figura a seguir, com cada campo detalhado e justificado nas seções subsequentes. 

&ensp; O grande foco é apoiar a definição ótima de limites pré-aprovados, equilibrando risco e retorno, e garantindo que a solução seja não apenas eficaz, mas também auditável, escalável e alinhada às necessidades estratégicas do banco.

<div align="center">

<sup>Figura 3: Canvas Proposta de valor</sup>

<img src="assets/value-proposition.png" alt="Canvas Proposta de Valor"/>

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
- **Monitoramento e ajustes do modelo — custo anual (R\$60.000):** 1 profissional com aproximadamente 18% de dedicação ao longo de 12 meses, correspondente a recalibrações trimestrais e suporte pontual ao time de políticas de crédito. 0,18 x 12 x R\$27.200 = R\$58.752 ≈ R\$60.000.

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
| Taxa de interchange aplicada | 1,0% | Piso do intervalo de mercado (E-Commerce Brasil, 2023) |

**Cálculo passo a passo:**

```
Clientes adicionalmente ativados = 50.000 x 3% = 1.500 clientes

Receita de interchange sobre novos ativados (12 meses):
  = 1.500 clientes x R$ 800/mês x 12 meses x 1,0% de interchange
  = R$ 144.000,00

Receita incremental sobre clientes já ativos com maior uso:
  Base de ativos atuais = 50.000 x 65% = 32.500 clientes
  Volume adicional transacionado = 32.500 x R$ 800/mês x 1,5% x 12 meses
  Receita incremental = R$ 800 x 32.500 x 1,5% x 12 x 1,0%
  = R$ 46.800,00 → arredondado para R$ 46.000,00 (conservador)

Receita incremental total de interchange:
  = R$ 144.000,00 + R$ 46.000,00
  = R$ 190.000,00
```

**Valor estimado: R$ 190.000,00**

#### Consolidação dos benefícios

| Origem do benefício | Valor estimado |
|---|---|
| Redução de perdas esperadas na carteira piloto | R$ 500.000,00 |
| Ganho incremental de receita | R$ 190.000,00 |
| **Total de benefícios brutos anuais** | **R$ 690.000,00** |


### 4.5 Cálculo do ROI

&ensp; Com todos os componentes levantados, o cálculo do ROI segue a fórmula padrão:

```
ROI = (Benefício Líquido / Investimento Inicial) x 100
```

**Calcular o benefício líquido:**

```
Benefício Líquido = Benefícios Brutos − Custos Anuais
Benefício Líquido = R$ 690.000,00 − R$ 120.000,00
Benefício Líquido = R$ 570.000,00
```

**Calcular o ROI:**

```
ROI = (R$ 570.000,00 / R$ 380.000,00) x 100
ROI = 1,5 x 100
ROI = 150%
```


### 4.6 Interpretação do resultado

&ensp; O ROI estimado de 150% representa um retorno líquido de R\$ 570.000,00 sobre um investimento inicial de R\$ 380.000,00, no horizonte de 1 ano, sob a simplificação didática de que o investimento inicial é integralmente amortizado no primeiro exercício. Traduzido por unidade: para cada R\$ 1,00 investido, o banco recupera o capital e ainda gera R\$ 1,50 adicionais dentro do mesmo período.

&ensp; Esse resultado é financeiramente viável e conservador. Os benefícios foram calculados sobre uma carteira piloto de R\$ 100 milhões. À medida que o modelo for validado e aplicado em escala maior, o potencial de retorno cresce proporcionalmente, enquanto os custos operacionais permanecem praticamente constantes para a escala do piloto.

&ensp; Em um contexto real de contabilidade corporativa, o investimento inicial seria amortizado ao longo de múltiplos exercícios fiscais. Isso reduziria o custo imputado a cada ano e elevaria o ROI anual calculado sobre a parcela amortizada, tornando o projeto ainda mais atrativo do que o número de 150% já sugere.

### 4.7 Análise de sensibilidade

&ensp; Para demonstrar que a viabilidade do projeto não depende de um cenário único e otimista, a tabela abaixo apresenta o ROI sob três cenários distintos, variando apenas a premissa mais sensível do modelo: a redução de inadimplência aplicada à carteira piloto.

| Cenário | Redução de inadimplência | Benefício 1 | Benefício 2 | Benefício bruto | Benefício líquido | ROI |
|---|---|---|---|---|---|---|
| Pessimista | 0,2 p.p. | R$ 200.000,00 | R$ 190.000,00 | R$ 390.000,00 | R$ 270.000,00 | **71%** |
| Base (adotado) | 0,5 p.p. | R$ 500.000,00 | R$ 190.000,00 | R$ 690.000,00 | R$ 570.000,00 | **150%** |
| Otimista | 1,0 p.p. | R$ 1.000.000,00 | R$ 190.000,00 | R$ 1.190.000,00 | R$ 1.070.000,00 | **282%** |

&ensp; Nos cenários base e otimista, o projeto se paga integralmente dentro do primeiro ano, com ROI de 150% e 282% respectivamente. No cenário pessimista, com apenas 0,2 p.p. de redução na inadimplência, um quarto do resultado esperado pelo modelo base, o ROI de 71% indica que o projeto recupera 71% do investimento no primeiro ano e se amortiza completamente ao longo do segundo. Mesmo nesse cenário adverso, o projeto é economicamente viável e gera retorno positivo.



## Referências

BANCO PAN S.A. Divulgação de Resultados 4T24. São Paulo: Banco PAN, 7 fev. 2025. Disponível em: https://ri.bancopan.com.br. Acesso em: 27 abr. 2026.

E-COMMERCE BRASIL. **Taxas de intercâmbio: saiba o que muda nas tarifas dos cartões de débito e pré-pago em 2023**. E-Commerce Brasil, 2023. Disponível em: https://www.ecommercebrasil.com.br/noticias/taxas-de-intercambio-tarifas-cartoes-adyen. Acesso em: 28 abr. 2026.

JORNAL DE BRASÍLIA. **Banco Pan cresce e registra lucro de R$ 855 milhões em 2024**. Jornal de Brasília, 2025. Disponível em: https://jornaldebrasilia.com.br/blogs-e-colunas/analice-nicolau/banco-pan-cresce-e-registra-lucro-de-r-855-milhoes-em-2024. Acesso em: 28 abr. 2026.

PORTAL SALÁRIO. **Cientista de Dados (Data Scientist) — Salário Brasil**. Portal Salário, 2026. Disponível em: https://www.salario.com.br/profissao/cientista-de-dados-data-scientist. Acesso em: 28 abr. 2026.

ROBERT HALF. **Guia Salarial 2026: tecnologia e dados**. São Paulo: Robert Half Talent Solutions, 2026.

INFOMONEY. Inadimplência no cartão teve recorde em 2025 mesmo com desemprego baixo. Veja motivos. InfoMoney, São Paulo, 9 fev. 2026. Disponível em: https://www.infomoney.com.br/economia/inadimplencia-cartao-credito-rotativo-recorde-2025/. Acesso em: 23 abr. 2026.

IEDI – INSTITUTO DE ESTUDOS PARA O DESENVOLVIMENTO INDUSTRIAL. Carta IEDI n. 1256. IEDI, São Paulo, 2024. Disponível em: https://www.iedi.org.br/cartas/carta_iedi_n_1256.html. Acesso em: 23 abr. 2026.