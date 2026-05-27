import React from 'react';
import Sidebar from './Sidebar';
import './Layout.css';

function Layout({ activeTab, setActiveTab, user, onLogout, children }) {
  // Map internal tab keys to clean user-facing titles
  const pageTitles = {
    inicio: 'Início',
    executar: 'Nova Execução',
    resultados: 'Resultados',
    cenarios: 'Comparar Cenários',
    ajustes: 'Visualização do Algoritmo',
  };

  return (
    <div className="panorama-layout">
      {/* Navigation Sidebar */}
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} user={user} onLogout={onLogout} />

      {/* Main Workspace Area */}
      <main className="panorama-workspace">
        {/* Upper Workspace Header */}
        <header className="workspace-header">
          <h2 className="workspace-title">{pageTitles[activeTab]}</h2>
          <div className="safra-badge">Safra M3</div>
        </header>

        {/* Dynamic Page Content */}
        <section className="workspace-content">
          {children}
        </section>
      </main>
    </div>
  );
}

export default Layout;
