# Entendimento da Experiência do Usuário

Esse documento contém o entendimento de UX desenvolvido inicialmente na Sprint 01. Ele possui as Personas, User Stories e Jornadas de usuário do projeto.

[Link para o representações visuais](https://canva.link/ky9dw3bvhym64jq)

## Sumário

- [Introdução](#introducao)
- [Persona 1](#persona-1)

	- [User Stories da Persona 1](#user-stories-da-persona-1)

- [Persona 2](#persona-2)

	- [User Stories da Persona 2](#user-stories-da-persona-2)

- [Mapa da Jornada do Usuário](#mapa-da-jornada-do-usuario)

	- [Mapa da Jornada da Persona 1](#mapa-da-jornada-da-persona-1)

	- [Mapa da Jornada da Persona 2](#mapa-da-jornada-da-persona-2)

- [Conclusão](#conclusao)
- [Referências](#sec-referencias)

## 1. Introdução

&emsp;O Banco Pan/BTG atua na concessão de crédito a pessoas físicas e enfrenta o desafio de definir, para cada cliente elegível, o limite pré-aprovado de cartão de crédito de forma ótima, equilibrando retorno esperado, risco de inadimplência e capacidade de pagamento. Esse processo envolve times com perfis complementares: analistas de crédito, que definem as políticas e validam os resultados, e cientistas de dados, que desenvolvem e mantêm os modelos de otimização.

&emsp;A partir das informações obtidas no TAPI e das falas compartilhadas pelos parceiros de projeto durante o Onboarding, foram mapeadas duas personas que representam esses perfis: **Joana Amorim**, analista de crédito que representa o perfil de negócio (Persona Principal), e **Lucas Ribeiro**, cientista de dados que representa o perfil técnico (Persona Auxiliar). Ambas compartilham o mesmo contexto operacional, mas possuem necessidades e formas de interação distintas com a solução.

## 2. Joana Amorim - Persona Principal

### **Joana Amorim**, 63 anos

&emsp;O Banco Pan/BTG busca definir, para cada cliente elegível, o limite pré-aprovado 
de cartão de crédito de forma ótima, equilibrando retorno esperado, risco de 
inadimplência e capacidade de pagamento. É nesse contexto que Joana atua.

&emsp;É Analista de Crédito no time de políticas de crédito do Banco Pan/BTG. Com 
formação em Economia, Joana utiliza ferramentas analíticas no dia a dia, mas não 
possui perfil técnico de desenvolvimento. Abaixo é possível conhecer mais detalhes sobre o perfil da Joana, suas dores, necessidades e como a solução a impacta.


<div align="center">
	<img src="/assets/persona-joana-descricao.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura 1 - Descrição da Persona 1. Fonte: Autoria própria, 2026.</em></p>
</div>

<div align="center">
	<img src="/assets/persona-joana-dores.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura 2 - Dores da Persona 1. Fonte: Autoria própria, 2026.</em></p>
</div>

<div align="center">
	<img src="/assets/persona-joana-necessidades-relacao.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura 3 - Necessidades e relação da Persona 1. Fonte: Autoria própria, 2026.</em></p>
</div>

### 2.1. User Stories da Persona Principal

&emsp;As user stories da Persona 1 foram estruturadas a partir das dores e necessidades mapeadas no perfil de Joana Amorim, seguindo o formato padrão: *"Como [perfil], eu quero [ação] para que [benefício]"*. Cada story representa uma necessidade funcional distinta, com critérios de aceite objetivos que permitem validação sem ambiguidade. As stories seguem o método **INVEST**: são **independentes** entre si, com escopo **negociável** em detalhes de implementação, **valiosas** por reduzir dependências operacionais do time de dados, **estimáveis** em termos de esforço, de **escopo reduzido** para entrega incremental, e **testáveis** por meio de critérios mensuráveis e verificáveis.


| **ID** | **User Story** | **Critérios de Aceite** |
|:------:|:---------------|:------------------------|
| US01 | Como analista de crédito, eu quero visualizar o estado atual da carteira assim que abro a plataforma, para que eu tenha contexto suficiente para decidir se preciso iniciar uma nova execução ou apenas consultar um resultado anterior, sem precisar navegar por múltiplas telas para encontrar essa informação. | - Ao abrir a plataforma, a tela inicial deve exibir indicadores da última execução, incluindo inadimplência física com sinalização visual de conformidade com o teto definido, clientes aprovados, limite médio ofertado e total de limite ofertado. <br>- O indicador de inadimplência deve apresentar explicitamente se o valor está abaixo ou acima do teto, com texto de apoio visível na própria tela. <br>- A tela deve oferecer acesso direto às três funcionalidades principais da plataforma: nova execução, cenários e resultados, por meio de cards com descrição e botão de ação individuais. <br>- Os cards de ação não devem competir visualmente entre si de forma a gerar ambiguidade sobre qual ação é a principal para o ciclo corrente. |
| US02 | Como analista de crédito, eu quero configurar os parâmetros de risco e as metas de produção do ciclo diretamente em um painel guiado, para que eu possa adaptar os critérios de cada rodada às diretrizes estratégicas do banco sem precisar acionar o time de Data Science para nenhum ajuste. | - O painel deve ser dividido em duas etapas sequenciais e identificadas: Parâmetros de Risco (Passo 1) e Metas de Produção (Passo 2), com indicação visual do passo atual no topo da tela. <br>- O Passo 1 deve permitir editar os tetos de inadimplência física, inadimplência financeira e o LGD sem que nenhuma linha de código seja modificada. <br>- O Passo 2 deve permitir definir o mínimo de clientes aprovados e o volume financeiro mínimo ofertado. <br>- Parâmetros que raramente mudam entre ciclos, como interchange, utilização e limite mínimo, devem estar disponíveis em seção colapsada e não expostos por padrão. <br>- O analista deve poder avançar, voltar e cancelar o fluxo em qualquer etapa sem perder as configurações já preenchidas. <br>- Ao acionar a execução no Passo 2, os limites gerados devem refletir exatamente as configurações inseridas nas duas etapas. |
| US03 | Como analista de crédito, eu quero acompanhar o progresso da execução do modelo em tempo real, para que eu saiba quando o resultado estará disponível e tenha visibilidade sobre o que está sendo calculado, sem precisar aguardar em incerteza. | - Durante a execução, a interface deve exibir uma barra de progresso com percentual concluído, descrição da etapa em andamento e tempo restante estimado. <br>- As etapas internas do processamento devem ser apresentadas em formato de checklist com no mínimo três itens, indicando visualmente quais foram concluídas e qual está em andamento. <br>- O analista deve ter a opção de cancelar a execução a qualquer momento por meio de botão visível na tela, retornando ao fluxo de configuração. <br>- A tela deve avançar automaticamente para o resultado ao término do processamento, sem necessidade de ação do analista. |
| US04 | Como analista de crédito, eu quero ver de forma imediata se o resultado da execução respeita os tetos de inadimplência que defini, com os valores reais da carteira otimizada comparados aos tetos configurados, para que eu possa validar o resultado com precisão e decidir se exporto ou ajusto os parâmetros e rodo novamente. | - O resultado deve apresentar um indicador visual de destaque que comunique de forma binária se a carteira otimizada está aprovada ou reprovada: aprovada quando ambos os tetos forem respeitados, reprovada quando qualquer um for violado. <br>- Os valores reais de inadimplência física e financeira da carteira otimizada devem ser exibidos explicitamente na tela, acompanhados dos respectivos tetos definidos pelo analista, permitindo que ela avalie a margem entre o resultado e o limite. <br>- Caso qualquer teto seja violado, o sistema deve sinalizar o desvio de forma visualmente distinta, identificando qual métrica foi violada e por quanto. <br>- O resultado deve também exibir os principais indicadores de produção da execução, incluindo total de clientes aprovados, volume total ofertado, rentabilidade esperada e limite médio ofertado. |
| US05 | Como analista de crédito, eu quero exportar os limites sugeridos em um arquivo padronizado com um único clique, para que eu possa enviar o resultado ao motor de crédito sem nenhum retrabalho manual ou mediação do time de Data Science. | - A tela de resultado deve disponibilizar os botões de exportação em CSV e Excel de forma visível, sem necessidade de navegar para outra tela. <br>- O arquivo exportado deve conter, para cada cliente aprovado: identificador anonimizado, limite sugerido em múltiplo de R$50, pd_produto e rentabilidade esperada. <br>- Nenhum valor de limite no arquivo pode violar as restrições de piso e teto configuradas pelo analista. <br>- A tela deve permitir salvar o resultado como cenário nomeado e acessar a comparação de cenários diretamente, sem retornar ao Dashboard. <br>- A tabela completa de limites sugeridos deve estar acessível por link secundário na mesma tela, sem ocupar espaço visual permanente. |

## 3. Lucas Ribeiro - Persona Auxiliar

&emsp;Lucas é Cientista de Dados no time de TI,, com foco em crédito no Banco Pan/BTG. Atua na modelagem e otimização de limites de cartão para maximizar a rentabilidade por cliente, considerando receita, perda esperada e restrições de negócio. Embora não utilize diretamente o frontend, seu trabalho fornece os modelos e insumos que sustentam a plataforma usada pelo time de políticas.

&emsp;Conforme mapeado junto aos parceiros de projeto, o principal desafio dessa personaseria o gargalo operacional gerado pela dependência do time de políticas em relação ao time de dados para simulações e ajustes de parâmetros, o que cria filas de chamados abertors e reduz o foco técnico em evolução de modelo. A solução proposta reduz essa intermediação ao dar autonomia para testes no lado de políticas, melhora a transparência dos resultados com parâmetros interpretáveis e acelera ciclos de validação por meio de execuções rápidas e comparativos estruturados com a política vigente.


<div align="center">
	<img src="/assets/persona-lucas.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura 4 - Foto da Persona 2. Fonte: Autoria própria, 2026.</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-descricao.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura 5 - Descrição da Persona 2. Fonte: Autoria própria, 2026.</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-dores.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura 6 - Dores da Persona 2. Fonte: Autoria própria, 2026.</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-necessidades.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura 7 - Necessidades da Persona 2. Fonte: Autoria própria, 2026.</em></p>
</div>

### 3.1. User Stories da Persona Auxiliar

| **ID** | **User Story** | **Critérios de Aceite** |
|:------:|:---------------|:------------------------|
| US05 | Como cientista de dados, eu quero que os parâmetros críticos do modelo sejam configuráveis pela interface sem necessidade de alteração do código-fonte, para que o time de políticas consiga ajustar os critérios de cada ciclo de forma completamente autônoma, eliminando a dependência de chamados ao time de dados para mudanças de parâmetro. | - Ao alterar qualquer parâmetro na interface, incluindo tetos de inadimplência, LGD, metas de produção e parâmetros avançados, e reexecutar o modelo, os limites gerados devem refletir a nova configuração sem que nenhuma linha da lógica central do modelo seja modificada. <br>- Os parâmetros de risco e metas de produção devem estar isolados da implementação do solver, de forma que alterações na interface não exijam conhecimento técnico de programação. <br>- Parâmetros avançados, como interchange, utilização e limite mínimo, devem estar disponíveis na interface em seção colapsada, acessíveis ao analista sem acionar o time de dados. <br>- A interface deve impedir a execução quando campos obrigatórios estiverem vazios, prevenindo erros no modelo causados por configurações incompletas. |
| US06 | Como cientista de dados, eu quero que o time de políticas consiga salvar cada execução como um cenário identificado e comparar ao menos dois cenários de forma autônoma, para que análises de trade-off entre produção e risco deixem de depender de requisições ao time de dados e passem a ser realizadas diretamente pelo analista. | - O sistema deve permitir salvar o resultado de cada execução como um cenário com nome e data de execução visíveis. <br>- A tela de cenários deve exibir para cada cenário salvo as métricas de clientes aprovados, inadimplência física e rentabilidade esperada, além do status da execução. <br>- O analista deve conseguir selecionar exatamente dois cenários por meio de checkboxes e acionar a comparação por botão de destaque fixo na tela. <br>- Cenários com erro de execução devem ser listados com indicação visual de indisponibilidade e não devem ser selecionáveis para comparação. <br>- A comparação deve ser acessível diretamente da tela de resultado, por meio do botão "Comparar cenários", sem necessidade de retornar ao Dashboard. |
| US07 | Como cientista de dados, eu quero que o modelo de otimização rode sob demanda e retorne resultados em tempo suficientemente curto, para que o time de políticas consiga testar múltiplas configurações de parâmetros em uma única sessão de trabalho sem depender de agendamento ou processamento em lote. | - Ao disparar uma execução pela interface, o modelo deve retornar o resultado otimizado em tempo que viabilize ao menos dois ciclos completos de configuração, execução e validação em uma única sessão de trabalho. <br>- O tempo de execução e o percentual de progresso devem ser comunicados ao analista em tempo real durante o processamento, com estimativa de tempo restante visível na tela. <br>- O sistema deve ser capaz de processar a base completa de clientes elegíveis da safra em execução dentro do tempo estimado exibido na interface. <br>- O analista deve poder cancelar uma execução em andamento e iniciar uma nova configuração imediatamente, sem necessidade de aguardar o término do processamento atual. |
## 4. Mapa da Jornada do Usuário

Para auxiliar no desenvolivmento da solução, desenvolvemos o mapa de jornada para representar a experiência da nossa persona de Analista de Crédito no BancoPAN. O mapa nos ajuda a visualizar o dia a dia da Joana Amorim, e compreender as necessidades e desafios ao longo de sua rotina.

<div align="center">
    <img src="/assets/ux-journeymap.jpg" alt="Mapa da Jornada do Usuárioe" style="width:400px;height:200px;">
 <p><em>Figura 8 - Mapa da Jornada do Usuário. Fonte: Autoria própria, 2026.</em></p>
</div>
</div>

A jornada do usuário exemplifica a transição de um fluxo de trabalho dependente para um modelo de autonomia estratégica, focando na eliminação de gargalos operacionais entre as equipes diferentes equipes. Através das cinco fases mapeadas, observa-se que a dor central reside na fricção técnica e na espera passiva, problemas solucionados pela introdução de uma ferramenta que permite a simulação de cenários sem a exigência de código. O desfecho da jornada demonstra que, ao priorizar a experiência do analista e a agilidade no acesso aos dados, o processo deixa de ser um ponto de frustração para se tornar um ciclo de segurança analítica, resultando em decisões de política de concessão mais rápidas, fundamentadas em evidências e alinhadas aos objetivos do negócio.

## 5. Conclusão

As personas mapeadas revelam uma dor central compartilhada, ou seja, a dependência entre o time de políticas e o time de dados torna o processo em certos momentos, lento e pouco escalável. A solução endereça esse gargalo ao dar autonomia operacional à Joana sem sobrecarregar o Lucas, alinhando as necessidades de ambos os perfis em torno de uma mesma plataforma.

## 6. Referências

### Metodologia de Personas

COOPER, Alan. The Inmates Are Running the Asylum: Why High-Tech Products Drive Us Crazy and How to Restore the Sanity. Indianapolis: Sams/Pearson Education, 1999.
