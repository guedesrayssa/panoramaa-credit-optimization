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
## 2. Matriz de Riscos

### 2.1 Introdução
A Matriz de Riscos desempenha um papel central na elaboração de projetos e soluções, ao possibilitar a identificação das principais ameaças e oportunidades associadas ao desenvolvimento. A partir desse mapeamento, torna-se viável analisar cenários e definir ações estratégicas para mitigar riscos ou potencializar oportunidades. Além disso, essa ferramenta contribui para que os stakeholders avaliem de forma mais precisa o nível de risco envolvido no projeto.

No projeto de otimização de limites do Banco Pan, a Matriz de Riscos é essencial na construção da solução, a partir da identificação das principais ameaças e oportunidades envolvendo o modelo de Pesquisa Operacional . Essa identificação leva à análise de ações a serem tomadas pelo time de Data Science para mitigar vulnerabilidades técnicas, como a inviabilidade matemática ou ofertas inadequadas de crédito, ao mesmo tempo que auxilia os principais stakeholders a mensurarem os impactos financeiros e operacionais do desenvolvimento

| # | Risco | Descrição | Causa provável | Impacto | Probabilidade | Posição na Matriz | Justificativa |
|---|------|-----------|----------------|---------|---------------|-------------------|---------------|
| R01 | Explosão de Complexidade de Infraestrutura em Nuvem (Cloud) | Custos operacionais exorbitantes e lentidão sistêmica. | A exigência de modelar as variáveis obriga o uso de sistemas computacionalmente robustos, que se caso não otimizados, pode gerar esse descontrole de cloud. | Médio | 50% | Quadrante de Alerta (Médio / Alto) | Retarda o processamento síncrono da concessão de crédito e exige a contratação massiva de servidores que o Banco Pan já tem implementados, elevando drasticamente o custo do projeto. |
| R02 | Limites Muito Baixos para Bons Cliente| Concessão de limites excessivamente baixos para bons clientes de forma automatizada e falha. | O algoritmopode sacrificar os limites de clientes fiéis e seguros apenas para criar "folga" na média de risco global da carteira, permitindo alocar os mais arriscados sem estourar as travas ou simplesmente por um erro na avaliação | Alto | 50% | Quadrante de Alerta (Médio / Alto) | Limites baixos destroem a atratividade comercial. Bons pagadores migrarão seus gastos para a concorrência, o que evapora a receita fundamental de tarifas (interchange). |
| R03 | Modelagem simples Demais para o Mundo Real | As simplificações descolam o modelo da realidade. |Como o sistema só usa fórmulas simples, ele erra ao achar que o risco de calote cresce sempre no mesmo ritmo, não importa se o limite oferecido é muito baixo ou muito alto. | Médio | 50% | Quadrante de Alerta (Médio / Alto) | Essa simplificação matemática pode prejudicar severamente a interpretação econômica por parte das áreas de Cobrança e Risco, que operam com realidades não-lineares. |
| R04 | Risco de Discriminação nas Decisões do Sistema | O modelo incorrer em vieses discriminatórios. | Uso inadequado de variáveis cruzadas (como faixa etária ou geolocalização) disponíveis na base. | Alto | 30% | Quadrante de Alerta (Baixa / médio) | O modelo poderia restringir sistematicamente perfis demográficos, gerando multas por desrespeito a normativas do Bacen, denúncias baseadas na LGPD e prejuízos ao rating ESG do Banco Pan. |
| R05 | Falhas Críticas de Cibersegurança em Ambiente Acadêmico/Dev | Vazamento de dados dos clientes (LGPD). | Alocação acidental de datasets sigilosos do parceiro (mesmo anonimizados parcialmente) em servidores ou repositórios públicos como o GitLab. | Alto | 10% | Quadrante de Alerta (Baixa / Alto) | Acarretaria a violação do termo de confidencialidade, quebra das políticas de governança do BTG/Pan e eventuais incidentes legais. |
| R06 | Limites muito baixos para bons clientes (Frustração do usuário) | Concessão de limites insuficientes para clientes de baixo risco. | Necessidade de compensar clientes mais arriscados para manter a média de risco da carteira sob controle. | Médio | 30% | Quadrante de Alerta (Baixa / Médio) | Frustra bons clientes, reduz o uso do cartão e incentiva a migração para concorrentes, afetando receita. |
| R07 | Sistema travar sem encontrar solução viável | O modelo não consegue gerar uma sugestão de limite. | Restrições de negócio excessivamente rígidas que inviabilizam soluções factíveis no problema de otimização. | Médio | Média | Quadrante de Atenção (Média / Médio) | Gera atrasos operacionais na liberação de crédito até intervenção manual da equipe. |
| R08 | Dificuldade de integração com sistemas do banco | Complexidade para implementar o modelo no ambiente produtivo. | Incompatibilidades técnicas entre o código desenvolvido e a infraestrutura/esteira de crédito do banco. | Médio | Baixa | Quadrante Moderado (Baixa / Médio) | Pode atrasar a entrega e exigir retrabalho da equipe de TI para integração. |
| R09 | Falhas na comunicação entre equipes | Desalinhamento no uso e interpretação do modelo. | Diferenças de entendimento entre áreas técnicas (dados) e áreas de negócio (crédito). | Baixo | Média | Quadrante Baixo (Média / Baixo) | Gera retrabalho, necessidade de alinhamentos frequentes e pequenas ineficiências operacionais. |
| R10 | Resistência dos funcionários ao uso do sistema | Baixa adoção da solução proposta. | Falta de explicabilidade do modelo e desconfiança dos analistas de crédito. | Baixo | Média | Quadrante Baixo (Média / Baixo) | Reduz a eficiência da solução, pois decisões podem ignorar o output do modelo. |
| R11 | Alertas excessivos por cruzamento de dados | Aumento de revisões manuais desnecessárias. | Regras muito conservadoras ao cruzar múltiplas variáveis do cliente (idade, renda, comportamento). | Baixo | Alta | Quadrante de Atenção (Alta / Baixo) | Eleva a carga operacional da equipe sem gerar ganhos proporcionais em mitigação de risco. |
| R12 | Função objetivo desalinhada ao negócio | Otimização baseada em métricas irrelevantes para o banco. | Definição incorreta da função objetivo no modelo matemático. | Muito Alto | 30% | Quadrante de Atenção Maior (Média / Alto) | Pode levar a decisões sistematicamente equivocadas, comprometendo a rentabilidade da carteira. |