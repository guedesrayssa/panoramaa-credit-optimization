# Protótipo do Front-End Implementado

<div align="center">
    <img src="../../assets/Thumbnail2.png" alt="Capa do Protótipo PANorama" style="max-width:700px;height:auto;border-radius:12px;box-shadow: 0 4px 16px rgba(0,0,0,0.08);">
</div>

<br>

O front-end da aplicação PANorama foi desenvolvido em React utilizando o bundler Vite para máxima performance no desenvolvimento e compilação de arquivos estáticos. A interface implementa o padrão estético do Banco Pan com componentes responsivos e gráficos integrados.

O código-fonte do front-end está localizado na pasta [apps/frontend/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend).

---

## Sumário
1. [Pré-requisitos](#pré-requisitos)
2. [Como Executar o Projeto](#como-executar-o-projeto)
3. [Atualizações da Interface](#atualizações-da-interface)
4. [Ajustes Realizados](#ajustes-realizados)
5. [Melhorias com Base em Feedback de Usabilidade](#melhorias-com-base-em-feedback-de-usabilidade)
6. [Micro-animações e Interatividade com p5.js](#micro-animações-e-interatividade-com-p5js)

---

## Pré-requisitos

Antes de iniciar o projeto, certifique-se de ter instalado em sua máquina:
1. Node.js (versão 18.0.0 ou superior recomendada)
2. npm (gerenciador de pacotes nativo do Node)

---

## Como Executar o Projeto

Siga os passos abaixo no terminal do seu sistema operacional (ou terminal integrado do VS Code):

### 1. Navegar até o diretório do front-end
Mude o seu diretório de trabalho atual para a pasta do front-end:
```bash
cd apps/frontend
```

### 2. Instalar as dependências
Baixe todos os pacotes necessários especificados no package.json:
```bash
npm install
```

### 3. Iniciar o servidor de desenvolvimento
Execute a aplicação localmente com suporte a Hot Module Replacement (HMR):
```bash
npm run dev
```
* **Acesso local:** Por padrão, a aplicação estará disponível no endereço [http://localhost:5173](http://localhost:5173).

### 4. Compilar para Produção (Build)
Para compilar o código em arquivos HTML, CSS e JS otimizados e minificados para ambiente de produção:
```bash
npm run build
```
* Os arquivos compilados prontos para distribuição serão salvos no diretório autogerado `apps/frontend/dist/`.

### 5. Pré-visualizar a Build de Produção
Para testar localmente os arquivos compilados de produção:
```bash
npm run preview
```

---

## Atualizações da Interface

### Tabela Completa de Resultados (Modal)
Foi adicionado um modal de visualização contendo uma tabela interativa demonstrativa com 30 clientes da carteira e suas respectivas informações (ID, Nome do Cliente, Renda Mensal, Score, Limite Atual, Limite Sugerido e Status), permitindo a conferência individual na tela de Resultados.

> [!TIP]
> **[PLACEHOLDER IMAGEM: TABELA DETALHADA DE RESULTADOS (MODAL)]**
> *Substitua o link abaixo pela captura de tela da tabela interativa contendo dados parciais no modal da tela de Resultados:*
> ![Tabela de Resultados no Modal](../../assets/placeholders/resultados_tabela_modal.png)

### Painel de Visualização do Algoritmo (Balança de Decisão)
Foi criado um simulador interativo sob a aba "Visualização" na barra lateral, contendo sliders de PD, Propensão, Capacidade, Interchange e LGD. O simulador reflete em tempo real o impacto das variáveis na balança de decisão (Retorno vs. Perda) e no Pi Unitário esperado.

> [!TIP]
> **[PLACEHOLDER IMAGEM: SIMULADOR DA BALANÇA DE DECISÃO]**
> *Substitua o link abaixo pela captura de tela do simulador de balança de decisão:*
> ![Simulador da Balança de Decisão](../../assets/placeholders/visualizacao_screen.png)

### Tela de Login e Cadastro (Autenticação de Múltiplos Usuários)
Foi implementado o fluxo de controle de sessões e autenticação. Caso o usuário não esteja logado, ele é retido nas novas telas de Login ou de Criar Conta, que carregam as ilustrações (Lucas e Joana) desenvolvidas no Figma. Ao entrar, a barra lateral do painel exibe as iniciais, nome e oferece a opção de "Sair da conta" (Logout) de forma dinâmica, permitindo ao backend segmentar e rodar o algoritmo para diferentes usuários de forma independente.

Abaixo está o mapeamento visual do novo fluxo de autenticação concebido no Figma e implementado no frontend React:

<div align="center">
    <img src="../../assets/fluxo_login_signup.png" alt="Fluxo de Login e Cadastro - Figma" style="max-width:85%;height:auto;border-radius:12px;box-shadow: 0 4px 16px rgba(0,0,0,0.1);">
    <br>
    <sub>Figura 1: Arquitetura do fluxo de navegação e transições de tela. Fonte: Autoria própria (2026).</sub>
</div>

> [!TIP]
> **[PLACEHOLDER IMAGEM: DETALHES DO NOVO FLUXO DE LOGIN/CADASTRO]**
> *Substitua o link abaixo pela captura de tela do fluxo completo de login e cadastro implementado no navegador:*
> ![Fluxo de Login e Cadastro no Navegador](../../assets/placeholders/auth_flow_screen.png)

---

## Ajustes Realizados

### 1. Renomeação e Semântica da Tela Iniciar
* **Ajuste:** A tela foi renomeada formalmente para "Início" (tanto no menu lateral quanto na barra de títulos). Ela serve como sumário executivo da última rodada ativa de otimização de crédito.
* **Resultado:** Facilitação no reconhecimento imediato da tela de entrada da plataforma.

### 2. Esclarecimento do Momento de Ajuste do Algoritmo
* **Motivação:** Havia ambiguidade sobre se a tela de ajustes ocorria antes de simular um cenário ou após uma comparação.
* **Ajuste:** A tela foi renomeada para "Visualização" no menu e sua função foi documentada como um Simulador Interativo Isolado. O analista de crédito e o cientista de dados usam esta ferramenta de forma consultiva e dinâmica para simular cenários de sensibilidade antes de decidirem os parâmetros definitivos que imputarão na tela "Executar".
* **Resultado:** O usuário compreende que a tela de ajustes serve para calibragem teórica rápida de regras de negócio, desvinculada de processamentos síncronos e pesados do solver.

---

## Melhorias com Base em Feedback de Usabilidade

Com base nos feedbacks de usabilidade coletados:
1. **Dados parciais**: Inclusão de amostragem detalhada (30 clientes com ID, Nome, Renda, Score, Limite Atual/Sugerido e Status) em modal na visualização de resultados.
2. **Detalhes dos cenários**: Adicionado botão "Ver detalhes do cenário" nos cartões da lista de cenários para inspecionar parâmetros aplicados (taxas, limites e indicadores da carteira).

> [!TIP]
> **[PLACEHOLDER IMAGEM: DETALHES DO CENÁRIO SALVO (MODAL)]**
> *Substitua o link abaixo pela captura de tela do modal que exibe as premissas matemáticas detalhadas do cenário selecionado na tela de Cenários:*
> ![Modal de Detalhes do Cenário](../../assets/placeholders/cenario_detalhes_modal.png)

3. **Clareza no simulador do algoritmo**: As barras de decisão agora são horizontais (para fácil legibilidade direta), com unidades de medida explícitas e um texto descritivo do "Contexto de Uso".

---

## Micro-animações e Interatividade com p5.js

Com o objetivo de enriquecer a experiência do usuário na transição e processamento de informações complexas do algoritmo, foram implementadas micro-animações personalizadas no front-end utilizando a biblioteca **p5.js** (integrada de forma reativa ao ciclo de vida do React). 

### Concepção no Figma (Design-First)
> [!IMPORTANT]
> É fundamental destacar que **estas implementações visuais e comportamentais foram concebidas e especificadas inicialmente no Figma**. O fluxo de processamento de dados e a necessidade de microinterações para reter e orientar a atenção da usuária durante o carregamento do solver linear foram simulados no protótipo de alta fidelidade antes de serem transpostos para o código. Isso garantiu o alinhamento estético com o Design System do Banco Pan e a perfeita usabilidade (Heurística #1 - Visibilidade do status do sistema).

### Demonstração Prática
Abaixo é apresentada a gravação de tela com foco dinâmico que ilustra a micro-animação da moeda em rotação tridimensional simulada e as partículas de capital flutuantes (moedas de ouro e cédulas verdes) subindo durante a fase de execução do solver:

<div align="center">
    <img src="../../assets/fluxo_gravado.gif" alt="Demonstração do Fluxo de Execução com Animação p5.js" style="max-width:600px;height:auto;border-radius:8px;box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
    <br>
    <sub>Figura 2: Execução do solver com animação em p5.js baseada no Figma. Fonte: Autoria própria (2026).</sub>
</div>

Abaixo está a estrutura essencial da lógica de renderização utilizada em [Executar.jsx](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/pages/Executar.jsx):

```javascript
  useEffect(() => {
    if (!isLoading || !window.p5) return;

    const sketch = (p) => {
      // setup: inicializa o canvas e as partículas de capital
      p.setup = () => {
        p.createCanvas(100, 100);
        p.angleMode(p.DEGREES);
        // ... (inicialização da lista de partículas)
      };

      // draw: loop de renderização executado a cada frame
      p.draw = () => {
        p.clear();

        // 1. Movimentação física das partículas de dinheiro (ondas senoidais de subida)
        for (let part of particles) {
          p.fill(part.isGold ? p.color(255, 215, 0) : p.color(16, 185, 129));
          p.ellipse(part.x, part.y, part.size, part.size);
          part.y -= part.speed; // subida contínua
          part.x += p.sin(p.frameCount * 2 + part.y * 3) * 0.4; // desvio senoidal
        }

        // 2. Simulação tridimensional da moeda central em rotação
        p.translate(50, 50);
        let coinWidth = 36 * p.cos(angle); // variação da largura horizontal em função do cosseno
        p.ellipse(0, 0, coinWidth, 36);

        angle += 3.5; // incrementa o ângulo de rotação
      };
    };

    // Instancia o canvas e executa o sketch na div correspondente
    const myP5 = new window.p5(sketch, 'p5-canvas-container');

    // Descarte do canvas ao desmontar para evitar vazamento de memória (leak)
    return () => {
      myP5.remove();
    };
  }, [isLoading]);
```

### Explicação dos Efeitos Visuais
* **Física das Partículas:** As partículas de capital sobem na tela aplicando um fator negativo ao eixo `y` (`part.y -= part.speed`). O movimento de flutuação ondulado e orgânico é gerado aplicando a função trigonométrica `sin()` ao eixo horizontal `x` baseada no número de quadros do sistema.
* **Rotação 3D Simulada:** A moeda central rotaciona simulando 3D em um plano bidimensional simples. Isso ocorre variando a largura horizontal (`coinWidth`) da elipse pelo cosseno do ângulo (`p.cos(angle)`). À medida que o ângulo aumenta, a elipse se achata e expande horizontalmente, criando a ilusão ótica de um giro completo.

Esta integração do p5.js confere alta fluidez e leveza na renderização, mantendo a fidelidade das micro-animações concebidas no Figma sem comprometer o desempenho geral da aplicação.
