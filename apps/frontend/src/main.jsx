/**
 * @file Ponto de entrada da aplicação React (bootstrap do Vite).
 *
 * Responsável por:
 * - Localizar o nó raiz (#root) no HTML e criar a raiz React
 * - Montar o componente <App /> dentro de <StrictMode>
 * - Importar os estilos globais da aplicação
 */
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
