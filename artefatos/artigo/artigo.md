# Otimização Linear para Definição de Limites Pré-Aprovados de Cartão de Crédito

**Autores:** Breno Silva, Lorenzo Ferrari Aggio, Pedro Jorge Alves Soares, Pedro Siqueira de Souza, Rafael Josué, Raiane Araujo Brandão, Rayssa Guedes França e Yuri Lessa Boczar

---

## Resumo

&ensp;A definição do limite de cartão de crédito pré-aprovado exige que instituições financeiras equilibrem rentabilidade e controle de inadimplência para milhões de clientes simultaneamente. Este trabalho propõe e implementa um modelo de Programação Linear (PL) para apoiar essa decisão de forma individualizada e auditável, maximizando o retorno esperado da carteira ponderado pela propensão à contratação de cada cliente, sujeito a restrições de risco e capacidade de pagamento. O pipeline foi desenvolvido em Python com NumPy, incluindo o algoritmo Simplex implementado do zero com suporte a variáveis limitadas e regra de Bland para garantia de terminação. Os dados consistem em três safras mensais de clientes de uma instituição financeira parceira, com scores de inadimplência, propensão à contratação e capacidade de pagamento. Na execução consolidada sobre 1.826.035 clientes, o modelo aprovou 621.361 (34,0%), com PD média aprovada de 1,52%, redução de 66,3% em relação à PD total de 4,51%, e R$ 1,246 bilhão em limites aprovados. Os resultados demonstram que a abordagem de PL determinístico produz decisões consistentes com as políticas de risco da instituição, com rastreabilidade individual de cada aprovação e rejeição, viabilizando auditoria regulatória e substituindo o processo heurístico anterior por metodologia quantitativa e escalável.

---

## 1. Introdução

&ensp;A concessão de crédito representa uma das atividades centrais das instituições financeiras, e a definição do limite pré-aprovado de cartão de crédito é uma decisão de elevada complexidade técnica e impacto estratégico. Trata-se de um problema em que a instituição deve, para cada cliente, determinar um valor de crédito que equilibre simultaneamente dois objetivos conflitantes: maximizar o retorno financeiro esperado e controlar o risco de inadimplência. Um limite excessivamente baixo reduz a atratividade do produto e a rentabilidade potencial; um limite excessivamente alto expõe a carteira a perdas por inadimplência, comprometendo a saúde financeira da organização.

&ensp;A relevância desse problema se intensifica no contexto do crédito massificado para pessoas físicas, segmento em que a heterogeneidade do perfil dos clientes, em termos de renda, histórico de crédito e capacidade de pagamento, exige soluções individualizadas e escaláveis. O volume de decisões simultâneas nesse segmento inviabiliza a análise caso a caso, tornando as regras heurísticas tradicionais insuficientes tanto em consistência quanto em rastreabilidade. A adoção de técnicas de pesquisa operacional e otimização matemática surge, portanto, como caminho natural para transformar esse processo em uma decisão sistemática, replicável e auditável, alinhada a metas quantitativas de negócio.

&ensp; Do ponto de vista técnico, o problema se enquadra na área de programação linear. A definição do limite de crédito para cada cliente pode ser modelada como um problema de otimização linear com função objetivo de maximização do retorno esperado ajustado ao risco, sujeito a um conjunto de restrições que refletem políticas internas de crédito, limitações regulatórias de capacidade de pagamento, e demais restrições operacionais. Entre as restrições relevantes estão o controle da inadimplência física e financeira da carteira, a alavancagem máxima permitida em relação à capacidade de pagamento dos clientes, objetivos de volume de concessões (metas de produção) e a discretização dos limites ofertados em valores padronizados pela instituição.

&ensp;O objetivo deste trabalho é desenvolver e implementar um modelo de otimização linear capaz de apoiar a definição individualizada de limites pré-aprovados de cartão de crédito, maximizando o retorno esperado da carteira enquanto respeita restrições de risco, políticas internas de crédito e limitações regulatórias. A justificativa para tal abordagem reside na estrutura de dados disponível: a instituição financeira em questão dispõe de scores de crédito e variáveis de perfil de cliente previamente modelados, o que viabiliza a construção direta da função objetivo e das restrições sem necessidade de desenvolvimento ou ajuste de modelos preditivos adicionais. Adicionalmente, a solução deve ser compatível com integração aos motores internos de decisão de crédito, demandando implementação em linguagem amplamente adotada no ambiente de ciência de dados.

&ensp;A contribuição esperada é dupla: sob a perspectiva acadêmica, o trabalho ilustra a aplicação concreta de programação linear em um problema real de finanças, explorando a formulação matemática de restrições econômicas complexas; sob a perspectiva prática, a solução visa a formalizar e sistematizar o processo de concessão de limites pré-aprovados através de um modelo científico e auditável, com potencial de ampliar o acesso responsável ao crédito e reduzir o risco de superendividamento dos clientes atendidos.

---

## 2. Trabalhos Relacionados

&ensp; A definição otimizada de limites de crédito por meio de programação matemática é um problema com tradição na literatura internacional e nacional, embora a aplicação específica a cartões pré-aprovados de varejo bancário no Brasil ainda apresente espaços relevantes para contribuição. 

&ensp; Esta seção apresenta o resultado da revisão sistemática conduzida para identificar trabalhos correlatos, descrever suas abordagens e posicionar o presente trabalho em relação ao estado da arte.

### 2.1. Metodologia da Revisão
&ensp; A revisão foi conduzida seguindo o protocolo PRISMA (PAGE et al., 2021), com pergunta de pesquisa estruturada no formato PICO adaptado: o problema investigado é a otimização de limites de crédito em carteiras de varejo bancário; a intervenção considerada é a programação linear ou outras técnicas de otimização prescritiva; e o contexto compreende instituições financeiras, gestão de risco de crédito e concessão de cartão.

#### 2.1.1. Bases Bibliográficas Consultadas

&ensp; A busca foi realizada nas seguintes bases, selecionadas por sua cobertura complementar entre trabalhos internacionais e produção científica nacional em pesquisa operacional aplicada às finanças:

- Google Scholar: agregador genérico, utilizado para identificar literatura cinzenta relevante e citações cruzadas;
- ScienceDirect: bases indexadas com cobertura ampla em pesquisa operacional aplicada a finanças;
- SciELO Brasil: base nacional de periódicos científicos brasileiros, consultada para identificar a produção em pesquisa operacional aplicada ao crédito no contexto nacional;
- arXiv: repositório de preprints, consultado para identificar produção recente ainda não publicada em revistas;

#### 2.1.2. Queries Realizadas
&ensp; Foram executadas oito queries de busca, sendo cinco em inglês e três em português, de modo a equilibrar a cobertura entre a literatura internacional consolidada e a produção brasileira. As palavras-chave foram derivadas dos eixos do PICO e refinadas iterativamente até estabilizar o conjunto de termos que retornava resultados aderentes ao escopo:
| # | Query | 
|-------|--------|
|1 | linear programming credit limit optimization bank | 
|2 | prescriptive analytics credit card limit assignment | 
|3 | portfolio optimization credit risk default probability | 
|4 | operations research credit scoring limit allocation | 
|5 | expected loss optimization retail credit portfolio | 
|6 | otimização limite de crédito programação linear | 
|7 | pesquisa operacional concessão crédito cartão | 
|8 | modelo otimização risco de crédito carteira | 

#### 2.1.3. Critérios de Inclusão e Exclusão

&ensp; Após a triagem inicial por título e resumo, dez trabalhos foram considerados elegíveis para avaliação detalhada. Desses, cinco foram selecionados para inclusão na revisão final, com base em três critérios cumulativos aplicados a cada candidato:

- **Critério 1:** Foram priorizados trabalhos que tratam de otimização prescritiva aplicada a decisões de crédito de varejo, com decisão modelada no nível do cliente ou de segmento próximo. Foram descartados trabalhos focados em logística bancária, mercado de capitais (debêntures, bonds, derivativos de crédito), risco sistêmico de carteiras institucionais e modelos puramente preditivos sem componente prescritivo.
- **Critério 2:** Foram descartados trabalhos cujas hipóteses centrais se mostraram incompatíveis com a realidade do problema do parceiro, em especial modelos restritos a clientes transactor puro e trabalhos baseados em simulação agregada sem decisão individual
- **Critério 3:** Buscou-se compor um conjunto final que cobrisse diferentes tradições metodológicas (programação linear inteira, otimização não convexa, aprendizado por reforço) e que contemplasse tanto a literatura internacional contemporânea quanto a produção nacional brasileira em pesquisa operacional aplicada ao crédito.

**Recorte Temporal**
&ensp; Priorizaram-se trabalhos publicados entre 2019 e 2025, recorte temporal comum em revisões sistemáticas da área. Foram admitidas exceções para trabalhos anteriores quando estes constituíam referências metodológicas fundamentais e não foram identificados estudos mais recentes de qualidade equivalente capazes de substituí-los. Esse critério foi aplicado a quatro dos cinco trabalhos selecionados: Dey (2010), Chun e Lejeune (2020), Scarpel e Milioni (2002) e Brito, Assaf Neto e Corrar (2009).

#### 2.1.4. Fluxo PRISMA
&ensp; O fluxo de seleção resultante, estruturado conforme o protocolo PRISMA, é apresentado a seguir:
<div align="center">
    <img src="../../assets/prisma-flow.png" alt="Fluxo PRISMA da revisão sistemática" width="600">
</div>
<div align="center">
    <br>
    <sub>Figura 1: Fluxo PRISMA da revisão sistemática. Fonte: Autoria própria (2026).</sub>
</div>
<br>

### 2.2. Trabalhos Selecionados

&ensp; A seguir, cada trabalho selecionado é descrito quanto ao seu objetivo, metodologia, principais resultados e limitações frente ao escopo deste projeto.

#### 2.2.1. Ajuste de Limites por Aprendizado por Reforço
&ensp; Alfonso-Sánchez et al. (2024) tratam o ajuste de limites de cartão de crédito como um problema de otimização com dois objetivos, que são maximizar a receita e reduzir a perda esperada por inadimplência. Os autores aplicam Aprendizado por Reforço treinado sobre dados de um grande aplicativo financeiro da América Latina, em que o modelo escolhe entre manter ou aumentar o limite de cada cliente. Um diferencial relevante do trabalho é que o modelo incorpora o comportamento de crédito rotativo do cliente, fator frequentemente ausente em estudos anteriores. Os resultados indicam que a política aprendida supera estratégias estáticas tradicionais em termos de lucro esperado simulado.

- **Pontos positivos:** O trabalho captura a resposta do cliente ao longo do tempo, incorpora o uso do crédito rotativo e foi publicado em um periódico de alto impacto na área de pesquisa operacional, conferindo solidez metodológica à abordagem.
- **Pontos negativos:** O modelo tem baixa explicabilidade, o que dificulta a auditoria dos critérios de decisão, requisito fundamental em ambientes bancários regulados. As ações são binárias (manter ou aumentar), sem definição de um valor contínuo de limite. O desempenho também depende fortemente da qualidade do simulador utilizado no treinamento.

#### 2.2.2. Efeito Combinado de Limite e Taxa de Juros na Rentabilidade
&ensp; Dey (2010) desenvolve um modelo para analisar o impacto simultâneo de duas variáveis de decisão, o limite do cartão e a taxa de juros, sobre a rentabilidade da operação. Para isso, discute a relação entre políticas de limite, precificação e comportamento esperado do cliente, incorporando elementos como uso do crédito rotativo e retorno financeiro da carteira. O resultado central do trabalho é demonstrar que tratar essas decisões de forma integrada gera mais retorno do que otimizá-las separadamente, como é feito nas abordagens tradicionais baseadas apenas em score de crédito.

- **Pontos positivos:** O artigo estabelece o conceito de receita líquida de perda esperada como função do limite atribuído, base conceitual adotada pela maioria dos estudos seguintes e pelo presente trabalho. O estudo também evidencia que a decisão sobre o limite não pode ser dissociada da política de precificação.
- **Pontos negativos:** A calibração conjunta de limite e preço exige um volume elevado de dados históricos, tornando o modelo custoso de manter atualizado. Além disso, a formulação não incorpora restrições operacionais rígidas, como limites mínimos e máximos por segmento, nem propensão do cliente a aceitar a oferta inicial. Por ser um trabalho mais antigo, sua inclusão foi uma exceção justificada por sua importância para a metodologia adotada.

#### 2.2.3. Precificação de Empréstimos Baseada em Risco de Carteira
&ensp; Chun e Lejeune (2020) propõem um modelo de otimização para a precificação de empréstimos pessoais que considera, simultaneamente, a probabilidade de aceitação da oferta pelo cliente, a probabilidade de inadimplência, a perda dado o calote e o impacto marginal de cada novo contrato sobre o risco total da carteira. A formulação resultante é não convexa, mas os autores apresentam aproximações que viabilizam sua resolução computacional. A conclusão central é que ignorar o efeito de um novo contrato sobre o restante da carteira, prática comum em modelos mais simples, compromete o equilíbrio entre risco e retorno da operação.

- **Pontos positivos:** O trabalho introduz a probabilidade de aceitação do cliente como variável do modelo de otimização, conceito análogo ao de propensão à contratação utilizado no presente projeto. A incorporação do risco marginal de carteira representa um avanço em relação a modelos que tratam cada cliente de forma independente.
- **Pontos negativos:** O modelo é voltado a empréstimos pessoais, cuja receita principal provém dos juros, enquanto o presente trabalho trata de cartões de crédito, em que a receita central é a taxa de intercâmbio. Essa diferença estrutural impede a aplicação direta do modelo. A complexidade computacional da formulação não convexa também limita a escalabilidade para carteiras de grande volume.

#### 2.2.4. Combinação de Modelo Preditivo e Prescritivo no Contexto Brasileiro
&ensp; Publicado na Revista Pesquisa Operacional, Scarpel e Milioni (2002) propõem uma arquitetura que integra um modelo de regressão logística (Logit), para estimar a probabilidade de insolvência de empresas, com um modelo de programação linear inteira, para definir a política ótima de concessão de crédito. O objetivo é minimizar os custos de dois tipos de erro: negar crédito a um bom pagador e conceder crédito a um mau pagador. O estudo demonstra que a combinação dos dois modelos supera o desempenho de cada um aplicado isoladamente.

- **Pontos positivos:** O trabalho é referência pioneira no Brasil para a arquitetura de modelo preditivo associado a modelo prescritivo, que é a mesma base metodológica adotada no presente projeto. Sua publicação em periódico nacional indexado valida a viabilidade dessa abordagem no contexto acadêmico e de negócios brasileiro.
- **Pontos negativos:** O estudo trata de uma decisão binária de aprovação ou reprovação de crédito para pessoas jurídicas, não da definição de um valor contínuo de limite para pessoas físicas. A formulação também não incorpora propensão à contratação, receita de intercâmbio nem a distinção entre inadimplência física e financeira, que são elementos centrais do problema deste trabalho. Por ser um trabalho anterior ao recorte temporal definido, sua inclusão foi uma exceção justificada.

#### 2.2.5. Risco de Crédito e Decisão de Concessão sob Informação Assimétrica
&ensp; Brito, Assaf Neto e Corrar (2009), também publicado na Revista Pesquisa Operacional, desenvolvem um modelo de risco de crédito para empresas brasileiras estruturado em duas etapas. Na primeira, análise discriminante e regressão logística são utilizadas para demonstrar que variáveis de estrutura de capital da empresa têm poder preditivo sobre o risco de inadimplência. Na segunda, um modelo de programação linear inteira define a política ótima de concessão, equilibrando custos de oportunidade e de inadimplência sob uma política de juros determinada.

- **Pontos positivos:** O trabalho avança em relação a Scarpel e Milioni (2002) ao incorporar explicitamente o problema de informação assimétrica entre credor e tomador, cenário realista em qualquer operação de crédito. Ao validar a arquitetura preditivo-prescritiva com dados do mercado brasileiro, o estudo reforça a aplicabilidade dessa abordagem ao contexto nacional.
- **Pontos negativos:** Assim como o trabalho anterior, o modelo trata de uma decisão binária de concessão para pessoas jurídicas, não da definição de um valor contínuo de limite para pessoas físicas. A formulação não contempla propensão à contratação, receita de intercâmbio nem a restrição dual de inadimplência física e financeira, que são elementos essenciais do presente projeto. Sua inclusão foi uma exceção justificada por seu papel como base metodológica para a pesquisa nacional na área.


### 2.3. Tabela Comparativa de Benchmark

&ensp; A tabela a seguir consolida a comparação entre os cinco trabalhos selecionados e o projeto, evidenciando as dimensões em que cada abordagem se diferencia e onde se posiciona a contribuição deste trabalho.

| Referência | Problema Abordado | Método / Algoritmo | Restrições Modeladas | Resultado Principal | Limitação Frente ao projeto |
|---|---|---|---|---|---|
| Alfonso-Sánchez et al. (2024) | Ajuste (manter / aumentar) de limite de cartão de crédito | Aprendizado por reforço *offline* sobre simulador de negócio | Restrição implícita via função de recompensa adversarial (receita versus provisão) | Política aprendida supera estratégias estáticas *baseline* em lucro esperado simulado | Baixa explicabilidade; ações binárias (sem valor contínuo); auditabilidade limitada |
| Dey (2010) | Limite e taxa em cartão de crédito | Modelo analítico de rentabilidade | Uso do limite, preço e retorno esperado | Abordagem integrada (limite e preço) supera *scoring* isolado em rentabilidade | Sem *bounds* operacionais; sem restrições duais de inadimplência; sem propensão à oferta inicial |
| Chun e Lejeune (2020) | Precificação de empréstimos pessoais baseada em risco | Otimização não convexa com contribuições marginais a VaR / CVaR | Aceitação do cliente, PD, LGD, risco marginal de carteira | *Pricing* integrado melhora fronteira risco-retorno em relação ao *pricing* tradicional | Foco em empréstimo (juros), não em cartão com *interchange*; não convexidade |
| Scarpel e Milioni (2002) | Concessão de crédito a empresas | Logit somado a programação linear inteira | Política de juros; equilíbrio entre custos de oportunidade e de inadimplência | Combinação Logit + PLI elimina limitações dos modelos isolados | Decisão binária para pessoa jurídica; sem valor contínuo de limite; sem propensão |
| Brito, Assaf Neto e Corrar (2009) | Decisão de crédito a empresas em ambiente de informação assimétrica | Análise discriminante + Logit + PLI | Política de juros; custos de oportunidade versus inadimplência | Estrutura de capital sinaliza risco; PLI fornece corte ótimo | Decisão binária PJ; sem limite contínuo; sem propensão; sem dupla restrição de inadimplência |
| **Presente trabalho (2026)** | **Definição de limites pré-aprovados de cartão de crédito em carteira de varejo (PF)** | **Programação Linear (LP puro, variáveis contínuas); maximização do retorno esperado (interchange líquido de perda esperada) ponderado por propensão** | **Inadimplência física; inadimplência financeira ponderada; elegibilidade dura; *bounds* operacionais; acoplamento oferta-limite** | **A apurar após execução do modelo sobre as bases do parceiro** | ***u* e *LGD* fixos; ausência de heterogeneidade comportamental; horizonte estático** |


### 2.4. Posicionamento do Presente Trabalho
&ensp; A revisão sistemática evidencia que, embora o problema de otimização de limites de crédito conte com tradição metodológica consolidada, nenhum dos cinco trabalhos selecionados combina simultaneamente as quatro características que estruturam o presente projeto: maximização de receita de interchange líquida de perda esperada como função objetivo; ponderação por propensão à contratação dos clientes elegíveis; restrição dual de inadimplência (física e financeira) sobre a carteira ofertada; e acoplamento binário-contínuo entre a decisão de ofertar e a decisão do valor do limite.

&ensp; Os trabalhos brasileiros de Scarpel e Milioni (2002) e Brito, Assaf Neto e Corrar (2009) consolidam a arquitetura "modelo preditivo somado a modelo prescritivo" no contexto nacional, mas restringem-se a decisões binárias para pessoa jurídica. Dey (2010) introduz a estrutura conceitual de receita associada ao limite e à precificação do cartão, mas não modela restrições lineares explícitas de política de risco. Chun e Lejeune (2020) integram aceitação do cliente e risco marginal de carteira, mas tratam de empréstimos com receita de juros, não de cartões com receita de interchange. Alfonso-Sánchez et al. (2024) representam a fronteira metodológica atual, mas o uso de aprendizado por reforço sacrifica a explicabilidade exigida em ambientes bancários regulados, justamente o atributo que motiva a escolha por programação linear determinística no presente trabalho.

&ensp; A contribuição deste projeto, portanto, consiste em uma combinação não identificada nos trabalhos revisados, com potencial de aplicação à realidade brasileira de carteiras de cartão de crédito de varejo em parceria com instituição financeira.

---

## 3. Materiais e Métodos

### 3.1. Materiais

Esta seção descreve os dados utilizados, as ferramentas e bibliotecas que compõem o pipeline, o ambiente de desenvolvimento e a arquitetura do sistema adotados no projeto.

#### 3.1.1. Base de Dados

Os dados foram fornecidos diretamente pela instituição financeira parceira e contêm registros de clientes correntistas pré-selecionados como elegíveis ao cartão de crédito, organizados em três safras mensais de referência: M1, M2 e M3. Cada safra é disponibilizada em um arquivo no formato Apache Parquet, formato colunar binário eficiente para grandes volumes de dados tabulares, e não é versionada no repositório por conter informações confidenciais de clientes anonimizados.

Cada linha da base representa um cliente potencial e carrega o conjunto de atributos necessários para a tomada de decisão de concessão. As colunas de maior relevância para o modelo são descritas a seguir.

**`pd_produto`** é a probabilidade de inadimplência bruta do cliente no produto cartão de crédito, derivada de um modelo de score de crédito interno do banco (escala 0 a 1000, transformada em probabilidade). É o principal parâmetro de risco individual e, conforme discutido na Seção 3.2, não é utilizada diretamente no modelo, passando por um processo de recalibração antes de entrar no solver.

**`score_propensao_contrato`** é um score de propensão à contratação do produto no nível banco, que ordena clientes pela probabilidade de aceitarem a oferta dado que a recebem. Esse campo é normalizado para o intervalo $[0, 1]$ e utilizado como fator de ponderação $p_i$ na função objetivo do modelo: ele calibra o retorno esperado de cada cliente pelo risco de a oferta não ser convertida em contrato.

**`delta_capacidade_pagamento`** representa a capacidade de pagamento mensal do cliente deduzida dos saldos a vencer nos próximos 30 dias, capturando a folga financeira real disponível para assumir novos compromissos. É a medida de capacidade preferencial no modelo ($C_i$), por descolar compromissos já assumidos; quando ausente, utiliza-se `capacidade_pagamento` como alternativa. Esse campo é a ancoragem principal da restrição de capacidade individual do LP.

**`flag_filtros`** é um indicador binário (0 ou 1) que sinaliza clientes com perfil restrito por regras inegociáveis de política de crédito, negativação ativa, restrições cadastrais, histórico de fraude, entre outros. Clientes com `flag_filtros = 1` são excluídos inteiramente da otimização, pois sua inclusão exigiria variáveis binárias de decisão, o que transformaria o modelo de LP puro em programação linear inteira mista (MILP), computacionalmente muito mais custoso e fora do escopo do projeto.

**`token`** é o identificador anonimizado de cada cliente, preservado ao longo de todo o pipeline para rastreabilidade do resultado individual ao final da otimização.

Os demais campos da base, `score_interno`, `score_generico_1`, `score_generico_2`, `score_credito_cross`, `renda_estimada`, `fx_idade`, `safra_ref_uso`, foram utilizados na análise exploratória para compreensão do perfil da base e segmentação, mas não integram o modelo de otimização diretamente.

**Amostra de desenvolvimento.** Para viabilizar testes e desenvolvimento local sem dependência dos arquivos Parquet do parceiro, foi construída uma amostra de 20 clientes reais anonimizados, selecionados manualmente a partir de análise exploratória dos CSVs gerados a partir dos arquivos Parquet. A amostra divide-se em dois grupos de dez: um com clientes filtrados apenas pelo critério de elegibilidade (`flag_filtros = 0`) e outro sem essa restrição, cobrindo assim a diversidade de perfis de risco necessária para os testes de validação. Essa amostra é mantida no módulo `mock_data.py` e ativada pelo campo `"dataset": "mock"` no payload JSON da API ou pela flag `--mock` na interface de linha de comando legada.

**Parâmetros globais do modelo.** Além dos dados de clientes, o modelo depende de parâmetros globais confirmados junto ao parceiro em reuniões de kickoff. A Tabela 1 apresenta esses parâmetros com seus valores e justificativas.

**Tabela 1: Parâmetros globais do modelo**

| Parâmetro | Símbolo | Valor | Descrição |
|---|---|---|---|
| Taxa de interchange | $r$ | 1,75% a.m. | Receita mensal por unidade de limite utilizada |
| Taxa de utilização média | $u$ | 75% | Fração média do limite efetivamente gasta pelo cliente |
| Loss Given Default | $LGD$ | 0,80 | Fração do limite não recuperada em caso de inadimplência |
| Horizonte de anualização | $T$ | 12 meses | Período para equiparar receita mensal à perda esperada anual |
| Limite mínimo | $L_{\min}$ | R$ 200 | Piso operacional de concessão |
| Limite máximo | $L_{\max}$ | R$ 25.000 | Teto regulatório de concessão |
| Teto de PD financeira | $\overline{PD}^{\text{fin,ref}}$ | 2% | Teto de inadimplência financeira ponderada (restrição LP) |
| Teto de PD física | $\overline{PD}^{\text{ref}}$ | 8% | Teto de PD média da carteira (pós-processamento) |

Os parâmetros $r$, $u$ e $LGD$ foram confirmados junto à instituição financeira parceira e são consistentes com os referenciais de mercado documentados na literatura e na regulação setorial. A taxa de utilização média $u = 75\%$ reflete a fração do limite efetivamente mobilizada pelos portadores em regime de crédito rotativo, valor coerente com discussões de rentabilidade em carteiras de cartão de crédito (DEY, 2010). O $LGD = 0{,}80$ é compatível com os referenciais de perda dado o default para crédito ao consumidor sem garantia real, faixa documentada no arcabouço regulatório de Basileia II para carteiras de varejo não garantido (BCBS, 2006). A taxa de interchange $r = 1{,}75\%$ a.m. está alinhada com os patamares observados no mercado de cartões de crédito rotativo no Brasil, segmento cuja receita de intercâmbio se situa tipicamente na faixa de 1,5% a 2,0% ao mês sobre o limite utilizado.

O horizonte $T = 12$ merece justificativa especial: $r \cdot u$ representa receita mensal de interchange por unidade de limite, enquanto a `pd_produto` é treinada como probabilidade de inadimplência anual (Y1), padrão regulatório de Basileia II (BCBS, 2006). Sem o fator $T$, o modelo compararia magnitudes em horizontes temporais distintos, subestimando sistematicamente o retorno. A calibração com $T = 12$ foi verificada empiricamente pela aderência da razão receita/perda ao observado na base histórica.

#### 3.1.2. Ferramentas e Bibliotecas

O núcleo algorítmico é implementado integralmente em **Python 3.10+**, escolha justificada pelo ecossistema científico maduro, pela facilidade de integração com os sistemas internos do banco e pela exigência explícita do parceiro de entrega do motor de decisão em Python.

**NumPy** (versão 2.1.0) é a única dependência do núcleo algorítmico. Todo o tableau do Simplex, incluindo as operações de pivotamento, o teste da razão mínima e a extração da solução ótima, é implementado exclusivamente com operações matriciais NumPy (`np.zeros`, `np.eye`, `np.where`, `np.min`, `np.isclose`, fatiamento de arrays). A escolha de não usar `scipy.optimize` ou qualquer solver externo no núcleo é uma exigência do escopo do projeto: o Simplex deve ser implementado do zero.

**pandas** (versão 2.0+) é responsável por toda a manipulação tabular do pipeline: leitura e filtragem dos DataFrames de clientes, aplicação das transformações de pré-processamento, construção das colunas derivadas (`PD`, `p`, `C`, `alpha`, `pi_unit`) e formatação da saída por cliente. A separação entre a manipulação de dados (pandas) e a álgebra linear do solver (NumPy) é mantida rigorosamente: o módulo `algoritmo_simplex.py` recebe apenas arrays NumPy e desconhece a estrutura de DataFrame.

**PyArrow** (versão 21.0.0) habilita a leitura dos arquivos Parquet fornecidos pelo parceiro via `pandas.read_parquet`. É uma dependência de produção usada apenas no caminho de dados reais; no modo mock, não é acionada.

**Google OR-Tools** (pacote `ortools`, versão 9.x) é utilizado exclusivamente no ambiente de desenvolvimento e nos testes automatizados de validação numérica. O solver GLOP do OR-Tools resolve a mesma instância de LP processada pelo Simplex implementado, e os resultados são comparados. OR-Tools **não** participa do fluxo produtivo de otimização em nenhuma hipótese.

**pytest** (versão 7+) é o framework de testes automatizados. Três grupos de testes cobrem o sistema: `test_preprocess.py` e `test_simplex.py` (testes unitários do algoritmo), `test_optimize.py` (testes de integração da API REST) e `test_queue_integration.py` (testes de integração da fila Celery).

**FastAPI** e **Uvicorn** compõem a camada de exposição do modelo via API REST. O backend expõe endpoints para enfileiramento de tarefas, consulta de status, revogação e controle de fila, além de rotas para usuários, execuções, resultados, dashboard e exportação.

**asyncpg** é o driver assíncrono nativo para PostgreSQL. Ele gerencia o pool de conexões da aplicação FastAPI e implementa um codec customizado para o tipo `JSONB` do Postgres, permitindo leitura/escrita transparente de campos semiestruturados (ex.: `parametros` da execução).

**PostgreSQL 13+** é o SGBD relacional de persistência. Armazena o histórico completo de execuções (`execucoes`), os resultados individuais por cliente (`resultados`) e o cadastro de usuários (`usuarios`). O schema inclui constraints de integridade, índices parciais (ex.: apenas uma execução ativa por usuário) e views materializadas para agregação de métricas.

**Celery** orquestra a execução assíncrona do solver. O worker consome mensagens da fila `otimizacao`, executa o pipeline completo (pré-processamento → LP → Simplex → pós-processamento) e retorna o resultado para o backend de resultados do Redis.

**Redis** atua como broker de mensagens do Celery e como backend de resultados temporários. Ele recebe os payloads de otimização publicados pela API e mantém o estado das tasks até que o worker finalize e o backend persista no PostgreSQL.

**Docker** e **Docker Compose** containerizam e orquestram toda a stack. O `docker-compose.yml` sobe quatro serviços: `db` (PostgreSQL 17), `redis` (Redis 7), `backend` (API FastAPI) e `worker` (Celery + algoritmo).

**Bruno** é utilizado para testes manuais de API. A coleção documentada em `apps/backend/bruno/` cobre os endpoints de healthcheck, otimização, usuários e execuções.

**React 18** com **Vite** é o framework utilizado para o desenvolvimento do frontend. A interface compreende cinco telas funcionais que consomem a API REST do backend, permitindo que analistas de crédito configurem parâmetros, acompanhem execuções e visualizem resultados sem acesso à linha de comando.

#### 3.1.3. Ambiente de Desenvolvimento

O ambiente de execução é composto por uma stack containerizada gerenciada pelo Docker Compose a partir do diretório `apps/`. O comando `docker compose up` sobe, em conjunto, o banco PostgreSQL, o broker Redis, a API FastAPI (porta 8001) e o worker Celery.

As dependências do núcleo algorítmico estão listadas em `apps/algoritmo/requirements.txt`; as do backend estão em `apps/backend/requirements.txt`. O interpretador base é Python 3.10+.

O pipeline de otimização pode ser executado de duas formas:
1. **Via API REST** (fluxo padrão): envia-se uma requisição POST ao endpoint de otimização com um payload JSON contendo o dataset desejado, limite de linhas e sobrescrição opcional dos parâmetros globais. O sistema retorna um identificador de tarefa, que pode ser consultado assincronamente para acompanhar o status da execução.
2. **Via linha de comando** (modo desenvolvimento direto): é possível executar o módulo algorítmico diretamente, desde que as variáveis de ambiente estejam configuradas.

O conjunto de testes é dividido em três grupos:
- Testes unitários do algoritmo: verificam as etapas de pré-processamento e a corretude do método Simplex.
- Testes de integração da API: validam os endpoints REST e o fluxo completo de submissão e consulta de tarefas.
- Testes de integração da fila: verificam a comunicação entre a API, o broker e o worker Celery.

### 3.2. Métodos

Esta seção descreve todo o processamento aplicado aos dados, o algoritmo de otimização desenvolvido e a arquitetura de execução. O pipeline é organizado em etapas sequenciais: pré-processamento dos dados, formulação e resolução do modelo de Programação Linear, pós-processamento dos resultados, persistência estruturada e validação numérica da implementação.

#### 3.2.1. Visão Geral do Pipeline

A Figura 2 apresenta o fluxo completo do pipeline de otimização, desde o recebimento da requisição até a disponibilização do resultado para consulta.

```mermaid
flowchart TD
    A["Requisição de otimização"]
    B["Registro da execução\ne enfileiramento"]
    C["Execução assíncrona\npelo worker"]

    subgraph PRE["Pré-processamento"]
        P1["Filtro de elegibilidade"]
        P2["Recalibração de PD"]
        P3["Multiplicador de alavancagem α"]
        P4["Filtro de retorno esperado negativo"]
        P1 --> P2 --> P3 --> P4
    end

    subgraph LP["Otimização"]
        F["Formulação do Programa Linear"]
        G["Resolução via Algoritmo Simplex"]
        F --> G
    end

    subgraph POS["Pós-processamento"]
        Q1["Aplicação do piso mínimo\ne arredondamento"]
        Q2["Corte por inadimplência\nfísica média"]
        Q1 --> Q2
    end

    H["Persistência dos resultados"]
    I["Resultado disponível\npara consulta"]

    A --> B --> C --> PRE --> LP --> POS --> H --> I
```

*Figura 2: Fluxo do pipeline de otimização de crédito. Fonte: Autoria própria (2026).*

O princípio central de design do pipeline é a separação entre regras de negócio e solver: todas as transformações que dependem dos dados do cliente são computadas antes do solver, entregando a ele apenas constantes numéricas. Isso garante que o LP seja estritamente linear, condição necessária para a corretude e eficiência do Simplex. Além disso, a arquitetura adiciona uma separação entre orquestração (API) e computação (worker): a API nunca executa o solver diretamente; ela apenas gerencia o ciclo de vida da execução e serve como ponto único de integração para o frontend.

#### 3.2.2. Execução Assíncrona via API

O endpoint `POST /api/v1/optimize` é o ponto de entrada do fluxo produtivo. Ele aceita um payload JSON com os campos: `dataset` (`"mock"` ou `"file"`), `data_path` (caminho do Parquet quando aplicável), `limit` (número máximo de linhas) e `params` (dicionário com sobrescrição opcional de qualquer parâmetro global da Tabela 1). Essa flexibilidade permite que analistas de crédito rodem cenários de sensibilidade (ex.: variação de `pd_fin_ref` ou `LGD`) sem reiniciar o sistema.

O backend valida o payload, cria um registro na tabela `execucoes` (status inicial `em_fila`) e publica a task no Redis. O banco garante, via índice parcial único, que um mesmo usuário não possua duas execuções com status `em_fila` ou `em_execucao` simultaneamente. O ciclo de vida da execução é: `em_fila` → `em_execucao` (worker inicia) → `concluida` / `falhou` / `revogada`, com timestamps `timestamp_enfileirado`, `timestamp_inicio` e `timestamp_fim`.

Os endpoints auxiliares são: `GET /api/v1/optimize/tasks/{task_id}` (consulta de status e resultado), `DELETE /api/v1/optimize/tasks/{task_id}` (revogação, com `terminate=true` opcional) e `POST /api/v1/optimize/queue/pause|resume` (controle operacional do consumo da fila).

#### 3.2.3. Pré-processamento

O pré-processamento transforma a base bruta no conjunto $S$ de clientes elegíveis com todos os parâmetros individuais prontos para a otimização. Quatro etapas são aplicadas em sequência.

##### 3.2.3.1. Filtro de Elegibilidade

A primeira etapa remove todos os clientes com `flag_filtros = 1`. Esse campo sinaliza perfis que violam políticas inegociáveis do banco, como histórico de fraude, negativação ativa e restrições cadastrais, e cuja exclusão antes da otimização é obrigatória. A remoção pré-solver evita a necessidade de variáveis binárias de inclusão/exclusão, o que preserva o caráter de LP puro do modelo e o torna tratável em escala real.

Clientes com valores ausentes (`NaN`) nas colunas `pd_produto`, `score_propensao_contrato` e `capacidade_pagamento` / `delta_capacidade_pagamento` também são descartados nesta etapa, por impossibilidade de construção dos coeficientes do modelo.

##### 3.2.3.2. Recalibração da PD

A `pd_produto` bruta apresenta dois vieses sistemáticos documentados nas safras históricas: superestimação do risco na faixa baixa e subestimação na faixa alta, quando comparada à inadimplência efetivamente observada. Usar a PD bruta no modelo produziria uma função objetivo distorcida e restrições de risco inconsistentes com o risco real da carteira.

Para corrigir esse viés, aplica-se uma função de recalibração determinística que mapeia cada valor de `pd_produto` para uma PD calibrada anual (Y1) por meio de uma tabela de faixas (*buckets*). A tabela foi construída a partir da comparação entre os scores brutos de `pd_produto` e as taxas de inadimplência efetivamente observadas em 12 meses (Y1) nas safras históricas da carteira do parceiro. Para cada faixa do score bruto em que a divergência se mostrou sistemática, o valor calibrado foi fixado na inadimplência observada correspondente; faixas com variação monotônica foram interpoladas linearmente entre os extremos mensurados; e a faixa superior foi saturada no percentil máximo observado, evitando extrapolação para além dos dados disponíveis. A Tabela 2 apresenta o mapeamento completo.

**Tabela 2: Tabela de recalibração de PD: de pd_produto bruta para PD calibrada Y1**

| `pd_produto` bruta | PD calibrada Y1 ($PD_i$) |
|---|---|
| 0,02 a 0,04 | 0,00% |
| 0,05 a 0,14 | 1,96% |
| 0,15 | 2,73% |
| 0,16 a 0,17 | 3,89% |
| 0,18 a 0,20 | 4,12% |
| 0,21 a 0,24 | 4,62% a 4,69% (interpolação linear) |
| 0,25 a 0,28 | 5,75% |
| 0,29 a 0,30 | 6,56% |
| 0,31 a 0,36 | 7,70% a 8,19% (interpolação linear) |
| 0,37 a 0,43 | 9,57% |
| 0,44 a 0,45 | 14,10% |
| 0,46 a 0,57 | 21,43% a 21,54% (interpolação linear) |
| 0,58 a 0,61 | 25,00% |
| 0,62 | 26,19% |
| $\geq$ 0,63 | 28,57% (saturação) |

Clientes com `pd_produto` abaixo de 0,02 recebem $PD_i = 0$ (ausência de risco mensurável). Valores a partir de 0,63 saturam em $PD_i = 28{,}57\%$, teto de calibração adotado.

A recalibração é implementada em `preprocess.py` como uma varredura vetorizada das faixas sobre o array de PDs brutas. Como o resultado é um valor numérico fixo por cliente, calculado inteiramente antes do solver, a linearidade do LP é preservada: $PD_i$ chega ao solver como uma constante, não como uma variável ou função de $L_i$.

##### 3.2.3.3. Multiplicador de Alavancagem de Risco $\alpha_{f(i)}$

Com a PD calibrada estabelecida, cada cliente é classificado em uma de cinco faixas de risco e recebe um multiplicador de alavancagem $\alpha_{f(i)}$ que modula a fração de sua capacidade de pagamento que pode ser convertida em limite de crédito.

**Tabela 3: Multiplicador de alavancagem por faixa de PD calibrada**

| Faixa de $PD_i$ (Y1) | Nível de risco | $\alpha_{f(i)}$ |
|---|---|---|
| $[0\%;\ 2\%]$ | Muito baixo | 1,50 |
| $(2\%;\ 5\%]$ | Baixo | 1,20 |
| $(5\%;\ 10\%]$ | Médio | 1,00 |
| $(10\%;\ 20\%]$ | Alto | 0,60 |
| $> 20\%$ | Muito alto | 0,30 |

A lógica econômica do multiplicador reflete a natureza do produto cartão de crédito: clientes de risco muito baixo podem receber limite de até 1,5 vezes sua capacidade mensal comprovada, pois o ciclo de uso do cartão naturalmente acomoda esse patamar; clientes de risco muito alto têm a alavancagem cortada para 0,3 vezes, impedindo crescimento desproporcionado da exposição em segmentos voláteis.

Como $\alpha_{f(i)}$ é determinado exclusivamente pela $PD_i$ calibrada, uma constante no momento do solver, o produto $\alpha_{f(i)} \cdot C_i$ que compõe o lado direito da restrição de capacidade individual é igualmente uma constante. Não há produto entre variáveis de decisão nem entre variáveis e parâmetros desconhecidos: a linearidade do LP é integralmente preservada.

##### 3.2.3.4. Filtro de Retorno Esperado Negativo

A rentabilidade líquida esperada por unidade de limite concedido ao longo de um ano é:

$$\pi_i = T \cdot r \cdot u - PD_i \cdot LGD$$

O primeiro termo, $T \cdot r \cdot u$, é a receita anual acumulada de interchange (receita mensal $r \cdot u$ multiplicada pelos $T = 12$ meses do horizonte). O segundo, $PD_i \cdot LGD$, é a perda esperada anual: probabilidade de inadimplência multiplicada pela fração do limite não recuperada.

Quando $\pi_i \leq 0$, qualquer limite concedido ao cliente gera prejuízo esperado, a perda por inadimplência supera a receita de interchange independentemente do valor de $L_i$. Incluir esses clientes na otimização só poderia reduzir o valor objetivo. Eles são portanto removidos da base antes do solver, resultando no conjunto final de clientes elegíveis $S$.

O ponto crítico de corte é $PD^* = T \cdot r \cdot u / LGD = 0{,}1575 / 0{,}80 \approx 19{,}69\%$: clientes com PD calibrada acima desse limiar são estruturalmente inviáveis nos parâmetros atuais e não integram a oferta.

Ao final das quatro etapas de pré-processamento, cada cliente $i \in S$ possui os seguintes atributos computados e prontos para a formulação do LP: $PD_i$ (PD calibrada Y1), $p_i$ (propensão normalizada), $C_i$ (capacidade de pagamento), $\alpha_{f(i)}$ (multiplicador de risco) e $\pi_i$ (rentabilidade unitária).

#### 3.2.4. Formulação do Modelo de Programação Linear

O problema de definição de limites é formulado como um programa linear sobre o conjunto $S$ de clientes pré-aprovados. A variável de decisão é $L_i \in \mathbb{R}_+$ para cada $i \in S$, representando o limite de crédito contínuo a ser ofertado.

**Função objetivo.** O modelo maximiza o retorno esperado anual da carteira, ponderado pela probabilidade de conversão de cada cliente:

$$\max \sum_{i \in S} p_i \cdot \pi_i \cdot L_i$$

O coeficiente $c_i = p_i \cdot \pi_i$ é calculado integralmente no pré-processamento e chega ao solver como um número fixo por cliente. A função objetivo é uma combinação linear estrita das variáveis $L_i$.

**Restrição R1, Capacidade de pagamento ajustada por risco.** O limite não pode exceder o produto entre a capacidade do cliente e seu multiplicador de risco, tampouco o teto regulatório:

$$L_i \leq b_i = \min(\alpha_{f(i)} \cdot C_i,\ L_{\max}) \quad \forall\ i \in S$$

A operação $\min$ é calculada em pré-processamento e produz um único valor $b_i$ por cliente. A restrição entregue ao solver é a desigualdade linear $L_i \leq b_i$.

**Restrição R2, Inadimplência financeira ponderada.** A PD média ponderada pelos limites da carteira ofertada não pode superar o teto $\overline{PD}^{\text{fin,ref}}$. Reorganizando para a forma padrão de solver:

$$\sum_{i \in S} (PD_i - \overline{PD}^{\text{fin,ref}}) \cdot L_i \leq 0$$

Esta é a restrição de maior impacto na composição da carteira: clientes com $PD_i > \overline{PD}^{\text{fin,ref}}$ pressionam a restrição; clientes com $PD_i < \overline{PD}^{\text{fin,ref}}$ atuam como "espaço" que viabiliza a inclusão dos mais arriscados. É por R2 que o solver equilibra o risco agregado da carteira.

**Restrição R3: Não-negatividade.** $L_i \geq 0$ para todo $i \in S$.

O problema completo tem $n = |S|$ variáveis de decisão e $n + 1$ restrições funcionais. A construção das matrizes $c$, $A$ e $b$ é responsabilidade da função `build_lp` (módulo `lp_builder.py`), que recebe o DataFrame pré-processado e retorna os arrays NumPy prontos para o solver. A função `build_lp` é invocada dentro da task Celery (`apps/algoritmo/tasks.py`), não mais por uma chamada direta de linha de comando. Os parâmetros globais são injetados via objeto `Settings` do FastAPI, podendo ser sobrescritos por requisição no campo `params` do payload JSON.

#### 3.2.5. Algoritmo Simplex

O Simplex primal tabular foi implementado em Python com NumPy, sem nenhuma biblioteca de programação linear. A implementação segue a formulação padrão de maximização com variáveis de folga.

**Forma padrão e tableau inicial.** O problema é convertido para a forma padrão pela introdução de $m$ variáveis de folga, uma por restrição. O tableau é uma matriz $(m+1) \times (n+m+1)$:

$$\text{tableau} = \begin{bmatrix} A & I_m & b \\ -c^\top & 0_m^\top & 0 \end{bmatrix}$$

A base inicial é composta pelas $m$ variáveis de folga, que fornecem uma solução básica viável imediata sem necessidade de Fase I. Isso é possível porque o lado direito $b$ de todas as restrições é não-negativo por construção do pré-processamento: $b_i = \min(\alpha_{f(i)} \cdot C_i, L_{\max}) \geq 0$ e o lado direito de R2 é zero.

**Critério de entrada: Regra de Bland.** A cada iteração, a coluna pivô é a variável de menor índice com coeficiente estritamente negativo na linha objetivo (abaixo de $-\varepsilon$, com $\varepsilon = 10^{-9}$). A regra de Bland garante finitude do algoritmo: nenhuma base é visitada duas vezes, eliminando o risco de ciclagem em instâncias degeneradas (BLAND, 1977).

**Critério de saída: Razão mínima.** A linha pivô é determinada pelo teste da razão mínima entre todas as linhas com coeficiente positivo na coluna pivô. Em caso de empate, aplica-se novamente o critério de Bland (menor índice da variável básica). Se todas as linhas tiverem coeficiente não-positivo, o problema é ilimitado e uma exceção é lançada.

**Pivotamento.** A linha pivô é normalizada pelo elemento pivô e subtraída de todas as demais linhas (incluindo a linha objetivo), zerando o coeficiente na coluna pivô. A coluna pivô torna-se canônica e a variável correspondente entra na base.

**Extração da solução.** Ao término, para cada variável $L_i$: se a coluna $j$ é canônica com 1 na linha $r$, então $L_i = b_r$; caso contrário, $L_i = 0$. A verificação de canonicidade usa tolerância de $10 \cdot \varepsilon$ para tratar ruído numérico acumulado nos pivotamentos. O valor ótimo da função objetivo é lido da última célula do tableau.

O limite máximo de iterações é 10.000, com exceção de `RuntimeError` em caso de atingimento (indicativo de instância patológica).

#### 3.2.6. Pós-processamento e Persistência

A solução ótima contínua $L^* = (L_1^*, \ldots, L_n^*)$ retornada pelo solver é ajustada por duas regras operacionais do negócio que não são expressáveis como restrições lineares sem o uso de variáveis inteiras.

**Aplicação do piso e arredondamento.** Clientes com $0 < L_i^* < L_{\min}$ ($L_{\min} = \text{R\$ } 200$) têm o limite zerado. Limites nessa faixa têm baixa atratividade comercial para o cliente e geram custos operacionais de emissão sem retorno proporcional. Os limites aprovados ($L_i^* \geq L_{\min}$) são então arredondados para o múltiplo de R\$ 50 mais próximo sem ultrapassar a capacidade de pagamento $C_i$, padrão operacional que simplifica a comunicação da oferta ao cliente. Após o arredondamento, o piso é reaplicado para tratar casos em que o arredondamento para baixo resulte em $L_i^* < L_{\min}$.

**Corte por inadimplência física (*bottom-up*).** O LP controla a inadimplência financeira ponderada (R2), mas não a inadimplência física, isto é, a PD média simples dos clientes aprovados. Incluí-la como restrição do LP exigiria uma razão entre somatórias, o que é não-linear sem variáveis inteiras. Por isso, ela é monitorada no pós-processamento: calcula-se $\overline{PD} = \frac{1}{|A|} \sum_{i \in A} PD_i$, onde $A$ é o conjunto de clientes aprovados. Se $\overline{PD} > \overline{PD}^{\text{ref}}$ (teto de 8%), o cliente de maior $PD_i$ em $A$ é removido ($L_i^* \leftarrow 0$) e o processo repete-se até o teto ser respeitado ou a carteira ficar vazia.

Na prática, esse corte raramente é acionado em razão de dois mecanismos combinados. O primeiro é o filtro da Seção 3.2.3.4, que elimina previamente clientes com $PD_i > 19{,}69\%$. O segundo, e mais determinante, é o efeito disciplinador da própria restrição R2: ao exigir que a PD média ponderada pelos limites não ultrapasse $\overline{PD}^{\text{fin,ref}} = 2\%$, R2 força o solver a concentrar a alocação de limite predominantemente em clientes de baixa PD, deprimindo também a PD simples média da carteira aprovada para valores consistentemente inferiores ao teto físico de 8%. A inadimplência física é, portanto, controlada indiretamente pela restrição financeira antes mesmo de o pós-processamento ser alcançado.

**Persistência estruturada.** Após a conclusão do pós-processamento, o worker retorna um payload contendo `summary` (métricas agregadas) e `clients` (lista de decisões individuais). O backend persiste esses dados no PostgreSQL: a tabela `execucoes` recebe o sumário e os metadados da rodada (`parametros` JSONB, `base_origem`, `base_hash` SHA-256, `valor_objetivo_lp`, `lucro_total_realizado`), enquanto a tabela `resultados` recebe uma linha por cliente, com um snapshot completo dos atributos que entraram no LP (`pd_original`, `pd_recalibrada`, `faixa_pd`, `alpha`, `pi_unit`, `p`, `l_otimo_lp`, `l_final`, `lucro_realizado`, `elegivel`, `aprovado`, `motivo_rejeicao`).

Essa modelagem garante **rastreabilidade completa**: qualquer decisão individual pode ser reconstruída a partir do registro histórico, independentemente de evoluções no algoritmo. A materialized view `dashboard_execucao` pré-computa métricas agregadas (exposição total, limite médio, taxa de aprovação, custo do pós-processamento) para consumo eficiente do frontend.

#### 3.2.7. Validação Numérica

A corretude da implementação do Simplex é verificada por comparação com o solver GLOP do Google OR-Tools. O procedimento é automatizado via pytest: (i) os dados da amostra de 20 clientes passam pelo pré-processamento completo; (ii) `build_lp` constrói os vetores $c$, $A$ e $b$; (iii) o mesmo problema é enviado ao Simplex implementado e ao GLOP; (iv) os resultados são comparados com tolerâncias de $10^{-6}$ no valor objetivo e $10^{-5}$ no vetor solução.

Os testes unitários do pré-processamento cobrem 8 casos da tabela de recalibração de PD (incluindo saturação e entrada abaixo da faixa mínima), 5 casos do multiplicador $\alpha$ (nas fronteiras exatas de cada faixa), e casos do filtro de retorno esperado com os parâmetros globais confirmados.

Além da validação algorítmica, o projeto inclui testes de integração que garantem a correção da arquitetura distribuída. O arquivo `apps/backend/tests/test_optimize.py` cobre 10 cenários da API: enfileiramento com payload válido e inválido, consulta de status em estados `SUCCESS` e `FAILURE`, revogação simples e com terminação forçada, e pausa/retomada de consumo da fila. O arquivo `apps/algoritmo/test_queue_integration.py` valida o fluxo completo produtor → broker → worker, disparando tasks mock no Redis e verificando o retorno via pytest. Esses testes são executados apenas quando a variável de ambiente `RUN_CELERY_INTEGRATION=1` está ativa, evitando execuções acidentais em ambientes sem o broker disponível.

---

## 4. Resultados

&ensp;Esta seção apresenta os resultados da execução consolidada registrada em [resultado_base_completa.csv](../../resultado_base_completa.csv), que reúne 1.826.035 clientes processados pelo pipeline de otimização. Os dados permitem avaliar o comportamento agregado do modelo em termos de volume aprovado, distribuição dos limites e relação entre risco e decisão.

### 4.1. Resultado Agregado da Execução

&ensp;A Tabela 4 resume os principais indicadores extraídos da base completa.

| Métrica | Valor |
|---|---:|
| Clientes processados | 1.826.035 |
| Clientes aprovados | 621.361 |
| Clientes recusados | 1.204.674 |
| Taxa de aprovação | 34,0% |
| PD média da base total | 4,51% |
| PD média da carteira aprovada | 1,52% |
| Limite médio aprovado | R$ 2.005,41 |
| Limite mediano aprovado | R$ 1.350,00 |
| Soma dos limites aprovados | R$ 1.246.086.000,00 |

&ensp;O resultado mostra uma seleção restritiva, com pouco mais de um terço da base recebendo oferta final. A diferença entre a PD média total (4,51%) e a PD média da carteira aprovada (1,52%) confirma que o modelo concentra limite nos perfis de menor risco, sem abandonar a escala operacional.

![Resultado da otimização por status](../../assets/resultado_base_completa_status.png)

*Figura 3: Distribuição do status final na base completa. Fonte: Autoria própria (2026), com dados de resultado_base_completa.csv.*

### 4.2. Distribuição dos Limites Sugeridos

&ensp;A distribuição dos limites aprovados é assimétrica e concentrada nos valores mais baixos, o que é compatível com o piso operacional, com o arredondamento para múltiplos de R$ 50 e com a própria estrutura de capacidade de pagamento dos clientes. A mediana de R$ 1.350,00 e a média de R$ 2.005,41 indicam cauda à direita, isto é, poucos clientes recebem limites elevados enquanto a massa principal permanece em faixas intermediárias.

&ensp;Os valores mais frequentes aparecem logo acima do piso mínimo, com forte concentração nos primeiros degraus de concessão. Esse comportamento é consistente com uma função objetivo que maximiza retorno esperado por unidade de limite e, ao mesmo tempo, obedece a restrições de capacidade individual e risco agregado.

![Distribuição dos limites aprovados](../../assets/resultado_base_completa_limites.png)

*Figura 4: Histograma dos limites aprovados. Fonte: Autoria própria (2026), com dados de resultado_base_completa.csv.*

### 4.3. Relação entre Risco e Decisão

&ensp;A taxa de aprovação por faixa de PD calibrada revela o mecanismo central de seleção do modelo: conforme o risco aumenta, a probabilidade de aprovação diminui até se anular nas faixas mais altas. Na prática, o solver deixa de alocar limite quando o ganho esperado marginal não compensa a perda associada ao default sob os parâmetros vigentes.

&ensp;Esse comportamento confirma que a combinação entre PD calibrada, retorno unitário e restrição de risco financeiro produz uma fronteira de decisão coerente com o objetivo do projeto. Em especial, o modelo praticamente não concede limite acima de aproximadamente 5,6% de PD calibrada, o que preserva a carteira em um patamar de risco médio bastante inferior ao da base total.

![Taxa de aprovação por faixa de risco](../../assets/resultado_base_completa_pd_taxa_aprovacao.png)

*Figura 5: Taxa de aprovação por faixa de PD calibrada. Fonte: Autoria própria (2026), com dados de resultado_base_completa.csv.*

### 4.4. Interpretação Operacional

&ensp;Em termos de negócio, os resultados indicam que a política ótima não é homogênea: o modelo seleciona com intensidade os clientes de menor risco e limita a exposição nos perfis intermediários e altos. A consequência é uma carteira aprovada com PD média de 1,52%, o que reforça a aderência do modelo ao apetite de risco definido para o problema.

&ensp;A concentração de limites nas primeiras faixas também sugere uma solução operacionalmente prudente, pois reduz o volume de concessões elevadas sem necessidade de regras manuais adicionais. Assim, a solução obtida é compatível com uma estratégia de escalonamento automático de ofertas, mantendo rastreabilidade e controle sobre o risco agregado.

### 4.5. Síntese dos Resultados

&ensp;Em síntese, a execução consolidada mostra que o modelo é capaz de processar uma base em larga escala, filtrar clientes de maior risco e concentrar o crédito em perfis com melhor relação entre retorno esperado e inadimplência. Os três gráficos desta seção resumem esse comportamento: volume aprovado, distribuição dos limites e seletividade por faixa de PD.

---

## 5. Análise e Discussão

&ensp;Os resultados apresentados na Seção 4 permitem examinar, em conjunto, três dimensões complementares do desempenho da solução: a aderência ao objetivo de negócio, o papel disciplinador das restrições ativas na composição da carteira ótima e as fronteiras teóricas impostas pelas hipóteses do modelo.

### 5.1. Impacto das Restrições Ativas na Solução Ótima

&ensp;A restrição de inadimplência financeira ponderada (R2) é a restrição estruturante da solução. Com teto $\overline{PD}^{\text{fin,ref}} = 2\%$ e uma base em que a PD média total é de 4,51%, R2 força o solver a compor a carteira de forma deliberadamente assimétrica: clientes de baixo risco ($PD_i < 2\%$) funcionam como folga que viabiliza a inclusão controlada de clientes de risco mais elevado. Ao otimizar a função objetivo ponderada por propensão, o solver não maximiza simplesmente o volume de aprovações, ele aloca os maiores limites onde o produto $p_i \cdot \pi_i$ é mais alto, observando a restrição de risco agregado.

&ensp;A evidência desse comportamento aparece na seletividade da solução: apenas 34,0% dos 1.826.035 clientes processados receberam oferta final. Os demais 66,0% foram excluídos porque sua inclusão deterioraria a PD financeira ponderada além do teto ou porque seus coeficientes de retorno unitário ajustado por propensão não compensavam o custo sobre a restrição R2. O resultado mais expressivo desse mecanismo é a diferença entre a PD média da base total (4,51%) e a PD média da carteira aprovada (1,52%): o modelo reduz o risco médio em 66,3% ao selecionar sistematicamente os perfis de menor inadimplência esperada.

&ensp;A restrição de inadimplência física, aplicada no pós-processamento com teto de 8%, mostrou-se inativa: a PD média física resultante foi de 1,52%, muito abaixo do teto. Esse resultado confirma o mecanismo descrito na Seção 3.2.6: a restrição R2, ao exigir que a PD ponderada pelos limites não ultrapasse 2%, já exerce efeito disciplinador sobre a PD simples da carteira aprovada, tornando o corte bottom-up redundante para as distribuições de PD observadas nas safras do parceiro. A restrição física existe como salvaguarda para cenários com distribuições de risco adversas, não como regulador ativo no regime operacional esperado.

&ensp;As restrições individuais de capacidade ajustada por risco (R1) determinam o teto de cada variável $L_i$. Sua ativação depende do perfil do cliente: clientes de risco muito baixo ($\alpha_{f(i)} = 1{,}50$) tendem a ter R1 inativa, pois o limite ótimo fica abaixo do teto individual; clientes de risco alto ($\alpha_{f(i)} \in \{0{,}30;\ 0{,}60\}$) tendem a ter R1 ativa, pois a propensão e o retorno unitário elevados levariam o solver a conceder mais do que a capacidade ajustada permite. Esse comportamento é coerente com o objetivo do multiplicador $\alpha_{f(i)}$: proteger a exposição individual nos segmentos de maior volatilidade. O limite médio de R$ 2.005,41 com mediana de R$ 1.350,00 reflete essa dinâmica: a cauda à direita é composta principalmente por clientes de baixo risco com alta capacidade de pagamento, enquanto a massa principal permanece em faixas conservadoras.

### 5.2. Comparação com o Benchmark da Política Atual

&ensp;A política vigente do parceiro utiliza como referência de inadimplência física um teto de 8%. A carteira otimizada apresentou PD física média de 1,52%, representando redução de 81,0% em relação ao teto de referência. Embora essa folga confirme o controle rigoroso de risco, ela levanta uma questão estratégica relevante: o modelo está sendo conservador em excesso, deixando de aprovar clientes que seriam viáveis sob a política atual?

&ensp;A resposta está na natureza da restrição ativa. O modelo é conservador não porque o teto físico esteja próximo do atingimento, mas porque a restrição financeira R2 ($\overline{PD}^{\text{fin,ref}} = 2\%$) é consideravelmente mais restritiva que o teto físico de referência. A política atual de 8% de inadimplência física é uma média simples sobre o volume de clientes; R2, por ser ponderada pelos limites concedidos, concentra a pressão exatamente nos clientes de maior risco que receberiam os maiores limites. Em suma, o modelo produz uma carteira com menor inadimplência esperada do que a exigida pelo benchmark físico porque opera com um instrumento de controle mais granular e, portanto, mais eficiente para o objetivo de maximização de retorno.

&ensp;A comparação de retorno esperado com um baseline empírico da política atual não é possível diretamente, pois a política anterior não produzia um valor objetivo monetário auditável. O que os resultados demonstram é que, dada a base de 1.826.035 clientes e os parâmetros confirmados pelo parceiro, o modelo seleciona 621.361 clientes para oferta, com soma total de limites aprovados de R$ 1.246.086.000,00, respeitando simultaneamente as restrições de risco estabelecidas. A rastreabilidade e a auditabilidade do processo decisório, com cada aprovação ou rejeição documentada pelos atributos que determinaram a decisão, constituem, por si sós, avanços relevantes em relação ao processo heurístico anterior, independentemente da quantificação do ganho incremental.

### 5.3. Comparação com Resultados da Literatura

&ensp;A execução do modelo sobre 1.826.035 clientes reais permite posicionar os resultados obtidos em relação aos trabalhos revisados na Seção 2, ainda que comparações diretas de magnitude sejam limitadas pela heterogeneidade dos contextos e métricas empregadas.

&ensp;Alfonso-Sánchez et al. (2024) demonstraram que políticas aprendidas por reforço superam estratégias estáticas em lucro esperado simulado. A presente solução converge nesse resultado na medida em que produz uma carteira cujo risco médio físico (1,52%) se situa muito abaixo do teto de referência da política vigente (8%), mantendo retorno esperado positivo em escala real. A diferença fundamental reside na auditabilidade: enquanto o modelo de aprendizado por reforço é uma caixa-preta com ações binárias, o LP determinístico permite rastrear cada aprovação ao coeficiente $c_i = p_i \cdot \pi_i$ que a motivou, requisito indispensável em ambientes bancários regulados.

&ensp;Dey (2010) estabelece que tratar limite e taxa de juros de forma integrada supera abordagens de scoring isolado em rentabilidade. A presente formulação valida essa premissa em um eixo diferente: ao combinar propensão à contratação ($p_i$) com rentabilidade unitária ($\pi_i$) em um único coeficiente de otimização, o modelo supera a lógica de aprovação puramente baseada em score de crédito, que não considera o valor esperado do contrato, sem exigir a complexidade computacional de modelos dinâmicos mais elaborados, viabilizando o processamento em escala real com um solver LP de implementação direta.

&ensp;Chun e Lejeune (2020) mostram que incorporar a contribuição marginal ao risco da carteira melhora a fronteira risco-retorno. A restrição R2 do presente modelo captura esse efeito de forma linear: ao penalizar clientes com $PD_i > \overline{PD}^{\text{fin,ref}}$ e liberar espaço para clientes com $PD_i < \overline{PD}^{\text{fin,ref}}$, a formulação induz a mesma lógica de composição de carteira com risco controlado sem a não-convexidade que, em Chun e Lejeune, limita a escalabilidade do método.

&ensp;Os trabalhos nacionais de Scarpel e Milioni (2002) e Brito, Assaf Neto e Corrar (2009) validaram a arquitetura preditivo-prescritiva para decisões binárias de concessão a pessoas jurídicas. Os resultados obtidos aqui estendem essa arquitetura para decisões contínuas de limite a pessoas físicas em escala de varejo bancário, confirmando que a combinação de modelos preditivos (scores de PD e propensão fornecidos pelo banco) com modelo prescritivo (LP) produz decisões consistentes com as políticas de risco da instituição, mesmo quando a dimensão do problema supera em ordens de grandeza os casos estudados na literatura nacional.

### 5.4. Limitações do Modelo e Implicações Práticas

&ensp;O modelo, tal como implementado, repousa sobre três hipóteses simplificadoras cujas implicações merecem atenção antes de qualquer generalização dos resultados.

&ensp;A primeira é o **$LGD$ fixo em 0,80**. Na prática, a fração não recuperada em caso de inadimplência varia com o perfil do cliente, a faixa de renda, o estágio de maturidade do contrato e as políticas de recuperação da instituição. Adotar um valor global único subestima a perda esperada de clientes com menor capacidade de renegociação e superestima para clientes com histórico de pagamento mais previsível. Uma calibração de $LGD$ por faixa de renda ou segmento de PD refinaria tanto a função objetivo quanto a restrição R2, cujos coeficientes $(PD_i - \overline{PD}^{\text{fin,ref}})$ incorporam indiretamente o efeito do $LGD$ via $\pi_i$.

&ensp;A segunda é a **taxa de utilização $u$ fixa em 75%**. Esse parâmetro representa a fração do limite efetivamente mobilizada em regime de crédito rotativo. Clientes de alta renda tendem a usar o cartão como instrumento de conveniência, quitando integralmente a fatura, e apresentam $u$ efetivo próximo de zero para a parcela rotativa; clientes de menor renda tendem a rolar saldo, com $u$ próximo de 1. Usar 75% como constante global gera erros sistemáticos de precificação: superestima o retorno esperado de clientes transactors e subestima o de clientes revolvers. Como $u$ aparece diretamente no coeficiente $c_i = p_i \cdot (T \cdot r \cdot u - PD_i \cdot LGD)$, o viés se propaga para as decisões de alocação de limite.

&ensp;A terceira limitação é o **horizonte temporal estático**. O modelo otimiza o limite no momento da oferta sem considerar que o comportamento de pagamento e o risco de inadimplência evoluem ao longo do ciclo de vida do contrato. A formulação de programa linear determinístico não captura o efeito de ajustes periódicos de limite, recalibrações de PD nem o risco de superendividamento progressivo. A extensão para modelos dinâmicos de decisão representaria o caminho natural para incorporar essas dinâmicas, ao custo de maior complexidade computacional e demanda por dados históricos longitudinais.

&ensp;Uma limitação adicional, de natureza operacional, é o tratamento binário do campo `flag_filtros`. A exclusão dura de clientes flagados preserva a linearidade do modelo e evita a introdução de variáveis binárias, mas descarta sem análise um grupo potencialmente heterogêneo. Clientes com restrições reversíveis, como inadimplências sanadas recentemente, poderiam ser tratados com limites penalizados em vez de exclusão completa, o que exigiria uma extensão do modelo para programação linear inteira mista (MILP) e implicaria custo computacional substancialmente maior.

### 5.5. Possíveis Aplicações da Solução

&ensp;A arquitetura desenvolvida não é restrita ao contexto específico de uma campanha pontual de pré-aprovação: ela pode ser reaproveitada em diferentes momentos do ciclo de vida do crédito e em distintos contextos operacionais de uma instituição financeira de varejo.

&ensp;**Campanhas de aquisição de cartão.** O uso mais direto é a parametrização de campanhas de oferta ativa: dado um conjunto de clientes elegíveis, identificados por modelos de prospecção, o LP define, para cada cliente, se uma oferta deve ser feita e qual o valor do limite, maximizando o retorno esperado da carteira resultante. A integração com o motor interno de decisão é facilitada pela natureza do output: uma linha por cliente com `token`, `l_final` e `aprovado`, diretamente consumível por sistemas de CRM e plataformas de oferta digital.

&ensp;**Revisão periódica de limites.** O modelo pode ser reexecutado mensalmente ou trimestralmente sobre a base de clientes ativos, alimentado com PDs e propensões recalibradas. Essa aplicação transforma a revisão de limite, hoje frequentemente baseada em regras estáticas, em um processo de otimização contínua, permitindo aumentar o limite de clientes que melhoraram seu perfil de risco e reduzir ou zerar a exposição naqueles que deterioraram.

&ensp;**Simulação de cenários e stress testing.** A sobrescrição de parâmetros globais via campo `params` do payload da API permite que analistas de risco rodem cenários alternativos sem modificar o código: aumento do $LGD$ para simular deterioração macroeconômica, elevação de $\overline{PD}^{\text{fin,ref}}$ para avaliar o impacto de afrouxamento da política de risco, ou redução de $r$ para antecipar pressão sobre o spread de interchange. O resultado de cada cenário é persistido com seus parâmetros no PostgreSQL, viabilizando comparação estruturada entre rodadas.

&ensp;**Auditoria regulatória e conformidade.** A rastreabilidade individual da decisão, em que cada aprovação ou rejeição é documentada com `pd_recalibrada`, `alpha`, `pi_unit`, `p` e `motivo_rejeicao`, atende diretamente às exigências de explicabilidade impostas por marcos regulatórios como a Resolução CMN nº 4.966/2021 (risco de crédito) e as diretrizes do Banco Central sobre modelos internos. Em um ambiente em que decisões automatizadas de crédito precisam ser justificadas individualmente perante o regulador, a transparência algorítmica do LP é uma vantagem estrutural em relação a modelos de aprendizado de máquina sem explicabilidade nativa.

&ensp;**Derivação de políticas de crédito a partir da otimização.** A análise da solução ótima pode ser usada inversamente: em vez de impor regras heurísticas e verificar seu impacto, a instituição pode executar o LP e inferir, a partir do comportamento das restrições ativas, qual política de risco está implicitamente sendo praticada. Esse uso diagnóstico permite alinhar as diretrizes formais de política com a lógica de alocação que o modelo revela como ótima dado o apetite de risco declarado.

### 5.6. Direções Futuras de Evolução

&ensp;Com base nas limitações identificadas, três direções prioritárias se apresentam para o desenvolvimento da solução. A primeira é a **individualização de $u$ e $LGD$**: a estimação desses parâmetros por segmento de renda, histórico de uso do produto ou modelo preditivo dedicado refinaria os coeficientes da função objetivo e reduziria o viés sistemático de precificação, aproximando o retorno modelado do retorno efetivamente observado na carteira. A segunda é a **extensão para horizonte dinâmico**: estados definidos pelo score de PD corrente e histórico de pagamento permitiriam capturar o valor de longo prazo da relação cliente-banco, indo além da otimização estática de um único ciclo de concessão. A terceira é a **reformulação analítica via knapsack fracionário** para instâncias com restrição única: quando R2 é a única restrição de acoplamento, o LP admite solução em $O(n \log n)$ por ordenação dos clientes pela razão benefício-custo $(p_i \cdot \pi_i) / (PD_i - \overline{PD}^{\text{fin,ref}})$ e preenchimento guloso do teto de PD, eliminando o pivotamento iterativo e tornando o solver escalável para bases acima de 1 milhão de clientes sem degradação de desempenho.

---

## 6. Conclusão

&ensp;Este trabalho desenvolveu e implementou um modelo de otimização linear para a definição individualizada de limites pré-aprovados de cartão de crédito, com o objetivo de maximizar o retorno esperado da carteira respeitando restrições de risco e política de crédito. O objetivo proposto foi plenamente atingido: o pipeline produzido, composto por pré-processamento determinístico, formulação de programa linear e algoritmo Simplex implementado do zero em Python com NumPy, é capaz de processar bases de grande escala, produzindo decisões auditáveis, rastreáveis e consistentes com as restrições de negócio estabelecidas pelo parceiro.

&ensp;Os principais resultados obtidos confirmam tanto a viabilidade técnica quanto o impacto quantitativo da solução. Na execução consolidada sobre uma base de 1.826.035 clientes, o modelo aprovou 621.361 clientes (34,0% da base total processada), com PD média da carteira aprovada de 1,52%, bem abaixo do teto físico de 8%, e soma total de limites aprovados de R$ 1.246.086.000,00. A diferença entre a PD média da base total (4,51%) e a PD média da carteira aprovada (1,52%) evidencia a capacidade do modelo de selecionar sistematicamente os perfis de menor risco, reduzindo a inadimplência esperada em 66,3% em relação à média da base de entrada. A adoção do algoritmo Simplex com variáveis limitadas (*bounded variable simplex*) tornou o solver compatível com a escala real da carteira do parceiro, evitando a construção explícita de um tableau de dimensão proibitiva para bases de 1,8 milhão de clientes. A corretude numérica do Simplex implementado foi verificada por comparação com o solver GLOP do Google OR-Tools, com tolerâncias de $10^{-6}$ no valor objetivo e $10^{-5}$ no vetor solução para todos os casos de teste.

&ensp;Para trabalhos futuros, identificam-se três direções prioritárias de evolução. A primeira é a incorporação de heterogeneidade comportamental no parâmetro de utilização $u$: o modelo atual adota $u = 75\%$ como constante global; estimativas individualizadas por segmento de renda ou histórico de uso aumentariam a precisão da função objetivo e reduziriam o viés de subestimação do retorno para clientes de baixa utilização. A segunda é a extensão do horizonte de análise para um modelo dinâmico, que permitiria capturar o efeito do ajuste de limite ao longo do tempo sobre o comportamento de pagamento e o risco de inadimplência. A terceira é a implementação de perturbação lexicográfica de $b$ para tratar degenerescência em instâncias com restrições de PD muito restritivas, garantindo convergência formal mesmo em casos-limite, e a exploração da reformulação analítica via knapsack fracionário para instâncias acima de 1 milhão de clientes, que resolveria o mesmo LP em $O(n \log n)$ sem pivotamento.

---

## 7. Referências Bibliográficas

ALFONSO-SÁNCHEZ, S.; SOLANO, J.; CORREA-BAHNSEN, A.; SENDOVA, K. P.; BRAVO, C. Optimizing credit limit adjustments under adversarial goals using reinforcement learning. European Journal of Operational Research, Amsterdam, v. 315, n. 2, p. 802–817, 2024. DOI: 10.1016/j.ejor.2023.12.025. Disponível em: https://doi.org/10.1016/j.ejor.2023.12.025.

BASEL COMMITTEE ON BANKING SUPERVISION (BCBS). International convergence of capital measurement and capital standards: a revised framework. Basel: Bank for International Settlements, 2006. Disponível em: https://www.bis.org/publ/bcbs128.htm. Acesso em: 29 maio 2026.

BLAND, R. G. New finite pivoting rules for the simplex method. Mathematics of Operations Research, Catonsville, v. 2, n. 2, p. 103–107, 1977. DOI: 10.1287/moor.2.2.103. Disponível em: https://doi.org/10.1287/moor.2.2.103.

BRITO, G. A. S.; ASSAF NETO, A.; CORRAR, L. J. Modelo de risco e decisão de crédito baseado em estrutura de capital com informação assimétrica. Pesquisa Operacional, Rio de Janeiro, v. 29, n. 1, p. 139–160, 2009. DOI: 10.1590/S0101-74382009000100008. Disponível em: https://www.scielo.br/j/pope/a/VC4ytjYNQxtkXtbk7gWqsgn/

CHUN, So Yeon; LEJEUNE, Miguel A. Risk-based loan pricing: portfolio optimization approach with marginal risk contribution. Computers & Operations Research, Oxford, v. 117, p. 104888, 2020. DOI: 10.1016/j.cor.2020.104888. Disponível em: https://doi.org/10.1016/j.cor.2020.104888.

DEY, S. Modeling the combined effects of credit limit management and pricing actions on profitability of credit card operations. International Journal of Business and Management, v. 5, n. 4, p. 168, 2010. DOI: 10.5539/ijbm.v5n4p168. Disponível em: https://doi.org/10.5539/ijbm.v5n4p168.

PAGE, M. J. et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. BMJ, London, v. 372, n. 71, 2021. DOI: 10.1136/bmj.n71. Disponível em: https://doi.org/10.1136/bmj.n71.

SCARPEL, R. A.; MILIONI, A. Z. Utilização conjunta de modelagem econométrica e otimização em decisões de concessão de crédito. Pesquisa Operacional, Rio de Janeiro, v. 22, n. 1, p. 61–72, 2002. DOI: 10.1590/S0101-74382002000100005. Disponível em: https://www.scielo.br/j/pope/a/3DkFSwbgRxdtDDG6MSPBDLM/
