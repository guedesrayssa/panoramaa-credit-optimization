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

"Coloque-se na pele de outra pessoa para entender quem ela é, o que faz e por que faz."

Personas são perfis fictícios baseados em dados reais, representando os usuários que irão interagir com o sistema criado.

É importante afirmar que as informações/dados que originaram a persona foram retirados do TAPI e das falas e informações compartilhadas conosco pelos parceiros em momentos de encontro como o Onboarding e Workshop.

## 2. Joana Amorim - Persona Principal

### **Joana Amorim**, 63 anos

&emsp;É Analista de Crédito no time de políticas de crédito do Banco Pan/BTG. Com formação em Economia, Joana utiliza ferramentas analíticas no dia a dia, mas não possui perfil técnico de desenvolvimento. Seu papel central na solução é receber as sugestões de limite geradas pelo modelo de otimização e decidir, com autonomia e embasamento, se as incorpora às políticas de concessão do banco.

&emsp;Suas principais dores decorrem da dependência estrutural do time de Data Science: qualquer simulação de cenário ou ajuste de parâmetro exige uma requisição técnica, gerando fila e atraso que comprometem a agilidade do time de políticas. Além disso, Joana enfrenta a ausência de um referencial comparativo estruturado entre os limites sugeridos pelo modelo e a política vigente do banco, o que dificulta o teste de sanidade e a tomada de decisão. Por fim, o equilíbrio entre metas de produção e controle de inadimplência — objetivos inversamente proporcionais — é feito de forma artesanal, sem uma ferramenta que identifique o ponto ótimo entre os dois e permita configurar metas com flexibilidade.

&emsp;A solução impacta diretamente Joana ao viabilizar a execução autônoma de testes de cenário, ao oferecer comparativos diretos entre o output do modelo e a política atual, e ao estruturar o processo de teste de sanidade antes de qualquer incorporação às políticas de concessão.

### 2.1. User Stories da Persona Principal


| **ID** | **User Story** | **Critérios de Aceite** | **Método INVEST** |
|:------:|:---------------|:------------------------|:------------------|
| US01 | Como analista de crédito, eu quero visualizar, para cada configuração de meta que eu definir, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga fazer o teste de sanidade dos resultados antes de acatar ou rejeitar a sugestão do modelo, sem precisar solicitar ao time de Data Science que rode a comparação por mim. | Após cada execução, o output deve apresentar lado a lado a inadimplência física e financeira da carteira otimizada versus a carteira atual. Se qualquer uma das duas métricas da carteira otimizada superar o benchmark da carteira atual, o sistema deve sinalizar visualmente o desvio. A comparação deve ser exibida sem necessidade de pós-processamento. | **I**: independente das demais stories. **N**: escopo de visualização negociável (ex: formato do comparativo). **V**: elimina dependência do Data Science para teste de sanidade. **E**: estimável — envolve output estruturado com flag visual. **S**: escopo restrito à camada de apresentação do resultado. **T**: verificável pela presença do comparativo e da sinalização de desvio. |
| US02 | Como analista de crédito, eu quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a pd_produto em um arquivo legível sem ferramentas de programação, para que eu consiga fazer a validação conceitual dos resultados diretamente — verificando se clientes com scores mais baixos recebem limites proporcionalmente menores e se nenhum limite viola os pisos e tetos de política — sem depender de mediação do time de Data Science. | O arquivo de output deve conter, para cada cliente aprovado: token, limite_sugerido (múltiplo de R$50, entre R$200 e o teto máximo configurado), rentabilidade_esperada e pd_produto. Nenhum valor de limite pode violar as restrições de piso e teto. O arquivo deve ser entregue em formato CSV ou Excel. | **I**: independente das demais stories. **N**: formato do arquivo (CSV vs. Excel) e colunas exibidas são negociáveis. **V**: permite validação conceitual autônoma pelo time de políticas. **E**: estimável — envolve geração de arquivo com campos e restrições definidos. **S**: escopo delimitado à geração e validação do arquivo de output. **T**: verificável pela conferência dos campos, formato e ausência de violações de piso/teto. |
| US03 | Como analista de crédito, eu quero ajustar, em um painel ou arquivo de configuração, as metas de produção (quantidade mínima de clientes aprovados e volume financeiro de limite ofertado), as metas de rentabilidade e os parâmetros de alavancagem por faixa de score interno, sem precisar acionar o time de Data Science para cada ajuste, para que eu possa adaptar os parâmetros da rodada às diretrizes estratégicas do banco a cada ciclo. | Ao alterar qualquer meta ou parâmetro de alavancagem no painel e acionar a geração de resultados, os limites sugeridos devem refletir as novas configurações sem que nenhuma linha de código seja modificada. O output deve indicar explicitamente se cada meta de produção e de rentabilidade foi atendida ou não. | **I**: independente das demais stories. **N**: interface do painel (formulário, arquivo de configuração, etc.) é negociável. **V**: concede autonomia operacional plena ao time de políticas. **E**: estimável — envolve camada de configuração desacoplada do código. **S**: escopo restrito à configuração de parâmetros e à leitura dos resultados. **T**: verificável ao confirmar que outputs mudam conforme configuração, sem alteração de código. |
| US04 | Como analista de crédito, eu quero salvar e comparar simultaneamente ao menos dois cenários de concessão com configurações de metas distintas — visualizando para cada um o volume aprovado, o limite médio ofertado, a inadimplência física e financeira projetadas e a rentabilidade agregada esperada — para que minha decisão sobre qual estratégia incorporar às políticas seja fundamentada em evidência e não em ajuste artesanal. | O sistema deve permitir salvar e exibir simultaneamente ao menos dois cenários, com métricas de produção (número de aprovados, volume total ofertado) e risco (inadimplência física e financeira) dispostas de forma comparável em uma mesma tabela exportável. Cada cenário deve indicar se as metas configuradas foram atendidas. | **I**: independente das demais stories, embora complemente a US03. **N**: número máximo de cenários simultâneos e formato de exportação são negociáveis. **V**: viabiliza decisão de política baseada em evidência comparativa. **E**: estimável — envolve persistência de cenários e camada de comparação. **S**: escopo delimitado à funcionalidade de salvar, comparar e exportar cenários. **T**: verificável pela exibição simultânea de ao menos dois cenários com todas as métricas requeridas. |

## 3. Lucas Ribeiro - Persona Auxiliar

&emsp;Lucas é Cientista de Dados no time de TI,, com foco em crédito no Banco Pan/BTG. Atua na modelagem e otimização de limites de cartão para maximizar a rentabilidade por cliente, considerando receita, perda esperada e restrições de negócio. Embora não utilize diretamente o frontend, seu trabalho fornece os modelos e insumos que sustentam a plataforma usada pelo time de políticas.

&emsp;Conforme mapeado junto aos parceiros de projeto, o principal desafio dessa personaseria o gargalo operacional gerado pela dependência do time de políticas em relação ao time de dados para simulações e ajustes de parâmetros, o que cria filas de chamados abertors e reduz o foco técnico em evolução de modelo. A solução proposta reduz essa intermediação ao dar autonomia para testes no lado de políticas, melhora a transparência dos resultados com parâmetros interpretáveis e acelera ciclos de validação por meio de execuções rápidas e comparativos estruturados com a política vigente.


<div align="center">
	<img src="/assets/persona-lucas.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-descricao.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-dores.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-necessidades.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

### 3.1. User Stories da Persona Auxiliar


| **ID** | **User Story** | **Critérios de Aceite** | **Método INVEST** |
|:------:|:---------------|:------------------------|:------------------|
| US05 | Como cientista de dados, eu quero que parâmetros críticos do modelo, como o multiplicador de capacidade de pagamento por faixa de score interno e o teto máximo de crédito sejam configuráveis fora do código-fonte, para que o time de políticas consiga ajustá-los de forma autônoma, sem abrir chamado para o time de dados. | Ao alterar o multiplicador de uma faixa de score interno em um arquivo de configuração ou painel e reexecutar o modelo, os limites gerados devem refletir a nova restrição sem que nenhuma linha da lógica central seja modificada. | **I**: independente das demais stories. **N**: o meio de configuração (arquivo ou painel) é negociável. **V**: reduz dependência operacional do time de dados. **E**: estimável — envolve externalização de parâmetros críticos. **S**: escopo restrito à configuração de parâmetros do modelo. **T**: verificável ao comparar a saída antes e depois da alteração de configuração. |
| US06 | Como cientista de dados, eu quero que o time de políticas simule de forma autônoma diferentes combinações de metas (quantidade mínima de clientes aprovados e volume financeiro ofertado) e compare a rentabilidade esperada de cada cenário, para que análises de trade-off entre produção e risco deixem de depender de requisições ao time de dados. | Ao variar as metas na interface, o modelo deve retornar, para cada cenário, a rentabilidade agregada esperada, a inadimplência física (média de PD) e a inadimplência financeira (média ponderada de PD pelo limite), permitindo comparação lado a lado de ao menos dois cenários. | **I**: independente das demais stories. **N**: a quantidade de cenários exibidos é negociável, desde que suporte pelo menos dois. **V**: elimina dependência técnica para análise de trade-off. **E**: estimável — envolve cálculo e comparação de múltiplos cenários. **S**: escopo restrito à simulação e comparação de cenários. **T**: verificável pela exibição lado a lado das métricas de pelo menos dois cenários. |
| US07 | Como cientista de dados, eu quero que o modelo de otimização possa rodar sob demanda e obter resultados em tempo reduzido, para que o time de políticas consiga testar diferentes configurações de parâmetros de forma autônoma e rápida. | Ao disparar uma execução pela interface, o modelo deve retornar os resultados otimizados em tempo suficientemente curto para viabilizar ao menos dois ciclos completos de teste em uma única sessão de trabalho. | **I**: independente das demais stories. **N**: o tempo exato de resposta é negociável, desde que suporte iteração rápida. **V**: aumenta a autonomia e velocidade de teste do time de políticas. **E**: estimável — envolve otimização de desempenho da execução. **S**: escopo restrito à performance de execução do modelo. **T**: verificável pelo tempo de resposta em uma sessão de testes com ao menos dois ciclos completos. |

## 4. Mapa da Jornada do Usuário



## 5. Conclusão

As personas mapeadas revelam uma dor central compartilhada, ou seja, a dependência entre o time de políticas e o time de dados torna o processo em certos momentos, lento e pouco escalável. A solução endereça esse gargalo ao dar autonomia operacional à Joana sem sobrecarregar o Lucas, alinhando as necessidades de ambos os perfis em torno de uma mesma plataforma.

## 6. Referências

### Metodologia de Personas

COOPER, Alan. The Inmates Are Running the Asylum: Why High-Tech Products Drive Us Crazy and How to Restore the Sanity. Indianapolis: Sams/Pearson Education, 1999.
