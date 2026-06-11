import Divider from '../components/Divider';
import './Inicio.css';

function Inicio({ setActiveTab, user }) {
  const displayName = user?.nome || user?.name || 'Joana Amorim';
  const firstName = displayName.split(' ')[0];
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

  return (
    <div className="dashboard-view">
      {/* Overview Banner */}
      <section className="dashboard-hero">
        <div className="hero-text">
          <h3>Olá, {firstName}!</h3>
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

      <Divider />

      {/* Action Section */}
      <h4 className="section-title">Acesso Rápido</h4>
      <section className="promo-cards-grid">
        {/* Nova Execução Card */}
        <div className="promo-card">
          <div className="promo-card-content">
            <h5 className="promo-card-title">Nova Execução</h5>
            <p className="promo-card-description">Configure parâmetros e execute o modelo de otimização linear</p>
            <button
              type="button"
              className="promo-card-button"
              onClick={() => setActiveTab('executar')}
            >
              Ver Execução
            </button>
          </div>
          <div className="promo-card-image-wrapper">
            <img src="/bank.png" alt="Nova Execução" className="promo-card-image" />
          </div>
        </div>

        {/* Comparar Cenários Card */}
        <div className="promo-card">
          <div className="promo-card-content">
            <h5 className="promo-card-title">Comparar Cenários</h5>
            <p className="promo-card-description">Salve e compare múltiplos cenários de concessão lado a lado</p>
            <button
              type="button"
              className="promo-card-button"
              onClick={() => setActiveTab('cenarios')}
            >
              Ver Cenário
            </button>
          </div>
          <div className="promo-card-image-wrapper">
            <img src="/charts.png" alt="Comparar Cenários" className="promo-card-image" />
          </div>
        </div>

        {/* Resultados Card */}
        <div className="promo-card">
          <div className="promo-card-content">
            <h5 className="promo-card-title">Resultados</h5>
            <p className="promo-card-description">Revise e exporte os limites sugeridos da última execução</p>
            <button
              type="button"
              className="promo-card-button"
              onClick={() => setActiveTab('resultados')}
            >
              Ver Resultados
            </button>
          </div>
          <div className="promo-card-image-wrapper">
            <img src="/shield.png" alt="Resultados" className="promo-card-image" />
          </div>
        </div>
      </section>
    </div>
  );
}

export default Inicio;
