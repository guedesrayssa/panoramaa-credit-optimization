# Interpretação Econômica do Modelo de Otimização de Limite de Crédito
---

## Introdução

&ensp; A instituição financeira parceira opera no segmento de crédito ao consumidor com uma carteira de cartões de crédito pré-aprovados cuja política de concessão, até recentemente, era definida por matrizes empíricas construídas ao longo do tempo por analistas de crédito. Esse processo, embora experiente, trata risco e retorno como dimensões sequenciais e desconectadas: primeiro filtra-se o cliente por faixas de score, depois aplica-se uma régua de limite baseada em renda declarada. O resultado é uma decisão que não é ótima por construção, ela reflete a ordem em que as regras foram aplicadas, não a combinação que maximizaria o retorno dado o risco aceito.

&ensp; O modelo desenvolvido em parceria com a instituição financeira parceira responde a esse problema formulando a concessão de limites como um problema de otimização: dado um conjunto de clientes elegíveis com perfis distintos de risco, propensão à contratação e capacidade de pagamento, o modelo determina, simultaneamente, o limite ótimo para cada cliente, maximizando o retorno esperado da carteira como um todo e respeitando tetos de inadimplência definidos pela política interna do parceiro. Não se trata de uma regra de negócio ou de um scorecard estático, é uma formulação matemática que unifica, em uma única decisão estruturada, variáveis que antes eram avaliadas separadamente, como probabilidade de default, taxa de interchange, capacidade de pagamento e apetite de risco da carteira.

&ensp; Este documento não descreve o modelo matemático nem seus aspectos computacionais. Seu objetivo é traduzir, em linguagem de negócio, o que o modelo efetivamente decide: quem recebe crédito e por quê, qual a lógica econômica por trás dessas escolhas, quais políticas da instituição financeira estão codificadas em suas restrições, e quais são as implicações estratégicas da adoção dessa abordagem para o parceiro de projeto. A análise parte dos resultados do modelo e busca responder à pergunta central de qualquer ferramenta prescritiva aplicada a crédito: o modelo toma decisões que o parceiro deveria tomar?

---

## 1. Interpretação Econômica da Função Objetivo


### 1.1 O que a função objetivo representa economicamente?

&ensp; O modelo está maximizando o resultado financeiro líquido esperado da carteira de cartões pré-aprovados, medido como a diferença entre a receita esperada de interchange e a perda esperada por inadimplência, ponderada pela probabilidade de cada cliente de fato contratar o produto.

&ensp; Em linguagem de negócio, isso significa que, para cada cliente elegível, o modelo calcula uma estimativa de quanto ele vai render ao banco ao longo de um ano de uso do cartão, descontando o quanto o banco espera perder caso esse cliente não pague. Esse resultado esperado por cliente é então multiplicado pela chance de ele efetivamente contratar o cartão quando receber a oferta. A soma desse retorno esperado ajustado por conversão, para todos os clientes, é o número que o modelo busca maximizar ao definir os limites.

&ensp; A grandeza econômica central, portanto, não é a receita bruta, nem o volume de crédito concedido, nem a inadimplência minimizada isoladamente. É o resultado esperado líquido da carteira ofertada: quanto o banco espera ganhar, na realidade, após considerar que parte dos clientes não irá contratar e que parte dos que contratarem não irá pagar. O modelo não trata receita e risco como objetivos concorrentes que precisam ser equilibrados manualmente, ele os funde em uma única grandeza econômica e a maximiza de forma simultânea.

&ensp; A fonte de receita modelada é o interchange: a remuneração que o banco emissor recebe sobre cada real transacionado no cartão. O modelo assume que o cliente utiliza, em média, 75% do limite concedido ao longo do mês e que o banco retém 1,75% sobre esse volume transacionado como receita, taxa confirmada pelo parceiro. Quanto maior o limite ofertado a um cliente rentável, maior o volume esperado de transações e, portanto, maior a receita de interchange acumulada ao longo dos 12 meses de horizonte do modelo. A perda esperada, por sua vez, é proporcional ao mesmo limite: é o produto entre a probabilidade calibrada de inadimplência do cliente, a fração do limite que o banco não recupera em caso de default (80%) e o próprio limite concedido. O modelo decide, para cada cliente, qual limite maximiza a diferença entre esses dois termos, e o faz para toda a carteira ao mesmo tempo.

### 1.2 Lógica de geração de valor

&ensp; A lógica central de geração de valor do modelo é tratar cada oferta de limite como uma decisão de investimento: o banco "aplica" crédito em um cliente, recebe de volta receita de interchange à medida que o cartão é usado, e absorve uma perda caso o cliente não honre a dívida. O modelo calcula, para cada cliente, qual é o retorno líquido esperado dessa aplicação ao longo de um ano, receita de transações menos o custo esperado com inadimplência, e define o limite que maximiza esse retorno para a carteira como um todo. Quanto mais um cliente usa o cartão e menor é sua chance de não pagar, mais rentável ele é, e maior o limite que o modelo recomenda.

&ensp; A diferenciação entre clientes "bons" e "ruins" não é feita pelo risco isoladamente, mas pela rentabilidade esperada. Clientes que, mesmo inadimplindo, custariam menos ao banco do que gerariam de receita são considerados viáveis e entram na carteira. Clientes cujas perdas esperadas superam qualquer receita possível de interchange, independentemente do limite ofertado, são descartados antes da otimização, pois não existe limite que os torne lucrativos. Dentro do grupo de clientes viáveis, o modelo ainda gradua o tamanho da oferta pelo perfil de risco: clientes de baixo risco recebem limites proporcionalmente maiores em relação à sua capacidade de pagamento, enquanto clientes de risco mais elevado recebem limites mais contidos pois o custo de uma eventual inadimplência pesa mais quando a exposição é alta. O resultado prático é uma carteira que favorece explicitamente o bom pagador frequente: é esse o perfil que maximiza o retorno do modelo.

&ensp; O modelo toma suas decisões com foco no resultado esperado do primeiro ano de relacionamento. Isso significa que a pergunta que ele responde é: "dado o perfil deste cliente hoje, qual limite gera o melhor resultado líquido para o banco nos próximos doze meses?" — não ao longo de cinco anos, não considerando o histórico de relacionamento, não antecipando o crescimento de uso futuro. Essa janela de um ano é a unidade de decisão do modelo: cada safra de clientes é analisada de forma independente. A implicação estratégica é direta — o modelo é desenhado para gerar resultado no curto prazo, não para construir relacionamentos de longo prazo. Ele não distingue um cliente que vai gerar retorno constante por dez anos de um que vai gerar o mesmo retorno apenas no primeiro ano e depois cancelar o cartão.

### 1.3 Distorções econômicas potenciais

&ensp; A primeira distorção estrutural da função objetivo é o incentivo a maximizar exposição em todo cliente rentável, sem penalizar concentração de portfólio. Como a rentabilidade marginal de cada cliente é positiva e constante por unidade de limite, o modelo sempre empurra o limite de cada cliente aprovado até o teto máximo permitido pelas restrições — capacidade ajustada por risco ou limite máximo, o que for menor. Isso é economicamente correto para cada cliente individualmente, mas produz uma carteira concentrada nos perfis de risco mais favorecidos pelo breakeven de rentabilidade. Se uma faixa específica de PD calibrada (por exemplo, clientes com inadimplência entre 5% e 10%) representar a maioria da base elegível, o modelo alocará o máximo de crédito para todos eles simultaneamente, sem nenhum mecanismo interno de diversificação. A contenção dessa concentração depende inteiramente das restrições externas de inadimplência financeira — e não da função objetivo em si.

&ensp; A segunda distorção é a ausência da receita de juros rotativos na função objetivo. O interchange representa apenas uma parte da receita de cartão de crédito. No mercado brasileiro, a principal fonte de margem para o banco emissor é o crédito rotativo, os juros cobrados quando o cliente não paga a fatura integralmente. Ao modelar apenas o interchange, o modelo ignora sistematicamente uma fonte de receita que, na prática, eleva a rentabilidade de clientes que utilizam o cartão como instrumento de crédito, e não apenas de pagamento. O efeito colateral dessa omissão é duplamente importante: o modelo pode subestimar o valor de clientes que fariam uso intensivo do rotativo e, ao mesmo tempo, pode superestimar o valor de clientes altamente transacionais que nunca revolverão saldo. A escolha de modelar apenas o interchange é uma simplificação deliberada que mantém o problema linear e evita incentivar concessões orientadas a capturar juros rotativos, o que seria problemático do ponto de vista de superendividamento, mas representa uma lacuna real na métrica de rentabilidade.

&ensp; A terceira distorção é a miopia de curto prazo imposta pelo horizonte de 12 meses. A função objetivo otimiza o resultado esperado de uma safra anual de clientes, tratando cada ciclo de concessão como isolado. Clientes que demoram para ativar o cartão, que aumentam o uso progressivamente ao longo do relacionamento ou que se tornam âncoras de cross-sell em produtos mais rentáveis ao banco ficam fora do horizonte de cálculo. Em termos de valor de vida do cliente (LTV), o modelo captura apenas o primeiro ano, ignorando que a rentabilidade de um portfólio de cartões se constrói e se deteriora ao longo de múltiplas safras. Um cliente que gera retorno modesto no primeiro ano mas tem alta retenção e expansão de uso nos anos seguintes recebe o mesmo tratamento que um cliente de alto giro no curto prazo: o modelo não diferencia valor imediato de valor sustentável.

&ensp; A quarta distorção é a ausência do custo de capital regulatório. Cada real de limite aprovado consome capital Tier 1 do banco segundo os critérios de Basileia, porque representa uma exposição de crédito que exige alocação de capital proporcional ao risco. Esse custo de capital tem um retorno mínimo exigido, o custo de oportunidade do capital alocado, que não está capturado na função objetivo. Na prática, isso significa que o modelo pode recomendar a concessão de limites que são rentáveis antes do custo de capital mas que destroem valor quando esse custo é descontado, especialmente em segmentos de risco médio onde o spread de interchange é apertado. A desconsideração do consumo de capital também impede que o modelo responda corretamente a cenários de restrição de capital no banco: sob pressão de índice de Basileia, o modelo continuaria recomendando o máximo de exposição para todos os clientes rentáveis, sem nenhum mecanismo de repriorização baseado em eficiência de capital.

### 1.4 Valor econômico gerado pela otimização

&ensp; Uma forma direta de quantificar o que a função objetivo entrega é comparar a carteira produzida pelo modelo com o resultado que seria obtido por uma política de régua única, isto é, aprovar o mesmo número de clientes e conceder o mesmo volume total de crédito, mas sem otimização: selecionando clientes de forma não diferenciada, o que resultaria numa carteira com a PD média da base completa.

&ensp; A tabela abaixo utiliza os resultados da execução consolidada do modelo sobre 1.826.035 clientes reais da instituição financeira parceira. O cenário "régua única" assume a mesma exposição total e o mesmo número de aprovações, mas com seleção não otimizada, cuja PD esperada corresponderia à média da base processada (4,51%).

&ensp; As linhas de receita e perda esperada da tabela são calculadas de forma direta, multiplicando taxa, utilização, horizonte e PD pela exposição total, sem ponderar pela probabilidade de conversão de cada cliente. Esse cálculo isola o efeito puro da seleção de risco e é o que permite comparar os dois cenários linha a linha, já que a receita bruta depende do volume transacionado, não de quem transaciona. Ele não corresponde, porém, ao valor que o modelo de fato otimiza e entrega na prática, que pondera o retorno de cada cliente pela chance de ele efetivamente contratar o produto, conforme descrito na seção 1.1. Por isso a tabela traz as duas camadas: o resultado potencial sem essa ponderação, útil para isolar o efeito da seleção de risco, e o resultado real registrado na execução consolidada do modelo sobre a base completa.

<div align="center">

| | **Modelo Otimizado** | **Régua Única** |
|:---|---:|---:|
| Clientes aprovados | 621.361 | 621.361 |
| Total de limites concedidos | R$ 1,246 bilhão | R$ 1,246 bilhão |
| PD média da carteira | 1,52% | 4,51% |
| Perda esperada anual (potencial, sem ponderação por conversão) | R$ 15,1 milhões | R$ 45,0 milhões |
| Receita de interchange anual (potencial, sem ponderação por conversão) | R$ 196,3 milhões | R$ 196,3 milhões |
| Resultado líquido potencial (sem ponderação por conversão) | R$ 181,2 milhões | R$ 151,3 milhões |
| **Resultado líquido real (valor objetivo do solver, ponderado por conversão)** | **R$ 91,9 milhões** | não aplicável (cenário contrafactual, nunca submetido ao solver) |

<sup>Tabela 1: Comparação entre carteira otimizada e régua única, mesma exposição, seleção diferente. Perda esperada potencial = PD média × LGD (80%) × exposição total. Receita de interchange potencial = taxa (1,75%) × utilização (75%) × 12 meses × exposição total. O resultado líquido real do Modelo Otimizado é o valor objetivo (R$ 91.905.840,76) registrado na execução consolidada do solver sobre a base completa, que pondera cada cliente pela probabilidade de conversão; a régua única, por ser um cenário contrafactual nunca submetido ao solver, não possui um valor objetivo real comparável. Fonte: Autoria própria (2026), com dados de execução real do projeto.</sup>

</div>

&ensp; O resultado da comparação isolando o efeito da seleção é direto: a otimização gera aproximadamente R\$ 30 milhões a menos em perda esperada potencial, com a mesma receita potencial de interchange e o mesmo volume de crédito concedido. Esse ganho vem exclusivamente da seleção, o modelo direciona os R$ 1,246 bilhão de exposição para clientes com PD média de 1,52%, enquanto uma política não otimizada alocaria o mesmo valor sobre uma carteira com PD média de 4,51%, triplicando a perda esperada potencial. A receita potencial permanece idêntica nos dois cenários porque depende do volume transacionado, não de quem transaciona, embora essa igualdade deixe de valer no resultado real ponderado por conversão, já que cada cliente tem uma propensão diferente a efetivamente usar o cartão. O valor que o modelo de fato entregou na execução consolidada sobre a base completa foi de R\$ 91,9 milhões, equivalente a cerca de 51% do potencial de R\$ 181,2 milhões calculado sem ponderação por conversão. Essa diferença não é um defeito de cálculo, é a própria função objetivo cumprindo o que a seção 1.1 descreve, maximizar o retorno esperado ajustado por conversão, e não a receita bruta de uma carteira hipotética em que todo cliente aprovado efetivamente contrata e usa o cartão.

&ensp; A figura abaixo mostra como o modelo distribui a taxa de aprovação ao longo das faixas de risco da base. Evidência de que a seleção não é arbitrária, mas concentrada nos perfis de menor inadimplência esperada.

<div align="center">

![Taxa de aprovação por faixa de risco](../../assets/resultado_base_completa_pd_taxa_aprovacao.png)

<sup>Figura 1: Taxa de aprovação por faixa de PD calibrada — execução consolidada sobre 1.826.035 clientes. A aprovação cai a praticamente zero acima de ~5,6% de PD, concentrando-se nas faixas de menor risco. Fonte: Autoria própria (2026).</sup>

</div>

&ensp; Esse resultado, tanto no potencial de R$ 181,2 milhões sem ponderação por conversão quanto no valor real de R$ 91,9 milhões que o modelo de fato entregou, traduz em termos financeiros concretos o que a função objetivo faz: ela não apenas escolhe quem recebe crédito, ela escolhe de forma que cada real de limite concedido carregue o menor custo de inadimplência possível, maximizando a margem esperada da carteira sem alterar o volume de crédito ofertado.

---

## 2. Interpretação das Restrições como Políticas de Negócio


### 2.1 Mapeamento entre restrições e políticas bancárias

&ensp; Cada restrição do modelo nasceu de uma decisão de negócio que já existia antes da otimização, ela apenas a transforma em um número que o solver respeita de forma exata, todas as vezes, para todos os clientes. Isso é diferente do que acontecia com as matrizes empíricas usadas anteriormente, em que a política de crédito vivia na cabeça do analista e era aplicada de forma mais ou menos consistente dependendo do caso. No modelo, a política está escrita na própria estrutura matemática do problema, o que significa que ela é cumprida com a mesma rigidez para o primeiro cliente da base e para o milionésimo.

&ensp; Vale separar dois tipos de restrição que aparecem no fluxo de decisão, porque eles representam naturezas diferentes de política. O primeiro tipo são os filtros aplicados antes da otimização propriamente dita, que funcionam como barreiras de entrada, um cliente que não passa por eles nem chega a competir pelo crédito disponível. O segundo tipo são as restrições que entram de fato na conta de otimização, e que moldam o quanto cada cliente aprovado recebe, não se ele entra ou não. Por fim, há ainda ajustes feitos depois que o modelo decide o limite ótimo, que adequam o número matemático à realidade operacional do produto.

&ensp; A primeira barreira de entrada é a exclusão de perfis restritos pela política de concessão do banco, um sinalizador que identifica clientes que, por critérios internos de elegibilidade, simplesmente não podem receber o produto, independentemente de quão rentáveis pareçam ser. Esses clientes nunca chegam a ser avaliados pelo modelo. A segunda barreira é puramente econômica, o modelo descarta antecipadamente qualquer cliente cuja perda esperada por inadimplência supere, por construção, a receita de interchange que ele poderia gerar em um ano, qualquer que seja o limite ofertado. Essa segunda barreira não é uma regra escrita em um manual de política de crédito, ela é a tradução matemática de um princípio de bom senso bancário, o banco não deve emprestar dinheiro para perder dinheiro, e o modelo a aplica antes de gastar qualquer esforço de otimização nesses casos.

&ensp; Já dentro da otimização, a restrição que governa o tamanho do limite de cada cliente aprovado representa a política de concessão responsável vinculada à capacidade de pagamento. O limite nunca pode superar o produto entre a capacidade de pagamento do cliente e um multiplicador de alavancagem que varia conforme a faixa de risco, nem o teto absoluto de R\$ 25 mil definido pelo banco para qualquer cliente individual. Essa é, na prática, a política que impede o produto de virar uma fonte de sobre-endividamento: o multiplicador implementado é de 1,50 para PD calibrada de até 2%, 1,20 entre 2% e 5%, 1,00 entre 5% e 10%, 0,60 entre 10% e 20% e 0,30 acima de 20%, de modo que clientes de risco muito baixo podem receber até 1,5 vez sua capacidade comprovada, o que é normal em cartão de crédito por se tratar de um limite rotativo pago a cada ciclo, enquanto clientes de risco mais alto têm essa alavancagem reduzida a menos de um terço da própria capacidade, justamente para que a exposição do banco a esse cliente fique contida.

&ensp; A segunda restrição que entra na otimização é o teto de inadimplência financeira da carteira, fixado em 2% de PD média ponderada pelo volume de crédito concedido, o limite máximo que essa média, calculada sobre toda a carteira aprovada, pode atingir. Essa restrição representa o apetite de risco definido pela área de Política de Crédito do banco, ela não olha para um cliente isolado, mas para a carteira como um todo, e impede que o modelo concentre volume em clientes de risco elevado mesmo que cada um deles, individualmente, pareça rentável o suficiente para passar pelo filtro econômico inicial. É essa restrição que faz o modelo balancear apetite de retorno com disciplina de carteira.

&ensp; Depois que o solver entrega o limite ótimo de cada cliente, dois ajustes operacionais entram em cena. O primeiro é o piso mínimo de concessão de R\$ 200, ofertas calculadas pelo modelo abaixo desse valor são zeradas, porque um limite muito pequeno tem baixa atratividade para o cliente e custo operacional de manutenção do produto desproporcional ao retorno que gera, não há benefício de negócio em manter esse cliente na carteira com um cartão que ele provavelmente não vai usar. O segundo é a verificação, depois de todos os ajustes, de que a inadimplência média dos clientes efetivamente ofertados não ultrapassa o teto de inadimplência física definido pelo parceiro, uma segunda camada de controle de risco, complementar ao teto financeiro, que olha para a proporção de clientes inadimplentes na carteira e não para o volume de crédito exposto a eles.

&ensp; A tabela abaixo consolida esse mapeamento, do filtro de entrada ao ajuste final, na ordem em que cada restrição é aplicada ao longo do fluxo de decisão.

<div align="center">

| Restrição | Política Bancária Representada | Risco Controlado |
|:---|:---|:---|
| Exclusão de perfis restritos (flag de elegibilidade) | Política de elegibilidade e compliance na concessão de crédito | Risco de compliance e reputacional |
| Filtro de retorno esperado positivo | Princípio de sustentabilidade econômica mínima da concessão, o banco não oferta crédito que já nasce deficitário | Risco de concessão estruturalmente deficitária |
| Capacidade de pagamento ajustada por risco e teto máximo de R\$ 25 mil | Política de concessão responsável, com alavancagem proporcional ao perfil de risco do cliente | Risco de sobre-endividamento do cliente e de concentração individual de exposição |
| Teto de inadimplência financeira ponderada da carteira | Apetite de risco da carteira definido pela área de Política de Crédito | Risco de crédito agregado da carteira |
| Piso mínimo de concessão de R\$ 200 | Viabilidade operacional mínima da oferta | Risco operacional, custo de manutenção do produto superior ao retorno gerado |
| Teto de inadimplência física monitorado após a otimização | Controle complementar de apetite de risco, por proporção de clientes inadimplentes e não por volume financeiro exposto | Risco de concentração de clientes inadimplentes na carteira ofertada |

<sup>Tabela 2: Mapeamento das restrições do modelo às políticas de negócio que elas representam. Fonte: Autoria própria (2026).</sup>

</div>

&ensp; O que essa tabela deixa claro é que o modelo não substitui a política de crédito do banco, ele a incorpora. Cada parâmetro que hoje é fornecido pela área de Política, o teto de inadimplência, o limite máximo, a faixa de alavancagem por risco, continua sendo uma decisão de negócio tomada por pessoas. O que muda é que essa decisão, uma vez tomada, passa a ser aplicada de forma matematicamente consistente sobre toda a base de clientes, sem exceções pontuais e sem a variabilidade natural de um processo manual.

### 2.2 Análise de sensibilidade econômica das restrições

&ensp; Como o modelo é uma otimização linear, cada restrição carrega embutido um preço, o quanto a carteira ganharia ou perderia de retorno esperado se aquele limite fosse movido em uma unidade. Esse preço só existe de fato para as restrições que estão pressionando a solução no momento, isto é, para os clientes em que o limite ótimo bateu exatamente no teto permitido. Restrições que sobram folga não custam nada na margem, mexer nelas não muda em nada o resultado da carteira. Essa distinção entre o que está apertado e o que está com espaço de manobra é o ponto de partida de qualquer conversa sobre relaxar ou apertar política de crédito, porque ignora a intuição e responde com um número.

&ensp; Antes de chegar a qualquer restrição que entre de fato na otimização, os dois filtros aplicados na entrada do fluxo também têm uma leitura de sensibilidade econômica, mesmo sem produzir um preço sombra no sentido estrito do termo, porque agem fora do LP e não aparecem no tableau do solver. O primeiro é a exclusão de perfis restritos pela política de elegibilidade do banco. Relaxar esse filtro, isto é, reduzir o conjunto de perfis automaticamente vetados, não tem efeito sobre o cálculo de risco e retorno do modelo, ele simplesmente amplia o número de clientes que chegam a competir pelo crédito disponível, alguns dos quais podem ser tão rentáveis quanto qualquer cliente já aprovado. Apertar esse filtro, ampliando os critérios de exclusão, tem o efeito inverso, reduz a base elegível e, com ela, a receita potencial da carteira, mesmo que o motivo da exclusão nada tenha a ver com risco de crédito. O custo de oportunidade dessa restrição não aparece em nenhum preço sombra do solver, porque ela age antes da otimização, ele só pode ser estimado simulando o modelo com e sem a exclusão de um determinado grupo de perfis e comparando o retorno esperado das duas carteiras, um exercício de simulação contrafactual, não uma leitura direta de tableau.

&ensp; O segundo filtro de entrada, o de retorno esperado positivo, tem uma lógica de sensibilidade mais rica, porque o ponto de corte não é um valor fixo escolhido diretamente pelo banco, ele é o resultado de uma combinação de parâmetros, taxa de interchange, utilização do limite, horizonte de doze meses e perda dada a inadimplência. Relaxar esse filtro, na prática, não significa mudar uma regra de negócio isolada, significa que algum desses parâmetros melhorou, por exemplo, uma redução na perda dada a inadimplência graças a uma política de cobrança mais eficiente desloca o ponto de corte para cima, passando a admitir clientes de risco mais alto que antes eram descartados por gerarem prejuízo estrutural, qualquer que fosse o limite ofertado. Apertar o filtro acontece pelo caminho inverso, uma deterioração na perda dada a inadimplência ou uma queda na taxa de interchange reduz o ponto de corte e expulsa do conjunto elegível justamente os clientes que estavam na margem, ainda que fossem clientes que antes geravam retorno positivo, mesmo que pequeno. O custo de oportunidade aqui é mensurável de forma direta, é a soma do retorno esperado de todos os clientes na faixa de risco entre o ponto de corte antigo e o novo, uma faixa inteira da base que entra ou sai da carteira de uma só vez a cada movimento desses parâmetros, o que torna esse filtro o mais sensível e o de maior alavancagem sistêmica entre as restrições de entrada do modelo.

&ensp; Com os parâmetros efetivamente implementados, esse ponto de corte equivale a uma PD calibrada de aproximadamente 19,69% — (12 × 1,75% × 75%) / 80% —, acima da qual qualquer cliente gera prejuízo estrutural a qualquer limite e é descartado antes da otimização. É um corte bem mais permissivo do que a faixa de aprovação observada na execução real: a Figura 1 mostra aprovação nula acima de 5,29% de PD, menos de um terço do ponto de corte teórico do filtro. Essa diferença mostra que não é o filtro de retorno positivo que exclui a maior parte dos clientes de risco médio-alto, é a combinação entre a queda do multiplicador de alavancagem acima de 10% de PD (de 1,00 para 0,60 e depois para 0,30) com o teto de inadimplência financeira da carteira, que juntos tornam pouco atrativo ofertar limite a esses clientes mesmo quando, isoladamente, eles ainda passariam pelo filtro econômico de entrada.

&ensp; A restrição de capacidade ajustada por risco, combinada ao teto absoluto de R\$ 25 mil por cliente, é a que mais frequentemente está pressionando a solução, já que o modelo empurra todo cliente rentável até esse teto por construção. Relaxar essa restrição, seja aumentando os multiplicadores de alavancagem por faixa de risco, seja elevando o teto de R$ 25 mil, não traz nenhum cliente novo para a carteira, os clientes elegíveis já estão todos sendo considerados, o efeito é dar mais limite aos que já foram aprovados. Para os clientes de risco baixo, cujo retorno por real de limite é alto, essa folga adicional é praticamente lucro puro, cada real extra de capacidade gera quase integralmente a margem unitária do cliente em retorno esperado. Para os clientes na faixa de risco mais alta dentro da carteira aprovada, a mesma folga adicional vale muito menos, porque a margem por real de limite já está próxima de zero. Apertar essa restrição tem o efeito inverso e atinge primeiro, e exclusivamente, os clientes cujo limite hoje está no teto, sem afetar quem já está limitado pela própria capacidade de pagamento informada. O custo de oportunidade é mensurável de forma direta, é a soma da margem unitária dos clientes que hoje estão no teto, multiplicada pela variação de limite permitida, o que significa que o banco pode estimar, antes de mudar a política, quanto de produção financeira adicional cada ponto percentual de alavancagem extra efetivamente compra. Em termos concretos, um cliente na faixa de risco mais baixa (PD calibrada até 2%) tem margem unitária líquida de 15,75% ao ano sobre cada real de limite, o produto entre a receita de interchange potencial (1,75% × 75% × 12 meses) e uma perda esperada praticamente nula nessa faixa: para esse cliente, cada R\$ 1.000 adicionais de teto, antes de ponderar pela chance de conversão, vale R\$ 157,50 de margem esperada por ano. Para um cliente próximo do ponto de corte de 19,69% de PD, a mesma margem unitária se aproxima de zero, e o mesmo R\$ 1.000 adicional de teto vale apenas centavos. É essa diferença concreta entre faixas de risco, e não uma estimativa qualitativa, que deveria orientar para qual segmento relaxar o teto de R\$ 25 mil de fato compraria retorno.

&ensp; O teto de inadimplência financeira ponderada da carteira tem uma lógica de sensibilidade diferente, porque é uma restrição de carteira, não de cliente individual. Relaxar esse teto libera espaço para o modelo aumentar a exposição justamente nos clientes de maior risco dentro do conjunto já aprovado, são eles que mais rapidamente elevam a inadimplência ponderada quando recebem mais limite, e são eles que o modelo represa primeiro quando o teto está apertado. Apertar o teto força o efeito contrário, o modelo precisa cortar limite exatamente dos clientes de maior risco dentro da carteira ofertada para voltar a respeitar a restrição, o que reduz a inadimplência esperada mas também sacrifica parte do retorno desses clientes, que individualmente ainda eram rentáveis. O custo de oportunidade dessa restrição é o que torna a conversa entre Data Science e a área de Política de Crédito objetiva, em vez de uma negociação por intuição sobre apetite de risco, é possível dizer exatamente quantos reais de retorno esperado custam, ou valem, cada ponto base de aperto ou alívio no teto, porque o modelo entrega esse número como subproduto direto da otimização — desde que a restrição esteja de fato pressionando a solução.

&ensp; E, na execução consolidada sobre a base completa, ela não estava. A PD média realizada da carteira foi de 1,52% (Tabela 1) contra um teto de 2%, uma folga de 0,48 ponto percentual. Isso significa que o controle de risco observado nos resultados não veio do teto de inadimplência financeira sendo acionado, veio da combinação entre o filtro econômico de entrada e a queda do multiplicador de alavancagem nas faixas de risco mais alto, que por si só já produziram uma carteira mais segura do que o teto exige. O preço-sombra dessa restrição, na solução encontrada, é efetivamente zero: relaxá-la ou apertá-la entre 1,52% e 2% não mudaria nem o limite de um único cliente. Ela só passaria a ser a restrição ativa, e a custar ou valer retorno de fato, em um cenário com uma base elegível mais arriscada do que a processada ou com um teto de capacidade individual mais permissivo do que o atual — o que é, em si, uma informação de negócio relevante, o banco sabe que tem folga de risco antes de precisar acionar essa política.

&ensp; O piso mínimo de concessão de R\$ 200 tem uma natureza econômica distinta das duas anteriores, porque não controla risco de crédito, controla viabilidade operacional do produto. Relaxar esse piso, permitindo ofertas menores, recupera pouquíssima receita adicional, os clientes que ficam abaixo do piso já chegam até ali com um limite ótimo pequeno justamente porque sua capacidade ajustada por risco é baixa, então o ganho de interchange é marginal, enquanto o custo de manter uma conta ativa, fatura, atendimento, monitoramento de risco, continua o mesmo independentemente do tamanho do limite. Apertar o piso, elevando o valor mínimo de concessão, tem o efeito inverso, corta proporcionalmente mais clientes de baixo valor, reduzindo o custo operacional agregado da carteira mas também abandonando uma fatia de receita de interchange que, embora pequena por cliente, não é zero. O custo de oportunidade aqui não vem do tableau do solver, vem da comparação direta entre o custo médio de manutenção de uma conta de cartão e a receita esperada dos clientes que ficam na fronteira do piso, uma conta que cabe inteiramente na área de eficiência operacional, não na de apetite de risco. Em termos de ordem de grandeza, a receita potencial de interchange de um cliente exatamente no piso de R\$ 200 varia entre praticamente zero, para um cliente próximo do ponto de corte de 19,69% de PD, e R\$ 31,50 ao ano (1,75% × 75% × 12 meses × R\$ 200), para um cliente de risco mínimo — um teto superior baixo o suficiente para que qualquer custo fixo de manutenção de conta (fatura, atendimento, monitoramento de risco) tipicamente o supere, o que justifica economicamente o piso independentemente do valor exato desse custo operacional.

&ensp; Por fim, o teto de inadimplência física, monitorado depois que o modelo já decidiu os limites, tem a sensibilidade mais delicada de todas porque não nasce dentro da otimização. Relaxar esse teto significa, na prática, que o corte de clientes feito a posteriori se torna menos necessário ou desaparece, preservando a solução matematicamente ótima que o modelo já havia encontrado. Apertar esse teto, ao contrário, obriga o banco a remover clientes da carteira já otimizada na ordem da inadimplência calibrada, do maior risco para o menor, até a média da carteira ofertada voltar a respeitar o limite, e essa remoção não enxerga a rentabilidade individual de cada cliente removido, apenas o seu risco isolado. É perfeitamente possível, e esperado em cenários de aperto mais severo, que esse corte remova um cliente que ainda era rentável para o banco, simplesmente porque ele tinha a inadimplência mais alta entre os remanescentes. O custo de oportunidade dessa restrição não é um preço sombra elegante lido direto do solver, é a diferença, medida depois do corte, entre o retorno esperado da carteira antes e depois da remoção bottom-up, uma perda de valor que o modelo não previu nem otimizou, apenas absorveu como ajuste final.

### 2.3 Trade-offs identificados

&ensp; As restrições descritas nas seções anteriores não atuam isoladamente, elas competem entre si pelo mesmo recurso, que é o limite de crédito a ser distribuído. Entender como o modelo resolve essas tensões, e não apenas que elas existem, é o que diferencia uma leitura técnica de uma leitura de negócio sobre o comportamento do modelo.

**Rentabilidade vs. Inadimplência**

&ensp; Essa é a tensão mais evidente do modelo, e também a mais bem resolvida. Em vez de tratar retorno e risco como dois objetivos concorrentes que precisam de pesos arbitrários para serem equilibrados, o modelo os funde em uma única grandeza, a margem esperada por real de limite, e maximiza essa grandeza sujeita a um teto de inadimplência financeira que funciona como uma rede de segurança, não como um critério de seleção. Isso significa que o modelo não minimiza inadimplência, ele a tolera até o ponto em que ainda é compensada pela receita de interchange, e a contém quando deixa de ser. O resultado observado na carteira real confirma essa prioridade, a otimização entregou uma PD média de 1,52% contra 4,51% de uma régua não otimizada, uma redução expressiva, mas não levou a PD a zero, porque isso exigiria recusar clientes cuja rentabilidade esperada ainda era positiva. O modelo prioriza rentabilidade dentro de um teto de risco, não risco mínimo a qualquer custo de rentabilidade.

**Conversão vs. Risco**

&ensp; Essa tensão existe de forma menos intuitiva do que a anterior. Seria razoável esperar que o modelo concedesse mais crédito a clientes com alta propensão a contratar o cartão, já que o retorno de cada cliente na função objetivo é ponderado pela chance de ele efetivamente aceitar a oferta. Na prática, porém, a propensão à contratação não compra tolerância a risco, ela apenas ajusta o peso do cliente dentro da soma que o modelo maximiza, sem alterar o teto de limite que a capacidade ajustada por risco já define para ele, nem flexibilizar o teto de inadimplência financeira da carteira. Um cliente muito propenso a contratar e um cliente pouco propenso, mas com o mesmo perfil de risco e capacidade de pagamento, recebem exatamente o mesmo limite. A propensão à contratação muda quanto vale, para o banco, errar a decisão de quem oferta, não muda a decisão de quanto ofertar. O modelo resolve essa tensão mantendo risco e conversão como dimensões independentes, a primeira define o tamanho da oferta, a segunda só pesa a prioridade entre ofertas igualmente atrativas do ponto de vista de risco e retorno.

**Escala vs. Precisão**

&ensp; A terceira tensão é entre processar a base inteira de forma rápida e barata, e captar a heterogeneidade real de cada cliente com a maior fidelidade possível. O modelo resolve essa tensão claramente a favor da escala. A probabilidade de inadimplência é mapeada por faixas discretas, não por uma curva contínua, o multiplicador de alavancagem por risco usa cinco níveis fixos, e parâmetros como a taxa de utilização do limite e a perda dada a inadimplência são tratados como números únicos para toda a carteira, em vez de estimados cliente a cliente. Essa simplificação é o que permite ao modelo decidir o limite de mais de um milhão e oitocentos mil clientes em poucos segundos, sem depender de variáveis binárias ou de um problema de otimização muito mais pesado computacionalmente. O custo dessa escolha é a perda de granularidade, dois clientes na mesma faixa de risco recebem o mesmo tratamento ainda que seus perfis individuais não sejam idênticos, e um cliente que usa o cartão de forma atípica, muito acima ou muito abaixo da média de 75% assumida, não tem esse comportamento refletido no limite que recebe. O modelo aceita essa perda de precisão em troca da capacidade de ser reotimizado com frequência, a cada safra, sem custo computacional relevante, o que na prática é mais valioso para o banco do que um modelo mais preciso, mas lento ou caro de recalibrar.

**Curto prazo vs. Relacionamento de longo prazo**

&ensp; Por fim, há uma tensão entre maximizar o resultado da safra atual e construir o valor de um cliente ao longo de toda a sua vida útil no banco. O modelo resolve essa tensão integralmente a favor do curto prazo, o horizonte de decisão é de doze meses, e cada safra de clientes é avaliada de forma independente, sem nenhuma memória do relacionamento anterior nem expectativa explícita sobre o comportamento futuro do cliente. Um cliente que geraria um retorno modesto no primeiro ano, mas alta fidelidade e expansão de uso nos anos seguintes, compete em condições idênticas a um cliente que entrega o mesmo retorno apenas no primeiro ano e depois cancela o produto. Essa não é uma falha de implementação, é uma escolha deliberada de manter o modelo simples e o problema linear, mas é uma tensão que a instituição financeira parceira precisa monitorar caso decida, no futuro, usar o modelo também como ferramenta de retenção e crescimento de carteira, e não apenas de concessão inicial.

---

## 3. Leitura Econômica das Decisões do Modelo

&ensp;Esta seção traduz os resultados numéricos do modelo em decisões econômicas. A análise parte da execução consolidada sobre 1.826.035 clientes documentada no artigo do projeto e das simulações de sensibilidade realizadas na modelagem matemática.

### 3.1 Perfil de cliente beneficiado pelo modelo

&ensp;A execução consolidada revela que o modelo concentra a oferta em um perfil muito específico. A Tabela 1 resume os indicadores agregados.

**Tabela 1: Indicadores agregados da execução consolidada**

| Métrica | Valor | Leitura econômica |
|---|---|---|
| Clientes processados | 1.826.035 | Base total elegível submetida ao pipeline |
| Clientes aprovados | 621.361 | Apenas 34,0% da base recebe limite |
| Clientes recusados | 1.204.674 | 66,0% são excluídos pelo filtro de risco/retorno |
| Taxa de aprovação | 34,0% | Seletividade elevada da política ótima |
| PD média da base total | 4,51% | Risco médio da população de entrada |
| PD média da carteira aprovada | 1,52% | Risco da carteira aprovada - redução de 66,3% |
| Limite médio aprovado | R$ 2.005,41 | Patamar típico de concessão |
| Limite mediano aprovado | R$ 1.350,00 | Concentração nos degraus iniciais |
| Soma dos limites aprovados | R$ 1.246.086.000,00 | Volume total ofertado |

&ensp;O perfil beneficiado é o de **baixo risco, alta capacidade de pagamento e alta propensão de contratação**. A Tabela 2 detalha como cada atributo se traduz em limite.

**Tabela 2: Determinantes do limite concedido**

| Atributo | Mecanismo no modelo | Consequência econômica |
|---|---|---|
| $PD_i$ calibrada | Define $\pi_i = T \cdot r \cdot u - PD_i \cdot LGD$ e o coeficiente $(PD_i - \overline{PD}^{\text{fin,ref}})$ na restrição R2 | Clientes com $PD_i < 2\%$ aumentam o orçamento de risco e são alocados primeiro |
| $p_i$ (propensão) | Pondera o retorno esperado na função objetivo: $c_i = p_i \cdot \pi_i$ | Clientes com maior probabilidade de converter recebem mais peso |
| $C_i$ (capacidade) | Limita $L_i \leq \alpha_{f(i)} \cdot C_i$ e, no pós-processamento, $L_i \leq C_i$ | Clientes com maior folga financeira podem receber limites maiores |
| $\alpha_{f(i)}$ | Multiplicador de risco: 1,5 para $PD \leq 2\%$, 0,3 para $PD > 20\%$ | Amplia o teto dos mais seguros e comprime o dos mais arriscados |

&ensp;Em termos de decisão, o modelo não distribui crédito de forma homogênea. Ele cria uma hierarquia: primeiro atende os clientes de risco muito baixo até seus tetos individuais; depois, se sobrar orçamento de risco, atende os clientes com a melhor relação retorno/risco ($c_i/(PD_i - \overline{PD}^{\text{fin,ref}})$). O restante é excluído.

#### Exclusão sistemática

&ensp;Clientes com $PD_i > \overline{PD}^{\text{fin,ref}}$ (2%) são sistematicamente sub-atendidos ou excluídos quando existem clientes de menor risco com capacidade suficiente para preencher a carteira. Simulações com perfis de risco moderado (PD entre 5% e 8%) mostram que esses clientes recebem limite zero enquanto os de PD abaixo de 2% recebem o teto de capacidade.

&ensp;Economicamente, isso significa que o modelo exclui perfis que seriam **rentáveis em termos unitários** ($\pi_i > 0$), só porque sua PD consome o *budget* de risco financeiro. A exclusão não se deve à falta de rentabilidade individual, mas à **política agregada de risco**.

### 3.2 Prioridade implícita do modelo

&ensp;A prioridade dominante é **segurança**, seguida por margem otimizada dentro do corset de risco. Volume é consequência residual. A Tabela 3 sistematiza o diagnóstico.

**Tabela 3: Diagnóstico da prioridade implícita por dimensão**

| Dimensão | O que o modelo faz | Evidência dos resultados | Interpretação econômica |
|---|---|---|---|
| **Volume** | Maximiza $\sum L_i$ apenas se isso aumentar o retorno esperado; não há meta mínima de produção | Taxa de aprovação de 34,0%; $V_{\min}$ removido na Sprint 1 | Volume não é objetivo; é resultado da escolha risco-retorno |
| **Margem** | Maximiza retorno esperado ponderado por $p_i$ | Função objetivo em $p_i \cdot \pi_i \cdot L_i$ | A margem é otimizada, mas somente entre os clientes que cabem no teto de 2% |
| **Segurança** | Impõe $\sum (PD_i - 2\%) \cdot L_i \leq 0$ e $\overline{PD}^{\text{ref}} = 8\%$ | PD média aprovada de 1,52%; PD física bem abaixo do teto | Segurança é o *binding constraint*; define o *frontier* da carteira |

&ensp;O teto financeiro de 2% é muito mais restritivo que o ponto de equilíbrio econômico. Com $T=12$, $r=1,75\%$, $u=75\%$ e $LGD=80\%$, o breakeven marginal é:

$$
PD^* = \frac{T \cdot r \cdot u}{LGD} = \frac{0,1575}{0,80} \approx 19,7\%
$$

&ensp;Clientes com PD de até ~19,7% ainda gerariam retorno esperado positivo. Mesmo assim, a restrição financeira os exclui quando há clientes abaixo de 2% competindo pelo mesmo orçamento de risco.

#### Trade-offs de decisão

| Decisão | Efeito no volume | Efeito no risco | Efeito na margem |
|---|---|---|---|
| Manter $\overline{PD}^{\text{fin,ref}} = 2\%$ | Baixo volume aprovado | Carteira muito segura | Margem maximizada dentro do universo restrito |
| Elevar $\overline{PD}^{\text{fin,ref}}$ para 4%–5% | Aprova mais clientes | Aumenta PD média e provisão | Ganho marginal de retorno, mas com mais perda esperada |

&ensp;O banco está usando o modelo para construir uma carteira de alta qualidade creditícia, mesmo que isso signifique deixar de conceder crédito a perfis moderadamente rentáveis. Se a estratégia do Pan for crescer a base de cartões, será necessário relaxar $\overline{PD}^{\text{fin,ref}}$, o que, pelos preços-sombra do LP, pode ser quantificado em reais de retorno perdido ou ganho por ponto-base de ajuste.

### 3.3 Evidências de seleção adversa ou exclusão de perfis

&ensp;Há evidência clara de exclusão sistemática. A seleção adversa clássica não é efeito direto, mas aparece como risco indireto da concentração. A Tabela 4 resume as evidências.

**Tabela 4: Evidências de exclusão e seleção adversa**

| Evidência | Descrição | Implicação econômica |
|---|---|---|
| Exclusão de perfis rentáveis | Clientes com $PD_i > 2\%$ e $\pi_i > 0$ são excluídos quando há clientes $PD_i < 2\%$ | Perda de *market share* em segmentos moderadamente rentáveis |
| Concentração de risco | 66,3% da PD média da base é cortada; a carteira fica concentrada em superprime | Vulnerável a erros de calibração de PD e a choques sistêmicos |
| Seleção adversa comercial | Bons clientes podem não converter por ofertas pouco diferenciadas; maus clientes buscam concorrentes | Carteira segura, mas com risco de atrair apenas clientes sem melhores alternativas |
| Limiar artificial | $\overline{PD}^{\text{fin,ref}} = 2\%$ é política, não limiar econômico (~19,7%) | Exclusão não reflete inviabilidade real; é escolha de apetite ao risco |

&ensp;O mecanismo central pode ser descrito textualmente: à medida que a PD calibrada aumenta, a taxa de aprovação cai de forma contínua até se anular nas faixas mais altas. Na execução consolidada, o modelo praticamente não concede limite acima de aproximadamente 5,6% de PD calibrada. Isso confirma que a decisão não é um corte rígido em um único ponto de score, mas uma fronteira econômica: o solver deixa de alocar limite quando o ganho esperado marginal não compensa a perda associada ao default sob os parâmetros vigentes.

#### Risco de concentração

&ensp;A carteira aprovada tende a se concentrar em um nicho de clientes de muito baixo risco com alta capacidade. Isso cria vulnerabilidades:

- **Erros de calibração de PD:** se as PDs dos clientes "seguros" forem subestimadas, uma pequena deterioração nesse grupo pode contaminar toda a carteira.
- **Choques sistêmicos:** uma recessão ou choque macro pode afetar simultaneamente os bons pagadores, reduzindo a diversificação implícita.
- **Sensibilidade a parâmetros:** clientes na margem entre 18% e 20% de PD são extremamente sensíveis a variações em $LGD$, $r$ e $u$.

#### Seleção adversa

&ensp;O modelo não atrai risco pior no sentido clássico, porque filtra clientes com retorno esperado negativo, impõe teto de risco financeiro e aplica multiplicadores de alavancagem menores para clientes de alto risco.

&ensp;No entanto, há um risco de seleção adversa comercial: clientes de baixo risco e alta capacidade podem receber ofertas pouco diferenciadas de seus bancos principais e não converter; enquanto clientes de alto risco, excluídos, podem buscar crédito em concorrentes menos conservadores. O banco fica com uma carteira teoricamente segura, mas pode perder *market share* nos segmentos mais rentáveis do ponto de vista de volume.

#### Limitação crítica

&ensp;A exclusão de perfis rentáveis é, em parte, artificial: ela decorre da escolha de $\overline{PD}^{\text{fin,ref}} = 2\%$, um parâmetro de política, e não do limiar econômico de rentabilidade (~19,7%). Se o objetivo do banco for crescer com segurança, a discussão não deveria ser apenas técnica, mas estratégica, considerando o nível de risco que o Pan está disposto a aceitar em troca de mais produção.

---

## 4. Implicações Estratégicas para o Banco Pan

### 4.1 Posicionamento do modelo: conservador, agressivo ou balanceado?

&ensp;O modelo é conservador, com viés explícito de segurança. Ele maximiza a margem esperada, mas dentro de um corset de risco muito apertado. A evidência principal é a distância entre os parâmetros de política e o resultado efetivo: o teto físico de inadimplência é 8%, mas a carteira aprovada opera com PD média de 1,52%; o teto financeiro é 2%, enquanto o breakeven econômico de rentabilidade unitária está em ~19,7%. Essa folga mostra que o modelo prioriza a preservação de capital e a conformidade regulatória em detrimento da maximização de volume.

**Tabela 5: Diagnóstico do posicionamento do modelo**

| Critério | Comportamento do modelo | Classificação |
|---|---|---|
| Taxa de aprovação | 34,0% da base | Conservador |
| PD média aprovada | 1,52% - 66,3% abaixo da base total | Conservador |
| Uso do teto de risco | PD física distante do limite de 8%; R2 é o *binding constraint* | Conservador |
| Meta de volume | $V_{\min}$ removido; não há pressão por produção | Conservador |
| Otimização de margem | Função objetivo maximiza retorno esperado | Eficiente dentro do universo restrito |
| Precificação do risco | Mesma taxa de interchange para todos; não precifica risco individual via juros | Limitado em capturar toda a curva de risco |

&ensp;Em comparação com o mercado de crédito ao consumidor brasileiro, onde carteiras de cartão de crédito rotativo convivem com taxas de inadimplência significativamente superiores a 2% em momentos de stress, o posicionamento do modelo é claramente defensivo. Ele se assemelha mais a uma política de superprime / prime baixo do que a uma estratégia de massificação do crédito. Por isso, não é correto chamá-lo de "balanceado" no sentido clássico risco-retorno: ele está deliberadamente desbalanceado em favor da segurança.

### 4.2 Contexto de uso recomendado

&ensp;O modelo é adequado quando o objetivo estratégico é proteger a qualidade da carteira, reduzir a volatilidade de perdas e aumentar a auditabilidade das decisões. Ele é menos adequado quando o banco precisa crescer rapidamente a base de cartões ou atingir metas agressivas de produção.

**Tabela 6: Contextos de uso do modelo**

| Contexto | Adequação | Justificativa econômica |
|---|---|---|
| **Incerteza econômica / recessão** | Altamente adequado | Aversão ao risco justifica seleção restritiva; reduz provisões e perdas esperadas |
| **Ciclo de alta de inadimplência** | Altamente adequado | Corta exposição nos segmentos mais vulneráveis antes da deterioração |
| **Pressão regulatória / auditoria** | Altamente adequado | Decisões rastreáveis e explicáveis por coeficientes individuais |
| **Crescimento agressivo de base** | Inadequado | Aprova apenas 34% da base; deixa de fora segmentos rentáveis em volume |
| **Estratégia de inclusão financeira** | Inadequado em sua forma atual | Exclui perfis de maior risco, que frequentemente são justamente os públicos de menor renda |
| **Ambiente de margem comprimida** | Ceticismo recomendado | Sem precificação diferenciada, o modelo pode sacrificar volume sem compensar na margem |

&ensp;O Pan, como banco com forte atuação em varejo e públicos de renda intermediária a baixa, precisa ter clareza sobre qual estratégia está perseguindo. Se o objetivo for consolidar uma carteira saudável e auditável, o modelo é um instrumento adequado. Se o objetivo for expandir a base e democratizar o acesso ao crédito, a política atual é muito restritiva e deve ser revista.

### 4.3 Riscos estratégicos da adoção

&ensp;Apesar dos benefícios, a adoção do modelo sem governança adequada expõe o banco a riscos materiais. A Tabela 7 sistematiza os principais.

**Tabela 7: Riscos estratégicos da adoção**

| Risco | Descrição | Consequência econômica | Mitigação indicada |
|---|---|---|---|
| **Concentração de portfólio** | Carteira concentrada em perfis de baixo risco e alta capacidade | Perda de diversificação; vulnerabilidade a choques sistêmicos e erros de calibração | Estabelecer limites de concentração por segmento e cenários de stress |
| **Risco de modelo (*model risk*)** | PDs, $u$ e $LGD$ podem perder aderência em novos ciclos econômicos | Decisões baseadas em parâmetros defasados geram perdas inesperadas | Recalibração periódica, backtesting e data de obsolescência definida |
| **Risco de calibração de PD** | Subestimação do risco nos perfis "seguros" contaminaria a carteira toda | Aumento de inadimplência sem buffer de risco correspondente | Validar recalibração com safras out-of-time e auditoria independente |
| **Seleção adversa comercial** | Bons clientes não convertem; clientes excluídos migram para concorrentes | Custo de aquisição elevado e perda de *market share* | Combinar limites com precificação e campanhas diferenciadas |
| **Dependência de dados** | Falhas na base de entrada (scores, capacidade) propagam erros em escala | Aprovações indevidas ou exclusões injustas em milhões de clientes | Linhagem de dados, qualidade de entrada e fallback manual |
| **Risco reputacional / regulatório** | Exclusão massiva de públicos vulneráveis pode ser interpretada como discriminação | Sanções regulatórias e dano de imagem, principalmente para um banco com vocação de inclusão | Monitorar distribuição sociodemográfica das aprovações e criar política de overrides |
| **Falta de precificação do risco** | Todos pagam o mesmo spread de interchange; risco não é precificado via juros | O modelo não consegue atender segmentos de risco médio de forma rentável | Avaliar integração futura de taxa de juros como segunda alavanca de decisão |

&ensp;O risco mais crítico é a combinação entre concentração e falta de precificação. Como o modelo não ajusta o preço do crédito, a única forma de controlar o risco é restringir a quantidade. Isso o torna eficiente para segmentos seguros, mas incapaz de extrair valor de perfis de risco intermediário que poderiam ser rentáveis com taxas maiores.

### 4.4 Recomendação de implementação

&ensp;O modelo deve ser implementado porque substitui um processo heurístico opaco por uma metodologia quantitativa, auditável e escalável. Ele maximiza o retorno esperado dentro de uma política de risco explicitada e produz uma carteira com PD média de 1,52%, muito abaixo do teto regulatório de 8%. Isso reduz a necessidade de provisões, melhora a qualidade do ativo e fortalece a governança perante reguladores.

&ensp;Além disso, a rastreabilidade individual de cada decisão, com atributos como `pd_recalibrada`, `alpha`, `pi_unit`, `p` e `motivo_rejeicao`, atende às exigências de explicabilidade do Banco Central e reduz o risco de contestação judicial ou regulatória. Em um ambiente de crescente escrutínio sobre modelos automatizados de crédito, essa transparência tem valor econômico próprio.

&ensp;Por outro lado, não se recomenda a adoção pura e simples como única ferramenta de decisão. O modelo é conservador demais para sustentar uma estratégia de crescimento de base ou de inclusão financeira. Sua implementação deve ser acompanhada de ajustes de política e governança.

**Condições e ressalvas para adoção:**

1. **Definir explicitamente o apetite ao risco.** A escolha de $\overline{PD}^{\text{fin,ref}} = 2\%$ é política, não técnica. O Conselho ou Comitê de Risco deve decidir se esse é o nível desejado, considerando trade-off entre volume e segurança.

2. **Implementar em piloto antes da escala total.** Iniciar com uma safra ou segmento específico, comparando resultados econômicos reais (receita de interchange, inadimplência observada) contra a política vigente.

3. **Estabelecer overrides humanos.** Perfis próximos à fronteira de decisão, clientes estratégicos ou situações atípicas devem poder ser revisados manualmente, com registro do motivo.

4. **Monitorar concentração e cenários de stress.** Definir limites de exposição por faixa de renda, região ou segmento e rodar simulações periódicas com aumento de $LGD$ e $PD$.

5. **Recalibrar parâmetros periodicamente.** Revisar $u$, $LGD$ e a tabela de recalibração de PD pelo menos trimestralmente, ou sempre que houver mudança no ciclo econômico.

6. **Avaliar integração com precificação.** No médio prazo, estudar a inclusão de taxa de juros como segunda variável de decisão, permitindo atender segmentos de risco médio de forma economicamente viável.

&ensp;Em resumo: o modelo é recomendado como **motor de decisão principal para a carteira de baixo risco do Pan**, mas deve operar dentro de uma arquitetura de governança que inclua ajustes estratégicos de apetite ao risco, overrides, stress testing e evolução contínua. Sem isso, o banco corre o risco de ter uma carteira segura, porém estagnada e vulnerável à perda de *market share*.

---

## Conclusão

&ensp;A principal descoberta econômica deste trabalho é que o modelo não é uma ferramenta neutra de cálculo de limite: ele opera como uma política de alocação de risco que escolhe segurança antes de volume e antes de margem. A evidência numérica sustenta essa leitura — apenas 34,0% da base é aprovada, a carteira resultante opera com PD média de 1,52%, muito abaixo do teto físico de 8%, e a restrição financeira ($\overline{PD}^{\text{fin,ref}} = 2\%$) é o fator que efetivamente decide quem recebe crédito, não o ponto de equilíbrio econômico de rentabilidade unitária (~19,7%). Em outras palavras, o modelo concede limite ao cliente de menor risco e maior capacidade não porque seja o único rentável, mas porque a política de risco agregada esgota o orçamento antes de alcançar clientes de risco moderado que também gerariam retorno positivo.

&ensp;O principal insight estratégico do grupo é que essa distância entre o limiar de política (2%) e o limiar econômico (~19,7%) não é uma limitação técnica do modelo, mas uma escolha de apetite ao risco feita implicitamente por quem definiu os parâmetros. Isso desloca a decisão sobre crescer ou não a base de cartões para fora do escopo de calibração matemática e para dentro do escopo de decisão estratégica do Conselho ou Comitê de Risco do Pan. O modelo entrega uma carteira segura e auditável, mas, sem ajuste deliberado desse parâmetro, tende a estagnar a produção e a concentrar a exposição em um nicho de clientes superprime — o que cria vulnerabilidade a erros de calibração e a choques sistêmicos que afetam justamente o segmento em que a carteira está concentrada.

&ensp;Por isso, a recomendação que emerge da análise não é simplesmente "adotar" ou "rejeitar" o modelo, mas adotá-lo como motor de decisão para a carteira de baixo risco, condicionado a uma arquitetura de governança que trate o teto de risco financeiro como parâmetro estratégico revisável, e não como constante técnica. Sem essa governança, o Pan obtém uma carteira de alta qualidade, porém corre o risco de perder participação de mercado em segmentos moderadamente rentáveis e de não capturar a parcela de risco-retorno que a falta de precificação diferenciada deixa sobre a mesa.

