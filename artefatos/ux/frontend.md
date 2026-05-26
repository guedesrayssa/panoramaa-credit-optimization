# Protótipo do Front-End Implementado

O front-end da aplicação **PANorama** foi desenvolvido em **React** utilizando o bundler **Vite** para máxima performance no desenvolvimento e compilação de arquivos estáticos. A interface implementa o padrão estético do Banco Pan com componentes responsivos e gráficos integrados.

O código-fonte do front-end está localizado na pasta [apps/frontend/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend).

---

## Pré-requisitos

Antes de iniciar o projeto, certifique-se de ter instalado em sua máquina:
1. **Node.js** (versão 18.0.0 ou superior recomendada)
2. **npm** (gerenciador de pacotes nativo do Node)

---

##  Como Executar o Projeto

Siga os passos abaixo no terminal do seu sistema operacional (ou terminal integrado do VS Code):

### 1. Navegar até o diretório do front-end
Mude o seu diretório de trabalho atual para a pasta do front-end:
```bash
cd apps/frontend
```

### 2. Instalar as dependências
Baixe todos os pacotes necessários especificados no `package.json`:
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

### Painel de Visualização do Algoritmo (Balança de Decisão)
Foi criado um simulador interativo sob a aba **"Visualização"** na barra lateral, contendo sliders de PD, Propensão, Capacidade, Interchange e LGD. O simulador reflete em tempo real o impacto das variáveis na balança de decisão (Retorno vs. Perda) e no Pi Unitário esperado.

---

## Melhorias com Base em Feedback de Usabilidade
Com base nos feedbacks de usabilidade coletados:
1. **Dados parciais**: Inclusão de amostragem detalhada (30 clientes com ID, Nome, Renda, Score, Limite Atual/Sugerido e Status) em modal na visualização de resultados.
2. **Detalhes dos cenários**: Adicionado botão "Ver detalhes do cenário" nos cartões da lista de cenários para inspecionar parâmetros aplicados (taxas, limites e indicadores da carteira).
3. **Clareza no simulador do algoritmo**: As barras de decisão agora são horizontais (para fácil legibilidade direta), com unidades de medida explícitas e um texto descritivo do "Contexto de Uso".





