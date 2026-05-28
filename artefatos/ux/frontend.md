# Protótipo do Front-End Implementado

O front-end da aplicação **PANorama Credit Optimizer** foi desenvolvido em **React** utilizando o bundler **Vite** para máxima performance no desenvolvimento e compilação de arquivos estáticos. A interface implementa o padrão estético do Banco Pan com componentes responsivos e gráficos integrados.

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

## 📂 Estrutura de Pastas de Desenvolvimento

A estrutura interna de desenvolvimento segue a organização padrão de mercado de React:

* [src/components/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/components): Componentes reutilizáveis globais da interface (ex: [Sidebar.jsx](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/components/Sidebar.jsx), [Layout.jsx](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/components/Layout.jsx)).
* [src/pages/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/pages): Componentes que representam as páginas principais da aplicação (ex: [Inicio.jsx](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/pages/Inicio.jsx), [Executar.jsx](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/pages/Executar.jsx), [Resultados.jsx](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/pages/Resultados.jsx)).
* [src/assets/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/assets): Imagens, logos e recursos estáticos do projeto.
* [src/hooks/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/hooks): Custom hooks utilitários de estado e ciclo de vida.
* [src/services/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/services): Lógica de chamadas de API e integração com o backend.
* [src/utils/](file:///c:/Users/Inteli/Documents/G05/g05/apps/frontend/src/utils): Funções utilitárias e formatadores.