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
| US01 | Como analista de crédito, eu quero visualizar, para cada configuração de meta que eu definir, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga fazer o teste de sanidade dos resultados antes de acatar ou rejeitar a sugestão do modelo, sem precisar solicitar ao time de Data Science que rode a comparação por mim. | - Após cada execução, o output deve apresentar lado a lado a inadimplência física e financeira da carteira otimizada versus a carteira atual. <br>- Se qualquer uma das duas métricas da carteira otimizada superar o benchmark da carteira atual, o sistema deve sinalizar visualmente o desvio. <br>- A comparação deve ser exibida sem necessidade de pós-processamento. |
| US02 | Como analista de crédito, eu quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a pd_produto em um arquivo legível sem ferramentas de programação, para que eu consiga fazer a validação conceitual dos resultados diretamente, verificando se clientes com scores mais baixos recebem limites proporcionalmente menores e se nenhum limite viola os pisos e tetos de política, sem depender de mediação do time de Data Science. | - O arquivo de output deve conter, para cada cliente aprovado: token, limite_sugerido (múltiplo de R$50, entre R$200 e o teto máximo configurado), rentabilidade_esperada e pd_produto. <br>- Nenhum valor de limite pode violar as restrições de piso e teto. <br>- O arquivo deve ser entregue em formato CSV ou Excel. |
| US03 | Como analista de crédito, eu quero ajustar, em um painel ou arquivo de configuração, as metas de produção (quantidade mínima de clientes aprovados e volume financeiro de limite ofertado), as metas de rentabilidade e os parâmetros de alavancagem por faixa de score interno, sem precisar acionar o time de Data Science para cada ajuste, para que eu possa adaptar os parâmetros da rodada às diretrizes estratégicas do banco a cada ciclo. | - Ao alterar qualquer meta ou parâmetro de alavancagem no painel e acionar a geração de resultados, os limites sugeridos devem refletir as novas configurações sem que nenhuma linha de código seja modificada. <br>- O output deve indicar explicitamente se cada meta de produção e de rentabilidade foi atendida ou não. |
| US04 | Como analista de crédito, eu quero salvar e comparar simultaneamente ao menos dois cenários de concessão com configurações de metas distintas, visualizando para cada um o volume aprovado, o limite médio ofertado, a inadimplência física e financeira projetadas e a rentabilidade agregada esperada, para que minha decisão sobre qual estratégia incorporar às políticas seja fundamentada em evidência e não em ajuste artesanal. | - O sistema deve permitir salvar e exibir simultaneamente ao menos dois cenários. <br>- As métricas de produção (número de aprovados, volume total ofertado) e risco (inadimplência física e financeira) devem estar dispostas de forma comparável em uma mesma tabela exportável. <br>- Cada cenário deve indicar se as metas configuradas foram atendidas. |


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
| US05 | Como cientista de dados, eu quero que parâmetros críticos do modelo, como o multiplicador de capacidade de pagamento por faixa de score interno e o teto máximo de crédito sejam configuráveis fora do código-fonte, para que o time de políticas consiga ajustá-los de forma autônoma, sem abrir chamado para o time de dados. | Ao alterar o multiplicador de uma faixa de score interno em um arquivo de configuração ou painel e reexecutar o modelo, os limites gerados devem refletir a nova restrição sem que nenhuma linha da lógica central seja modificada. |
| US06 | Como cientista de dados, eu quero que o time de políticas simule de forma autônoma diferentes combinações de metas (quantidade mínima de clientes aprovados e volume financeiro ofertado) e compare a rentabilidade esperada de cada cenário, para que análises de trade-off entre produção e risco deixem de depender de requisições ao time de dados. | Ao variar as metas na interface, o modelo deve retornar, para cada cenário, a rentabilidade agregada esperada, a inadimplência física (média de PD) e a inadimplência financeira (média ponderada de PD pelo limite), permitindo comparação lado a lado de ao menos dois cenários. |
| US07 | Como cientista de dados, eu quero que o modelo de otimização possa rodar sob demanda e obter resultados em tempo reduzido, para que o time de políticas consiga testar diferentes configurações de parâmetros de forma autônoma e rápida. | Ao disparar uma execução pela interface, o modelo deve retornar os resultados otimizados em tempo suficientemente curto para viabilizar ao menos dois ciclos completos de teste em uma única sessão de trabalho. |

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
