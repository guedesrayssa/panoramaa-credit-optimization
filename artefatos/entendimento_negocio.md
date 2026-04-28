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



* **4. Análise Financeira do Projeto**
  Apresenta uma ánalise preliminar financeira da solução proposta, detalhando investimento inicial, custos operacionais anuais, benefícios ecônomicos estimados e calculo de ROI.

---

## Referências

INFOMONEY. Inadimplência no cartão teve recorde em 2025 mesmo com desemprego baixo. Veja motivos. InfoMoney, São Paulo, 9 fev. 2026. Disponível em: https://www.infomoney.com.br/economia/inadimplencia-cartao-credito-rotativo-recorde-2025/. Acesso em: 23 abr. 2026.

IEDI – INSTITUTO DE ESTUDOS PARA O DESENVOLVIMENTO INDUSTRIAL. Carta IEDI n. 1256. IEDI, São Paulo, 2024. Disponível em: https://www.iedi.org.br/cartas/carta_iedi_n_1256.html. Acesso em: 23 abr. 2026.