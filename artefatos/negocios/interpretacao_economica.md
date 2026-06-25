# Interpretação Econômica do Modelo de Otimização de Limite de Crédito
---

## Introdução

<!-- 
Contextualizar brevemente o modelo desenvolvido (sem descrevê-lo tecnicamente).
Deixar claro que este documento não explica o modelo matemático, mas traduz
o que ele faz economicamente e quais decisões ele efetivamente toma.
~2–3 parágrafos.
-->

---

## 1. Interpretação Econômica da Função Objetivo

> *Peso: 25% da avaliação*

### 1.1 O que a função objetivo representa economicamente?

<!--
Responder: o modelo está maximizando receita? Minimizando perda esperada?
Qual é a grandeza econômica central que ele otimiza?
Traduzir em linguagem de negócio, não matemática.
-->

### 1.2 Lógica de geração de valor

<!--
Explicar o mecanismo pelo qual o modelo cria valor para o banco:
- Qual a proxy de rentabilidade utilizada (margem, EAD, PD, LGD...)?
- Como o modelo diferencia clientes "bons" de clientes "ruins" economicamente?
- Qual é o horizonte temporal implícito da função objetivo?
-->

### 1.3 Distorções econômicas potenciais

<!--
Identificar incentivos perversos ou limitações estruturais da função objetivo:
- O modelo incentiva risco excessivo em algum segmento?
- Há miopia de curto prazo (ignora impactos de longo prazo)?
- Existem externalidades não capturadas (ex.: impacto de inadimplência na liquidez)?
- O que a função objetivo deixa de medir que seria relevante para o banco?
-->

---

## 2. Interpretação das Restrições como Políticas de Negócio

> *Peso: 25% da avaliação*

### 2.1 Mapeamento restrição → política bancária

<!--
Para cada grupo de restrições do modelo, preencher a tabela abaixo:

| Grupo de Restrições | Política do Banco Representada | Risco Controlado |
|---------------------|-------------------------------|-----------------|
| [Restrição 1]       | [Ex.: teto de inadimplência]  | [Ex.: risco de crédito] |
| [Restrição 2]       | [...]                         | [...] |
| [Restrição 3]       | [...]                         | [...] |

Adicionar linhas conforme necessário.
-->

### 2.2 Análise de sensibilidade econômica das restrições

<!--
Para cada restrição relevante, responder:
- O que acontece economicamente se essa restrição for RELAXADA?
- O que acontece economicamente se ela for APERTADA?
- Há um custo de oportunidade mensurável associado a cada restrição?
-->

### 2.3 Trade-offs identificados

<!--
Demonstrar compreensão dos principais trade-offs do modelo.
Sugestão de estrutura:

**Rentabilidade vs. Inadimplência**
[Descrever a tensão e como o modelo a resolve/prioriza]

**Conversão vs. Risco**
[Descrever a tensão e como o modelo a resolve/prioriza]

**Escala vs. Precisão**
[Descrever a tensão e como o modelo a resolve/prioriza]

Acrescentar outros trade-offs identificados pelo grupo.
-->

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

---

## Referências

<!--
Listar referências utilizadas para embasar as interpretações econômicas
(literatura de crédito, risco, regulação bancária etc).
-->