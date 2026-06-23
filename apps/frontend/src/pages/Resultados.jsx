/**
 * @file Página de resultados de uma execução de otimização.
 *
 * Responsável por:
 * - Carregar o resumo da execução, os clientes aprovados e os KPIs do dashboard
 * - Exibir os principais indicadores da carteira aprovada
 * - Permitir exportar os resultados em CSV e Excel
 * - Exibir a tabela completa de limites sugeridos em um modal
 */
import { useEffect, useState } from 'react';
import { api } from '../services/api';
import './Resultados.css';

/**
 * Página de resultados da última execução.
 *
 * Busca dados ao receber um `executionId`, deriva os KPIs e renderiza as ações
 * de exportação e a tabela detalhada de clientes aprovados.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {(tab: string) => void} props.setActiveTab - Callback para navegar a outra aba.
 * @param {number|null} props.executionId - ID da execução cujos resultados serão exibidos.
 * @param {Object} [props.user] - Usuário autenticado.
 * @returns {JSX.Element} A página de resultados renderizada.
 */
function Resultados({ setActiveTab, executionId, user }) {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [clients, setClients] = useState([]);
  const [summary, setSummary] = useState(null);
  const [dashKpis, setDashKpis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!executionId) return;

    setLoading(true);
    setError('');

    Promise.all([
      api.get(`/executions/${executionId}`),
      api.get(`/executions/${executionId}/approved-results?limit=100&offset=0`),
      api.get(`/dashboard/executions/${executionId}`).catch(() => null),
    ])
      .then(([exec, approved, dash]) => {
        setSummary(exec);
        setClients(approved);
        setDashKpis(dash);
      })
      .catch((err) => {
        setError(err.message || 'Erro ao carregar resultados.');
      })
      .finally(() => setLoading(false));
  }, [executionId]);

  /**
   * Formata um valor monetário em reais (pt-BR).
   *
   * @param {number} val - Valor a formatar.
   * @returns {string} Valor formatado em BRL.
   */
  const formatCurrency = (val) =>
    new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(val);

  /**
   * Baixa o CSV de resultados da execução atual.
   *
   * Obtém o Blob da API e dispara o download via link temporário no DOM;
   * erros são exibidos na interface.
   *
   * @returns {void}
   */
  const handleExportCsv = () => {
    if (!executionId) return;
    api.download(`/executions/${executionId}/export/csv`)
      .then((blob) => {
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `execucao-${executionId}.csv`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
      })
      .catch((err) => setError(err.message || 'Erro ao exportar CSV.'));
  };

  /**
   * Baixa o arquivo Excel (.xlsx) de resultados da execução atual.
   *
   * Obtém o Blob da API e dispara o download via link temporário no DOM;
   * erros são exibidos na interface.
   *
   * @returns {void}
   */
  const handleExportExcel = () => {
    if (!executionId) return;
    api.download(`/executions/${executionId}/export/xlsx`)
      .then((blob) => {
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `execucao-${executionId}.xlsx`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
      })
      .catch((err) => setError(err.message || 'Erro ao exportar Excel.'));
  };

  const aprovados = summary?.num_clientes_aprovados ?? 0;
  const lucroTotal = summary?.lucro_total_realizado ? Number(summary.lucro_total_realizado) : 0;
  const limiteMedio = dashKpis?.limite_medio ? Number(dashKpis.limite_medio) : null;
  const pdMedia = dashKpis?.pd_media_carteira ? Number(dashKpis.pd_media_carteira) * 100 : null;
  const taxaAprovacao = dashKpis?.taxa_aprovacao_pct ? Number(dashKpis.taxa_aprovacao_pct) : null;

  if (loading) {
    return (
      <div className="resultados-container">
        <p>Carregando resultados...</p>
      </div>
    );
  }

  if (!executionId) {
    return (
      <div className="resultados-container">
        <p>Nenhuma execução selecionada. Execute o solver primeiro.</p>
        <button
          type="button"
          className="btn-export cyan"
          onClick={() => setActiveTab('executar')}
        >
          Nova Execução
        </button>
      </div>
    );
  }

  return (
    <div className="resultados-container">
      {/* Success banner card */}
      <div className="results-success-card">
        <div className="results-success-circle">
          <svg width="28" height="20" viewBox="0 0 28 20" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M2 10L10 18L26 2" stroke="#10B981" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
        <div className="results-success-info">
          <h3 className="results-success-title">Carteira aprovada para exportação</h3>
          <p className="results-success-desc">Ambos os tetos de inadimplência foram respeitados pelo modelo.</p>
        </div>
      </div>

      {error && (
        <div style={{ color: '#EF4444', marginBottom: '16px', padding: '12px 16px', background: '#FEF2F2', borderRadius: '8px' }}>
          {error}
        </div>
      )}

      {/* KPI Section — 4 cards (2 de executions + 2 de dashboard) */}
      <div className="results-kpi-grid">
        <div className="results-kpi-card blue-accent">
          <span className="results-kpi-label">Clientes aprovados</span>
          <p className="results-kpi-value">{aprovados.toLocaleString('pt-BR')}</p>
          <span className="results-kpi-subtext">
            {summary?.num_clientes_elegiveis
              ? `de ${summary.num_clientes_elegiveis.toLocaleString('pt-BR')} elegíveis`
              : taxaAprovacao != null ? `${taxaAprovacao.toFixed(1)}% de aprovação` : ''}
          </span>
        </div>

        <div className="results-kpi-card cyan-accent">
          <span className="results-kpi-label">Rentabilidade esperada</span>
          <p className="results-kpi-value">
            {lucroTotal >= 1_000_000
              ? `R$ ${(lucroTotal / 1_000_000).toFixed(2).replace('.', ',')}M`
              : formatCurrency(lucroTotal)}
          </p>
          <span className="results-kpi-subtext">Lucro total realizado</span>
        </div>

        <div className="results-kpi-card" style={{ borderTop: '3px solid #10B981' }}>
          <span className="results-kpi-label">Limite médio ofertado</span>
          <p className="results-kpi-value">
            {limiteMedio != null ? formatCurrency(limiteMedio) : '—'}
          </p>
          <span className="results-kpi-subtext">Piso: R$ 200,00</span>
        </div>

        <div className="results-kpi-card" style={{ borderTop: '3px solid #8B5CF6' }}>
          <span className="results-kpi-label">PD média da carteira</span>
          <p className="results-kpi-value">
            {pdMedia != null ? `${pdMedia.toFixed(2).replace('.', ',')}%` : '—'}
          </p>
          <span className="results-kpi-subtext">Teto de referência: 8,00%</span>
        </div>
      </div>

      {/* Export Section Box */}
      <div className="export-card">
        <h4 className="export-card-title">Exportar resultados</h4>
        <div className="export-buttons-group">
          <button type="button" className="btn-export cyan" onClick={handleExportCsv}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="btn-icon">
              <path d="M12 5v14M19 12l-7 7-7-7"/>
            </svg>
            Baixar CSV
          </button>

          <button type="button" className="btn-export outline" onClick={handleExportExcel}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="btn-icon">
              <path d="M12 5v14M19 12l-7 7-7-7"/>
            </svg>
            Baixar Excel
          </button>

          <button
            type="button"
            className="btn-export navy"
            onClick={() => setActiveTab('cenarios')}
          >
            Comparar cenários
          </button>
        </div>
      </div>

      {/* Footer Text Link Strip */}
      <button
        type="button"
        className="results-footer-link"
        onClick={() => setIsModalOpen(true)}
      >
        <span>Ver tabela completa de limites sugeridos ({aprovados.toLocaleString('pt-BR')} linhas)</span>
        <span className="results-footer-link-arrow">→</span>
      </button>

      {/* Tabela Completa Modal */}
      {isModalOpen && (
        <div className="results-modal-overlay" onClick={() => setIsModalOpen(false)}>
          <div className="results-modal-container" onClick={(e) => e.stopPropagation()}>
            <header className="results-modal-header">
              <div className="results-modal-title-wrapper">
                <h3 className="results-modal-title">Tabela Completa de Limites</h3>
                <p className="results-modal-subtitle">
                  Exibindo {clients.length} de {aprovados.toLocaleString('pt-BR')} clientes aprovados
                </p>
              </div>
              <button
                type="button"
                className="results-modal-close-btn"
                onClick={() => setIsModalOpen(false)}
                title="Fechar"
              >
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </button>
            </header>

            <div className="results-modal-content">
              <div className="results-table-container">
                <table className="results-table">
                  <thead>
                    <tr>
                      <th>ID Cliente</th>
                      <th className="text-right">PD Recalibrada</th>
                      <th className="text-right">Pi Unitário</th>
                      <th className="text-right">Limite LP</th>
                      <th className="text-right">Limite Final</th>
                      <th className="text-right">Lucro Realizado</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {clients.map((client) => (
                      <tr key={client.cliente_id}>
                        <td style={{ fontWeight: 600, color: '#0F172A' }}>{client.cliente_id}</td>
                        <td className="text-right">{(Number(client.pd_recalibrada) * 100).toFixed(2).replace('.', ',')}%</td>
                        <td className="text-right">{Number(client.pi_unit).toFixed(4)}</td>
                        <td className="text-right">{formatCurrency(client.l_otimo_lp)}</td>
                        <td className="text-right" style={{ fontWeight: 600, color: '#00A3E0' }}>{formatCurrency(client.l_final)}</td>
                        <td className="text-right">{formatCurrency(client.lucro_realizado)}</td>
                        <td>
                          <span className="badge badge-success">Aprovado</span>
                        </td>
                      </tr>
                    ))}
                    {clients.length === 0 && (
                      <tr>
                        <td colSpan="7" style={{ textAlign: 'center', padding: '24px', color: '#64748B' }}>
                          Nenhum cliente aprovado encontrado.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>

            <footer className="results-modal-footer">
              <button
                type="button"
                className="btn-modal-close"
                onClick={() => setIsModalOpen(false)}
              >
                Fechar
              </button>
            </footer>
          </div>
        </div>
      )}
    </div>
  );
}

export default Resultados;
