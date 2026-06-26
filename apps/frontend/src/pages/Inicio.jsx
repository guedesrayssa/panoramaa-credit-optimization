/**
 * @file Página inicial (dashboard) com a visão geral da última otimização.
 *
 * Responsável por:
 * - Buscar os dados do dashboard da execução mais recente
 * - Calcular e exibir KPIs da carteira (inadimplência, aprovados, limites, ROI)
 * - Oferecer cartões de acesso rápido às demais áreas do app
 */
import { useEffect, useState } from 'react';
import { api } from '../services/api';
import Divider from '../components/Divider';
import './Inicio.css';

/**
 * Página inicial com KPIs e atalhos de navegação.
 *
 * Carrega os dados do dashboard ao montar e deriva os indicadores exibidos.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {(tab: string) => void} props.setActiveTab - Callback para navegar a outra aba.
 * @param {Object} [props.user] - Usuário autenticado (usado para a saudação).
 * @returns {JSX.Element} O dashboard renderizado.
 */
function Inicio({ setActiveTab, user }) {
  const displayName = user?.nome || user?.name || 'Usuário';
  const firstName = displayName.split(' ')[0];
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/dashboard/latest')
      .then(setDashboard)
      .catch(() => setDashboard(null))
      .finally(() => setLoading(false));
  }, []);

  /**
   * Formata um número com vírgula decimal (padrão pt-BR).
   *
   * @param {number|null} val - Valor a formatar.
   * @param {number} [decimals=2] - Casas decimais.
   * @returns {string} Valor formatado, ou '—' se nulo.
   */
  const fmt = (val, decimals = 2) =>
    val != null ? Number(val).toFixed(decimals).replace('.', ',') : '—';

  /**
   * Formata um valor monetário em reais, abreviando milhões com sufixo " M".
   *
   * @param {number|null} val - Valor em reais.
   * @returns {string} Valor formatado em BRL, ou '—' se nulo.
   */
  const fmtBRL = (val) => {
    if (val == null) return '—';
    const n = Number(val);
    if (n >= 1_000_000) return `R$ ${(n / 1_000_000).toFixed(2).replace('.', ',')} M`;
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(n);
  };

  const pdPct = dashboard?.pd_media_carteira != null
    ? Number(dashboard.pd_media_carteira) * 100
    : null;

  const roi = dashboard?.exposicao_total && dashboard?.lucro_total_realizado
    ? (Number(dashboard.lucro_total_realizado) / Number(dashboard.exposicao_total)) * 100
    : null;

  const kpis = dashboard ? [
    {
      id: 1,
      title: 'Inadimplência Física',
      value: pdPct != null ? `${fmt(pdPct)}%` : '—',
      teto: 'Teto: 8,00%',
      status: pdPct != null && pdPct < 8 ? 'success' : 'neutral',
      statusText: pdPct != null && pdPct < 8 ? 'Dentro do limite' : '—',
    },
    {
      id: 2,
      title: 'Clientes Aprovados',
      value: (dashboard.total_aprovados ?? 0).toLocaleString('pt-BR'),
      teto: `Total elegíveis: ${(dashboard.total_clientes ?? 0).toLocaleString('pt-BR')}`,
      status: 'info',
      statusText: dashboard.taxa_aprovacao_pct != null
        ? `${fmt(Number(dashboard.taxa_aprovacao_pct))}% de aprovação`
        : '—',
    },
    {
      id: 3,
      title: 'Limite Médio Ofertado',
      value: fmtBRL(dashboard.limite_medio),
      teto: 'Piso: R$ 200,00',
      status: 'neutral',
      statusText: 'Alinhado à política',
    },
    {
      id: 4,
      title: 'Total Limite Ofertado',
      value: fmtBRL(dashboard.exposicao_total),
      teto: `Retorno esperado: ${fmtBRL(dashboard.lucro_total_realizado)}`,
      status: 'highlight',
      statusText: roi != null ? `ROI estimado ${fmt(roi)}%` : '—',
    },
  ] : [];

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
        {loading && (
          <div style={{ gridColumn: '1/-1', color: '#64748B', padding: '16px 0' }}>
            Carregando dados...
          </div>
        )}
        {!loading && !dashboard && (
          <div style={{ gridColumn: '1/-1', color: '#64748B', padding: '16px 0' }}>
            Nenhuma execução encontrada. Execute o solver para ver os KPIs aqui.
          </div>
        )}
        {!loading && kpis.map((kpi) => (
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
