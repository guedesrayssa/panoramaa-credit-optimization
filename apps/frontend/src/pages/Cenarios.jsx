/**
 * @file Página de cenários para comparação de execuções de otimização.
 *
 * Responsável por:
 * - Buscar as execuções concluídas do dashboard e mapeá-las em cartões de cenário
 * - Permitir selecionar exatamente dois cenários para comparar lado a lado
 * - Identificar o solver de cada execução (OR-Tools ou Simplex próprio) e exibi-lo como tag
 * - Renderizar a tabela comparativa destacando o melhor resultado por métrica
 * - Calcular um texto de trade-off entre rentabilidade e risco dos dois cenários
 * - Exibir um modal com os parâmetros de entrada e o resumo da carteira de um cenário
 */
import { useEffect, useState } from 'react';
import { api } from '../services/api';
import './Cenarios.css';

/**
 * Página de seleção e comparação de cenários (execuções concluídas).
 *
 * Ao montar, carrega as execuções do dashboard, normaliza-as em cartões com KPIs
 * e pré-seleciona os dois primeiros cenários. Permite alternar entre a visão de
 * lista (`view === 'list'`) e a visão comparativa (`view === 'compare'`), além de
 * abrir um modal de detalhes que busca os parâmetros da execução sob demanda.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {(tab: string) => void} props.setActiveTab - Callback para navegar a outra aba (ex.: "executar").
 * @param {Object} [props.user] - Usuário autenticado; `usuario_id` dispara o recarregamento.
 * @returns {JSX.Element} A página de cenários renderizada.
 */
function Cenarios({ setActiveTab, user }) {
  const userId = user?.usuario_id;
  const [scenarios, setScenarios] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [view, setView] = useState('list');
  const [detailScenario, setDetailScenario] = useState(null);
  const [detailExec, setDetailExec] = useState(null);
  const [loading, setLoading] = useState(false);

  // Carrega as execuções concluídas do dashboard e as mapeia em cartões de
  // cenário. Re-executa quando o usuário muda. Pré-seleciona os dois primeiros
  // cenários (ou apenas um, se houver só um disponível).
  useEffect(() => {
    setLoading(true);
    api.get('/dashboard?limit=50')
      .then((rows) => {
        if (!rows || rows.length === 0) return;

        /**
         * Formata um valor monetário em reais, abreviando milhões com sufixo "M".
         *
         * @param {number|null} val - Valor em reais.
         * @returns {string} Valor formatado em BRL, ou '-' se nulo.
         */
        const fmtBRL = (val) => {
          if (val == null) return '-';
          const n = Number(val);
          if (n >= 1_000_000) return `R$ ${(n / 1_000_000).toFixed(2).replace('.', ',')}M`;
          return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(n);
        };

        /**
         * Converte o identificador interno do solver em rótulo legível.
         *
         * @param {string} s - Identificador do solver (ex.: 'or_tools').
         * @returns {string} 'OR-Tools' para `or_tools`; caso contrário, 'Simplex próprio'.
         */
        const solverLabel = (s) =>
          s === 'or_tools' ? 'OR-Tools' : 'Simplex próprio';

        const mapped = rows.map((e) => {
          const pdPct = e.pd_media_carteira != null ? Number(e.pd_media_carteira) * 100 : null;
          return {
            id: String(e.execucao_id),
            title: `Execução #${e.execucao_id}`,
            solver: e.solver || 'bounded_simplex',
            solverLabel: solverLabel(e.solver),
            date: e.timestamp_inicio
              ? new Date(e.timestamp_inicio).toLocaleString('pt-BR')
              : '-',
            status: 'success',
            kpis: {
              aprovados: (e.total_aprovados ?? 0).toLocaleString('pt-BR'),
              aprovadosNum: e.total_aprovados ?? 0,
              inadimplencia: pdPct != null ? `${pdPct.toFixed(1).replace('.', ',')}%` : '-',
              inadimplenciaNum: pdPct ?? 0,
              inadimplenciaFin: pdPct != null ? `${pdPct.toFixed(1).replace('.', ',')}%` : '-',
              inadimplenciaFinNum: pdPct ?? 0,
              rentabilidade: fmtBRL(e.lucro_total_realizado),
              rentabilidadeNum: e.lucro_total_realizado ? Number(e.lucro_total_realizado) / 1_000_000 : 0,
              limiteMedio: fmtBRL(e.limite_medio),
              limiteMedioNum: e.limite_medio ? Number(e.limite_medio) : 0,
            },
          };
        });

        setScenarios(mapped);
        if (mapped.length >= 2) {
          setSelectedIds([mapped[0].id, mapped[1].id]);
        } else if (mapped.length === 1) {
          setSelectedIds([mapped[0].id]);
        }
      })
      .catch(() => {
        // Dashboard returned no data — leave list empty
      })
      .finally(() => setLoading(false));
  }, [userId]);

  // Busca os detalhes da execução quando o modal de detalhes é aberto.
  // Limpa o estado ao fechar e ignora IDs inválidos.
  // Fetch execution details when detail modal opens
  useEffect(() => {
    if (!detailScenario) {
      setDetailExec(null);
      return;
    }
    const idNum = parseInt(detailScenario.id, 10);
    if (isNaN(idNum)) return;

    api.get(`/executions/${idNum}`)
      .then(setDetailExec)
      .catch(() => setDetailExec(null));
  }, [detailScenario]);

  const PARAM_LABELS = {
    pd_ref:     'Teto de inadimplência física',
    pd_fin_ref: 'Teto de inadimplência financeira',
    lgd:        'LGD (perda dado o default)',
    r:          'Taxa de interchange',
    u:          'Utilização média',
    l_min:      'Limite mínimo (R$)',
    l_max:      'Limite máximo (R$)',
    T:          'Horizonte (meses)',
  };

  /**
   * Formata o valor de um parâmetro de entrada conforme sua natureza.
   *
   * Parâmetros de fração (pd_ref, pd_fin_ref, lgd, r, u) são exibidos como
   * percentual; limites (l_min, l_max) são formatados em BRL; os demais são
   * convertidos para texto.
   *
   * @param {string} key - Chave do parâmetro.
   * @param {number|string|null} val - Valor do parâmetro.
   * @returns {string} Valor formatado, ou '—' se nulo.
   */
  const formatParamValue = (key, val) => {
    if (val == null) return '—';
    if (['pd_ref', 'pd_fin_ref', 'lgd', 'r', 'u'].includes(key))
      return `${(Number(val) * 100).toFixed(2).replace('.', ',')}%`;
    if (['l_min', 'l_max'].includes(key))
      return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(val);
    return String(val);
  };

  /**
   * Alterna a seleção de um cartão de cenário, mantendo no máximo dois selecionados.
   *
   * Se o cartão já estiver selecionado, é desmarcado (desde que reste ao menos um).
   * Se não estiver e houver espaço, é adicionado; com dois já selecionados, o mais
   * antigo é descartado e o novo entra no lugar.
   *
   * @param {string} id - ID do cenário clicado.
   * @returns {void}
   */
  const handleCardClick = (id) => {
    if (selectedIds.includes(id)) {
      if (selectedIds.length > 1) setSelectedIds(selectedIds.filter((x) => x !== id));
    } else {
      if (selectedIds.length < 2) {
        setSelectedIds([...selectedIds, id]);
      } else {
        setSelectedIds([selectedIds[1], id]);
      }
    }
  };

  /**
   * Retorna os objetos de cenário correspondentes aos IDs atualmente selecionados.
   *
   * @returns {Array<Object>} Cenários selecionados.
   */
  const getSelectedScenarios = () => scenarios.filter((s) => selectedIds.includes(s.id));
  const selectedScenarios = getSelectedScenarios();

  /**
   * Monta o texto de trade-off comparando os dois cenários selecionados.
   *
   * Identifica qual cenário tem maior rentabilidade e qual tem menor risco
   * (inadimplência), calcula as diferenças e gera uma frase explicativa.
   *
   * @returns {string} Frase de trade-off, ou string vazia se não houver exatamente dois cenários.
   */
  const getTradeOffText = () => {
    if (selectedScenarios.length !== 2) return '';
    const [s1, s2] = selectedScenarios;
    const r1 = s1.kpis.rentabilidadeNum;
    const r2 = s2.kpis.rentabilidadeNum;
    const higherRent = r1 > r2 ? s1 : s2;
    const diffRent = Math.abs(r1 - r2);
    const diffRentStr = diffRent >= 1
      ? `R$${diffRent.toFixed(2).replace('.', ',')}M`
      : `R$${Math.round(diffRent * 1000)}K`;
    const i1 = s1.kpis.inadimplenciaNum;
    const i2 = s2.kpis.inadimplenciaNum;
    const lowerRisk = i1 < i2 ? s1 : s2;
    const diffRisk = Math.abs(i1 - i2);
    const diffRiskStr = `${diffRisk.toFixed(1).replace('.', ',')} p.p.`;
    const name1 = higherRent.title.split(' ').pop();
    const name2 = lowerRisk.title.split(' ').pop();
    return `${name1} rende ${diffRentStr} a mais. ${name2} reduz risco em ${diffRiskStr}. A escolha depende do apetite de risco do ciclo.`;
  };

  if (view === 'compare' && selectedScenarios.length === 2) {
    const [s1, s2] = selectedScenarios;
    return (
      <div className="cenarios-container">
        <div className="compare-header">
          <h3 className="compare-page-title">Qual cenário adotar?</h3>
          <p className="compare-page-subtitle">Melhor resultado por linha está em destaque</p>
        </div>

        <div className="compare-card-body">
          <table className="compare-data-table">
            <thead>
              <tr>
                <th style={{ width: '34%', textAlign: 'left', paddingLeft: '32px' }}>Métrica</th>
                <th style={{ width: '33%', textAlign: 'center' }}>
                  {s1.title}
                  <span className={`cenario-solver-tag ${s1.solver === 'or_tools' ? 'ortools' : 'simplex'}`} style={{ display: 'block', width: 'fit-content', margin: '6px auto 0' }}>{s1.solverLabel}</span>
                </th>
                <th style={{ width: '33%', textAlign: 'center' }}>
                  {s2.title}
                  <span className={`cenario-solver-tag ${s2.solver === 'or_tools' ? 'ortools' : 'simplex'}`} style={{ display: 'block', width: 'fit-content', margin: '6px auto 0' }}>{s2.solverLabel}</span>
                </th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="metric-name-cell">Clientes aprovados</td>
                <td className="text-center">
                  {s1.kpis.aprovadosNum > s2.kpis.aprovadosNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.aprovados}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.aprovados}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.aprovadosNum > s1.kpis.aprovadosNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.aprovados}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.aprovados}</span>
                  )}
                </td>
              </tr>

              <tr>
                <td className="metric-name-cell">Inadimplência Física</td>
                <td className="text-center">
                  {s1.kpis.inadimplenciaNum < s2.kpis.inadimplenciaNum ? (
                    <div className="compare-pill purple-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.inadimplencia}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.inadimplencia}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.inadimplenciaNum < s1.kpis.inadimplenciaNum ? (
                    <div className="compare-pill purple-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.inadimplencia}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.inadimplencia}</span>
                  )}
                </td>
              </tr>

              <tr>
                <td className="metric-name-cell">Rentabilidade esperada</td>
                <td className="text-center">
                  {s1.kpis.rentabilidadeNum > s2.kpis.rentabilidadeNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.rentabilidade}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.rentabilidade}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.rentabilidadeNum > s1.kpis.rentabilidadeNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.rentabilidade}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.rentabilidade}</span>
                  )}
                </td>
              </tr>

              <tr>
                <td className="metric-name-cell">Limite médio por cliente</td>
                <td className="text-center">
                  {s1.kpis.limiteMedioNum > s2.kpis.limiteMedioNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.limiteMedio}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.limiteMedio}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.limiteMedioNum > s1.kpis.limiteMedioNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.limiteMedio}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.limiteMedio}</span>
                  )}
                </td>
              </tr>

            </tbody>
          </table>
        </div>

        <div className="trade-off-alert-strip">
          {getTradeOffText()}
        </div>

        <div className="compare-view-footer">
          <button
            type="button"
            className="btn-back-to-cenarios"
            onClick={() => setView('list')}
          >
            ← Voltar aos cenários
          </button>
          <button
            type="button"
            className="btn-export-comparison"
            onClick={() => {
              const ids = selectedScenarios.map((s) => s.id).join('-');
              alert(`Comparação dos cenários ${ids} exportada.`);
            }}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="btn-icon">
              <path d="M12 5v14M19 12l-7 7-7-7"/>
            </svg>
            Exportar comparação
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="cenarios-container">
      <div className="cenarios-header-row">
        <h3 className="cenarios-page-title">Selecione 2 cenários para comparar</h3>
        <button
          type="button"
          className="btn-novo-cenario"
          onClick={() => setActiveTab('executar')}
        >
          + Novo cenário
        </button>
      </div>

      <div className="cenarios-list">
        {loading && <p style={{ color: '#64748B' }}>Carregando cenários...</p>}
        {!loading && scenarios.length === 0 && (
          <p style={{ color: '#64748B' }}>Nenhuma execução concluída encontrada.</p>
        )}
        {scenarios.map((c) => {
          const isSelected = selectedIds.includes(c.id);
          return (
            <div
              key={c.id}
              className={`cenario-card ${isSelected ? 'selected' : ''}`}
              onClick={() => handleCardClick(c.id)}
            >
              <div className="cenario-card-checkbox-wrapper">
                <div className={`cenario-checkbox ${isSelected ? 'checked' : ''}`}>
                  {isSelected && (
                    <svg width="14" height="10" viewBox="0 0 14 10" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 5L5 9L13 1" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  )}
                </div>
              </div>

              <div className="cenario-card-content">
                <div className="cenario-card-header">
                  <div className="cenario-card-title-group">
                    <h4 className="cenario-card-title">{c.title}</h4>
                    <span className="cenario-card-date">{c.date}</span>
                  </div>
                  <div className="cenario-card-tags">
                    <span className={`cenario-solver-tag ${c.solver === 'or_tools' ? 'ortools' : 'simplex'}`}>
                      {c.solverLabel}
                    </span>
                    <span className="cenario-badge success">Sucesso</span>
                  </div>
                </div>

                <div className="cenario-card-kpis">
                  <div className="cenario-kpi-col">
                    <span className="cenario-kpi-label">Clientes aprovados</span>
                    <span className="cenario-kpi-value">{c.kpis.aprovados}</span>
                  </div>
                  <div className="cenario-kpi-col">
                    <span className="cenario-kpi-label">Prob. de Inadimplência Física</span>
                    <span className="cenario-kpi-value">{c.kpis.inadimplencia}</span>
                  </div>
                  <div className="cenario-kpi-col">
                    <span className="cenario-kpi-label">Rentabilidade</span>
                    <span className="cenario-kpi-value highlight-green">{c.kpis.rentabilidade}</span>
                  </div>
                </div>

                <div className="cenario-card-footer-details">
                  <button
                    type="button"
                    className="btn-ver-detalhes-cenario"
                    onClick={(e) => {
                      e.stopPropagation();
                      setDetailScenario(c);
                    }}
                  >
                    🔍 Ver detalhes do cenário
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="cenarios-action-footer">
        <button
          type="button"
          className="btn-comparar-cenarios"
          disabled={selectedIds.length !== 2}
          onClick={() => setView('compare')}
        >
          Comparar {selectedIds.length} {selectedIds.length === 1 ? 'cenário selecionado' : 'cenários selecionados'} →
        </button>
      </div>

      {/* Single Scenario Detail Modal */}
      {detailScenario && (
        <div className="details-modal-overlay" onClick={() => setDetailScenario(null)}>
          <div className="details-modal-container" onClick={(e) => e.stopPropagation()}>
            <header className="details-modal-header">
              <div className="details-modal-title-wrapper">
                <h3 className="details-modal-title">Detalhes do {detailScenario.title}</h3>
                <p className="details-modal-subtitle">Execução realizada em {detailScenario.date}</p>
              </div>
              <button
                type="button"
                className="details-modal-close-btn"
                onClick={() => setDetailScenario(null)}
              >
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </button>
            </header>

            <div className="details-modal-content">
              {/* Parameters Section */}
              <div className="details-grid">
                <div className="details-section-box">
                  <h4>Parâmetros de Entrada</h4>
                  {detailExec?.parametros ? (
                    <ul className="details-list-bullets">
                      {Object.entries(detailExec.parametros)
                        .filter(([k]) => !k.startsWith('_'))
                        .map(([k, v]) => (
                          <li key={k}>
                            <strong>{PARAM_LABELS[k] || k}:</strong> {formatParamValue(k, v)}
                          </li>
                        ))}
                    </ul>
                  ) : (
                    <p style={{ color: '#64748B', fontSize: '13px' }}>Carregando parâmetros...</p>
                  )}
                </div>
                <div className="details-section-box">
                  <h4>Resumo da Carteira</h4>
                  <div className="details-kpi-grid-mini">
                    <div className="mini-kpi">
                      <span>Aprovados</span>
                      <strong>{detailScenario.kpis.aprovados}</strong>
                    </div>
                    <div className="mini-kpi">
                      <span>Inadimplência</span>
                      <strong>{detailScenario.kpis.inadimplencia}</strong>
                    </div>
                    <div className="mini-kpi">
                      <span>Rentabilidade</span>
                      <strong style={{ color: '#059669' }}>{detailScenario.kpis.rentabilidade}</strong>
                    </div>
                    <div className="mini-kpi">
                      <span>Limite Médio</span>
                      <strong>{detailScenario.kpis.limiteMedio}</strong>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <footer className="details-modal-footer">
              <button
                type="button"
                className="btn-details-modal-close"
                onClick={() => setDetailScenario(null)}
              >
                Fechar Detalhes
              </button>
            </footer>
          </div>
        </div>
      )}
    </div>
  );
}

export default Cenarios;
