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

### 3. Canvas de Proposta de Valor

&ensp; O presente Canvas da Proposta de Valor foi construído com o objetivo de mapear, de forma estruturada, o valor gerado pela solução proposta para o desafio do Banco PAN: desenvolver um modelo de otimização linear para a definição de limites pré-aprovados de cartão de crédito. 

&ensp; A ferramenta é utilizada como instrumento analítico aplicado diretamente ao contexto do projeto, partindo das dores reais dos times internos do banco, das restrições de negócio descritas no TAPI e do cenário macroeconômico atual do crédito no Brasil.

&ensp; A análise considera dois níveis de cliente: o cliente direto, representado pelos times de Data Science, Estratégia e Políticas de Crédito que utilizarão o modelo operacionalmente; e o cliente final, os correntistas elegíveis ao cartão, que são impactados indiretamente pela qualidade das decisões de concessão. O Canvas é apresentado na figura a seguir, com cada campo detalhado e justificado nas seções subsequentes.

<div align="center">

<sup>Figura 3: Canvas Proposta de valor</sup>

<img src="assets/value-proposition.png" alt="Canvas Proposta de Valor"/>

<sup>Fonte: Material produzido pelos autores (2026)</sup>

</div>

#### 3.1. Segmento de Cliente
&ensp; O Canvas da Proposta de Valor parte da premissa de que qualquer solução bem desenhada deve ser ancorada em uma compreensão precisa de quem é o cliente, quais tarefas ele precisa realizar, quais dores enfrenta e quais ganhos busca. No contexto deste projeto, o segmento de cliente opera em dois níveis distintos, ambos relevantes para a avaliação da proposta de valor.

**Cliente Direto: Times Internos do Banco PAN**
&ensp; O usuário imediato da solução é o time de Data Science da área de crédito, que utilizará o modelo no motor de crédito interno, em conjunto com o time de estratégia e políticas de crédito. São eles que alimentam o modelo com dados, calibram parâmetros, interpretam os resultados e decidem pela implantação. O TAPI confirma esse papel ao afirmar que "o uso da solução é feito de maneira conjunta entre o time de Data Science e o time de estratégia de crédito, todos inseridos dentro da estrutura de crédito do banco". Times de TI e Segurança da Informação também são stakeholders relevantes na etapa de integração e governança.
**Cliente Final: Correntistas Elegíveis ao Cartão**
&ensp; O cliente final é impactado indiretamente. O Banco PAN já atende mais de 6 milhões de clientes de cartão no Brasil, com foco declarado em democratização financeira para perfis de renda média e baixa (Browse Bitz, 2025). A qualidade do limite pré-aprovado que cada cliente recebe depende diretamente da eficácia do modelo, um limite bem calibrado aumenta a atratividade do produto e reduz o risco de superendividamento.

#### 3.2. Tarefas do Cliente
&ensp; No fundo, o time de crédito do banco precisa responder a uma pergunta difícil toda vez que um cliente elegível aparece: quanto de limite ofertar? Essa decisão envolve equilibrar risco de inadimplência e retorno esperado, monitorar continuamente o comportamento da carteira e ainda garantir que tudo isso seja documentado e auditável. Esse último ponto virou obrigação legal com a Lei nº 14.181/2021, que exige que as instituições avaliem a real capacidade de pagamento do cliente antes de conceder crédito. No cenário atual, onde a inadimplência do rotativo do cartão atingiu 64,7% em dezembro de 2025, recorde histórico desde 2011, com juros médios de 438% ao ano (Infomoney, 2026), a tarefa de definir limites pré-aprovados se torna ainda mais crítica e complexa.

#### 3.3. Dores
&ensp; O processo atual tem um problema central: os limites são definidos por regras construídas ao longo do tempo, com base em experiência acumulada, e não por uma lógica matemática que otimize risco e retorno simultaneamente. Na prática, isso significa que risco e retorno acabam sendo avaliados de forma separada e sequencial. Primeiro filtra-se pelo score, depois define-se um faixa de limite, sem capturar a interdependência entre as duas dimensões.

&ensp; O resultado mais visível desse processo é a concessão inadequada, ou seja, clientes bons recebem limites menores do que poderiam, e clientes mais arriscados recebem limites que não deveriam ter. Dados do Observatório do Sistema Financeiro da UFRJ mostram que a inadimplência de tomadores de até dois salários mínimos é cerca de 40% maior do que a de tomadores de três a cinco salários, evidência de que esse descompasso entre perfil de risco e limite concedido é um problema estrutural, não pontual. Por fim, sem uma formulação explícita, o processo não escala e não se audita, o que é cada vez mais um risco regulatório real.

#### 3.4. Ganhos
&ensp; Em essência, o banco ganha três coisas com a solução. Primeiro, limites mais adequados ao perfil de cada cliente, o que reduz o risco de superendividamento e aumenta a chance de o produto ser bem utilizado. Segundo, uma carteira com inadimplência controlada: as restrições do modelo garantem que os indicadores de inadimplência física e financeira não piorem em relação ao patamar atual, algo especialmente relevante num cenário em que o endividamento das famílias brasileiras atingiu 80,2% em março de 2026, o maior índice da série histórica desde 2010. Terceiro, um processo padronizado, rastreável e integrável ao motor de crédito interno, que transforma uma decisão que hoje depende de julgamento individual em algo replicável, auditável e escalável.

#### 3.5. Produtos e Serviços
&ensp; A solução é um software de otimização linear desenvolvido em Python, que recebe a base de clientes elegíveis e devolve, para cada um, o limite pré-aprovado ótimo. O modelo pode operar de forma individualizada ou em clusters e considera como função objetivo a maximização do retorno esperado da carteira. Os limites sugeridos são sempre múltiplos de R\$50, com piso de R\$200, e o modelo respeita restrições de risco, capacidade de pagamento e política de crédito definidas pelo banco.

#### 3.6. Aliviadores de Dor e Criadores de Ganho

&ensp; Cada dor mapeada tem um aliviador direto na solução, e cada ganho esperado tem um mecanismo concreto que o gera. A decisão empírica é substituída por uma formulação matemática explícita e auditável. O tratamento sequencial de risco e retorno dá lugar a uma função objetivo única que considera os dois simultaneamente. As concessões inadequadas são evitadas por restrições de alavancagem diferenciadas por perfil de risco ou seja, clientes melhores podem ter limites proporcionalmente maiores, clientes mais arriscados são protegidos por um teto mais conservador. E o processo ganha escala e rastreabilidade por ser desenvolvido em Python, integrável diretamente ao motor de crédito interno do banco.

&ensp; Do lado dos ganhos, a alavancagem diferenciada por faixa de risco é o que garante adequação do limite ao perfil do cliente. As restrições de PD financeiro embutidas no modelo são o que assegura que a inadimplência da carteira não piore. A maximização do interchange líquido de perda esperada é o que gera o maior retorno possível dentro dos limites de risco aceitos. E a formulação documentada é o que torna a decisão rastreável e defensável perante reguladores e stakeholders.
### 4. Análise Financeira do Projeto

#### Introdução

&ensp; Esta seção apresenta uma análise financeira preliminar da solução proposta, com horizonte de 1 ano após a implantação. O objetivo é demonstrar a viabilidade econômica do modelo de otimização de limites pré-aprovados de crédito do Banco PAN, a partir de premissas justificadas e ancoradas em dados públicos de mercado.

&ensp; Como o TAPI não disponibiliza um orçamento fechado para o projeto, todos os valores foram construídos a partir de premissas justificadas, descritas explicitamente ao longo do texto. Nenhum número foi assumido de forma arbitrária — cada estimativa está ancorada em dados públicos do Banco Pan, referências do mercado de tecnologia e características descritas no escopo do próprio projeto.


#### 4.1 Premissas adotadas

##### Motivação dos valores escolhidos

&ensp; O projeto proposto é, essencialmente, uma solução de software analítico desenvolvida internamente. Isso significa que o principal custo é o tempo de trabalho de profissionais especializados (cientistas de dados e engenheiros de sistemas) e não aquisição de equipamentos ou obras físicas. Com base nisso, os valores foram construídos a partir de referências salariais do mercado brasileiro de dados (Portal Salário, 2026) e no volume da carteira de cartão de crédito do Banco Pan divulgado em seus relatórios públicos (Jornal de Brasília, 2025).

&ensp; Os benefícios foram estimados a partir de dois vetores principais: a redução de perdas por inadimplência (via melhor calibração de limites ao perfil de risco do cliente) e o aumento incremental de receita de interchange (via maior adequação do limite à capacidade de uso do cliente, gerando mais transações). Ambos operam por mecanismos distintos e independentes, o que os torna aditivos sem risco de dupla contagem.

##### Delimitação da carteira piloto

&ensp; Os benefícios foram calculados sobre uma carteira piloto de R\$ 100 milhões, e não sobre a carteira total do banco. Essa escolha reflete a realidade de implantações de modelos analíticos em instituições financeiras. A solução é validada primeiro em produção nova (novos clientes aprovados no período), antes de ser estendida à base consolidada. A produção anual de novos cartões representa uma fração da carteira total, estimar 100 milhões como escopo do piloto é compatível com uma instituição do porte do Banco PAN e com o horizonte de 12 meses do projeto.


#### 4.2 Investimento inicial

&ensp; O investimento inicial contempla tudo o que é necessário para que a solução saia do papel e chegue ao ambiente de produção do banco, do desenvolvimento até a homologação e integração com o motor de crédito interno.

| Item | Descrição | Valor |
|---|---|---|
| Desenvolvimento do modelo e lógica de otimização | Formulação da função objetivo, codificação em Python, testes do solver e ajuste das restrições de negócio | R$ 180.000,00 |
| Integração com dados e sistemas | Conexão com as bases de dados internas, adequação ao motor de crédito e pipelines de ingestão | R$ 120.000,00 |
| Testes, validação e governança | Validação técnica e de negócio, testes de estresse do modelo, adequação à LGPD e documentação de segurança de dados | R$ 80.000,00 |
| **Total do investimento inicial** | | **R$ 380.000,00** |

*Premissa declarada: os profissionais envolvidos no desenvolvimento são do próprio time de Data Science do banco (conforme indicado no TAPI), o que evita o custo adicional de consultorias externas. Os valores acima representam o custo de oportunidade do time dedicado ao projeto durante o período de desenvolvimento, isto é, o valor que esses profissionais deixam de gerar em outras iniciativas do banco enquanto estão alocados neste projeto. Os montantes foram calculados com base nas faixas salariais de cientistas de dados sênior, que variam entre R\$ 14.000 e R\$ 18.000 mensais (Portal Salário, 2026), acrescidas de encargos trabalhistas estimados em 70%, compatíveis com o regime CLT.*


#### 4.3 Custos operacionais anuais

&ensp; Após a implantação, a solução exige manutenção contínua para garantir que o modelo permaneça aderente à realidade da carteira e às eventuais mudanças nas políticas de crédito do banco.

| Item | Descrição | Valor |
|---|---|---|
| Monitoramento e ajustes do modelo | Acompanhamento da performance do modelo, recalibrações periódicas dos parâmetros e restrições, e suporte ao time de políticas de crédito | R$ 60.000,00 |
| Infraestrutura e suporte analítico | Processamento em nuvem para execução do solver, armazenamento de logs e relatórios analíticos para as áreas de negócio | R$ 60.000,00 |
| **Total dos custos anuais** | | **R$ 120.000,00** |

*Premissa declarada: o custo de infraestrutura de R\$ 60.000/ano (aproximadamente R\$ 5.000/mês) é uma estimativa conservadora para cargas computacionais de otimização linear sobre bases de dados de cartão de crédito em ambiente de nuvem, compatível com os preços praticados pelos principais provedores de computação em nuvem no Brasil.*

#### 4.4 Benefícios econômicos estimados

&ensp; Os benefícios do projeto se materializam por dois caminhos distintos, ambos diretamente ligados ao problema que o modelo resolve.

##### Benefício 1: Redução de perdas esperadas na carteira piloto

**Premissa:** o modelo de otimização linear, ao calibrar os limites de crédito de forma mais precisa para cada perfil de cliente, reduz a exposição do banco a clientes com maior probabilidade de inadimplência.

&ensp; Considerando a carteira piloto de R$ 100 milhões e uma redução de 0,5 p.p. na inadimplência esperada, resultado modesto para uma solução que substitui uma decisão empírica por um modelo sistemático, o cálculo da redução de perdas é direto:

```
Redução de perdas = Carteira piloto × Redução de inadimplência
Redução de perdas = R$ 100.000.000,00 × 0,5%
Redução de perdas = R$ 500.000,00
```

**Valor estimado: R$ 500.000,00**

##### Benefício 2: Ganho incremental de receita com melhor adequação do limite e uso do cartão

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
Clientes adicionalmente ativados = 50.000 × 3% = 1.500 clientes

Receita de interchange sobre novos ativados (12 meses):
  = 1.500 clientes × R$ 800/mês × 12 meses × 1,0% de interchange
  = R$ 144.000,00

Receita incremental sobre clientes já ativos com maior uso:
  Base de ativos atuais = 50.000 × 65% = 32.500 clientes
  Volume adicional transacionado = 32.500 × R$ 800/mês × 1,5% × 12 meses
  Receita incremental = R$ 800 × 32.500 × 1,5% × 12 × 1,0%
  = R$ 46.800,00 → arredondado para R$ 46.000,00 (conservador)

Receita incremental total de interchange:
  = R$ 144.000,00 + R$ 46.000,00
  = R$ 190.000,00
```

**Valor estimado: R$ 190.000,00**

##### Consolidação dos benefícios

| Origem do benefício | Valor estimado |
|---|---|
| Redução de perdas esperadas na carteira piloto | R$ 500.000,00 |
| Ganho incremental de receita | R$ 190.000,00 |
| **Total de benefícios brutos anuais** | **R$ 690.000,00** |


#### 4.5 Cálculo do ROI

&ensp; Com todos os componentes levantados, o cálculo do ROI segue a fórmula padrão:

```
ROI = (Benefício Líquido / Investimento Inicial) × 100
```

**Calcular o benefício líquido:**

```
Benefício Líquido = Benefícios Brutos − Custos Anuais
Benefício Líquido = R$ 690.000,00 − R$ 120.000,00
Benefício Líquido = R$ 570.000,00
```

**Calcular o ROI:**

```
ROI = (R$ 570.000,00 / R$ 380.000,00) × 100
ROI = 1,5 × 100
ROI = 150%
```


#### 4.6 Interpretação do resultado

&ensp; O ROI estimado de 150% indica que, para cada R\$ 1,00 investido no projeto, o banco obtém R\$ 1,50 de retorno líquido, ou seja, recupera integralmente o capital investido e ainda gera R\$ 0,50 adicionais dentro do mesmo ano. Em termos absolutos, o projeto gera um excedente líquido de R\$ 570.000,00 sobre um investimento inicial de R\$ 380.000,00.

&ensp; Esse resultado é financeiramente viável e conservador. Os benefícios foram calculados sobre uma carteira piloto de R\$ 100 milhões. À medida que o modelo for validado e aplicado em escala maior, o potencial de retorno cresce proporcionalmente, enquanto os custos operacionais permanecem praticamente constantes para a escala do piloto.

&ensp; Cabe destacar que esta análise trata o investimento inicial como integralmente amortizado no primeiro ano, simplificação adotada por ser o horizonte de análise do projeto. Em um contexto real, o investimento seria amortizado ao longo de múltiplos exercícios, o que reduziria o custo imputado a cada ano e, consequentemente, elevaria o ROI anual calculado sobre a parcela amortizada.

#### 4.7 Análise de sensibilidade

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