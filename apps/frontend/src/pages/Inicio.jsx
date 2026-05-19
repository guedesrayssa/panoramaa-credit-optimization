import React from 'react';
import './Inicio.css';

function Inicio({ setActiveTab }) {
  // Mock data for the last run KPIs
  const kpis = [
    {
      id: 1,
      title: 'Inadimplência Física',
      value: '3,42%',
      teto: 'Teto: 8,00%',
      status: 'success', // below teto
      statusText: 'Dentro do limite',
    },
    {
      id: 2,
      title: 'Clientes Aprovados',
      value: '47.832',
      teto: 'Total elegíveis: 52.000',
      status: 'info',
      statusText: '91,9% de aprovação',
    },
    {
      id: 3,
      title: 'Limite Médio Ofertado',
      value: 'R$ 3.420,00',
      teto: 'Piso: R$ 200,00',
      status: 'neutral',
      statusText: 'Alinhado à política',
    },
    {
      id: 4,
      title: 'Total Limite Ofertado',
      value: 'R$ 163,58 M',
      teto: 'Retorno esperado: R$ 3,15 M',
      status: 'highlight',
      statusText: 'ROI estimado 188%',
    },
  ];

  const quickActions = [
    {
      id: 'executar',
      title: 'Nova Execução',
      description: 'Configure os limites de risco, metas de produção da carteira e execute o algoritmo Simplex tabular sob demanda.',
      buttonText: 'Configurar e Rodar',
      icon: (
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
        </svg>
      ),
    },
    {
      id: 'resultados',
      title: 'Ver Resultados',
      description: 'Analise os limites de crédito sugeridos para os clientes, verifique a conformidade de risco e exporte a base.',
      buttonText: 'Visualizar Relatórios',
      icon: (
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
          <polyline points="14 2 14 8 20 8" />
          <line x1="16" y1="13" x2="8" y2="13" />
          <line x1="16" y1="17" x2="8" y2="17" />
          <polyline points="10 9 9 9 8 9" />
        </svg>
      ),
    },
    {
      id: 'cenarios',
      title: 'Comparar Cenários',
      description: 'Coloque dois cenários de concessão lado a lado para analisar trade-offs entre volume de produção, risco e rentabilidade.',
      buttonText: 'Acessar Cenários',
      icon: (
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
          <circle cx="9" cy="7" r="4" />
          <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
          <path d="M16 3.13a4 4 0 0 1 0 7.75" />
        </svg>
      ),
    },
  ];

  return (
    <div className="dashboard-view">
      {/* Overview Banner */}
      <section className="dashboard-hero">
        <div className="hero-text">
          <h3>Olá, Joana!</h3>
          <p>Esta é a visão geral da última rodada de otimização executada para a carteira de crédito.</p>
        </div>
      </section>

      {/* KPI Section */}
      <section className="kpi-grid">
        {kpis.map((kpi) => (
          <div key={kpi.id} className="kpi-card">
            <span className="kpi-title">{kpi.title}</span>
            <div className="kpi-value-wrapper">
              <span className="kpi-value">{kpi.value}</span>
              {kpi.status === 'success' && (
                <span className="status-indicator success">
                  <span className="dot"></span> {kpi.statusText}
                </span>
              )}
              {kpi.status === 'info' && (
                <span className="status-indicator info">
                  {kpi.statusText}
                </span>
              )}
              {kpi.status === 'highlight' && (
                <span className="status-indicator highlight">
                  {kpi.statusText}
                </span>
              )}
            </div>
            <span className="kpi-meta">{kpi.teto}</span>
          </div>
        ))}
      </section>

      {/* Action Section */}
      <h4 className="section-title">Acesso Rápido</h4>
      <section className="actions-grid">
        {quickActions.map((action) => (
          <div key={action.id} className="action-card">
            <div className="action-header">
              <div className="action-icon-wrapper">{action.icon}</div>
              <h5 className="action-title">{action.title}</h5>
            </div>
            <p className="action-description">{action.description}</p>
            <button
              type="button"
              className="action-button"
              onClick={() => setActiveTab(action.id)}
            >
              {action.buttonText}
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="arrow-icon">
                <line x1="5" y1="12" x2="19" y2="12" />
                <polyline points="12 5 19 12 12 19" />
              </svg>
            </button>
          </div>
        ))}
      </section>
    </div>
  );
}

export default Inicio;
