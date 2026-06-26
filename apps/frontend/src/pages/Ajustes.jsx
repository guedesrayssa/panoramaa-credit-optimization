/**
 * @file Página de visualização e simulação dos parâmetros do algoritmo.
 *
 * Responsável por:
 * - Permitir ajustar parâmetros globais do solver (interchange e LGD) via sliders
 * - Exibir a "balança de decisão" (retorno x perda) e o retorno líquido unitário
 * - Renderizar a curva de sensibilidade do limite sugerido em função da PD,
 *   com a linha de corte do teto de PD definido em Nova Execução
 *
 * Observação: esta tela é meramente analítica/visual — não dispara o solver.
 */
import './Ajustes.css';

// Valores de referência fixos para a curva — representam um cliente típico
// e são usados apenas na visualização, não afetam o solver
const REF_PROPENSAO = 75;  // % de utilização média (mesmo valor padrão de `u`)
const REF_CAPACIDADE = 5000; // BRL — capacidade de pagamento de referência

/**
 * Painel de visualização e sensibilidade dos parâmetros do modelo.
 *
 * Lê os parâmetros compartilhados, calcula os indicadores derivados (perda
 * esperada, retorno unitário, teto de PD para viabilidade) e desenha a curva
 * de sensibilidade. As edições de interchange/LGD são propagadas via callback.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {Object} props.params - Parâmetros compartilhados do modelo (strings em %).
 * @param {(params: Object) => void} props.onParamsChange - Callback para atualizar os parâmetros.
 * @returns {JSX.Element} O painel de ajustes renderizado.
 */
function Ajustes({ params, onParamsChange }) {
  const interchange = parseFloat(params?.interchange) || 1.75;
  const lgd = parseFloat(params?.lgd) || 80;
  // pd_ref é o teto de aprovação definido em Executar — exibido como linha de corte na curva
  const pdRef = parseFloat(params?.inadFisica) || 8.0;

  /**
   * Atualiza a taxa de interchange nos parâmetros compartilhados.
   *
   * @param {number} val - Novo valor de interchange em % (com 3 casas decimais).
   * @returns {void}
   */
  const setInterchange = (val) => onParamsChange({ ...params, interchange: val.toFixed(3) });

  /**
   * Atualiza o LGD nos parâmetros compartilhados.
   *
   * @param {number} val - Novo valor de LGD em % (com 2 casas decimais).
   * @returns {void}
   */
  const setLgd = (val) => onParamsChange({ ...params, lgd: val.toFixed(2) });

  const lgdVal = lgd / 100;
  const rVal = interchange / 100;

  // Balança: usando pd_ref como referência para a perda esperada
  const retorno = rVal;
  const perda = (pdRef / 100) * lgdVal;
  const piUnit = retorno - perda;

  // Teto de PD onde pi_unit = 0: PD_max = r / LGD
  const pdThreshold = lgdVal > 0 ? (rVal / lgdVal) * 100 : 0;

  const maxVal = Math.max(retorno, perda, 0.05);
  const retornoWidth = (retorno / maxVal) * 100;
  const perdaWidth = (perda / maxVal) * 100;

  /**
   * Formata um valor monetário em reais sem casas decimais.
   *
   * @param {number} val - Valor a formatar.
   * @returns {string} Valor formatado em BRL (pt-BR).
   */
  const formatCurrencyValue = (val) =>
    new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 }).format(val);

  // Curva de sensibilidade: PD de 0% a 30%, usando valores de referência fixos
  const points = [];
  for (let i = 0; i <= 6; i++) {
    const tempPd = i * 5;
    const decay = (tempPd * lgd) / 100;
    const tempLimit = Math.max(200, REF_CAPACIDADE * 1.5 * (1 - decay / 50) * (REF_PROPENSAO / 100));
    points.push({ pd: tempPd, limit: tempLimit });
  }

  const maxLimit = Math.max(...points.map(p => p.limit), 1000);

  /**
   * Converte um valor de PD (0–30%) na coordenada X do SVG.
   *
   * @param {number} pVal - PD em pontos percentuais.
   * @returns {number} Coordenada X no viewBox do gráfico.
   */
  const getX = (pVal) => 60 + (pVal / 30) * 480;

  /**
   * Converte um valor de limite na coordenada Y do SVG (eixo invertido).
   *
   * @param {number} lVal - Limite sugerido em reais.
   * @returns {number} Coordenada Y no viewBox do gráfico.
   */
  const getY = (lVal) => 140 - (lVal / maxLimit) * 100;

  const pathD = points.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${getX(p.pd)} ${getY(p.limit)}`).join(' ');
  const areaD = `M ${getX(0)} 140 ${points.map(p => `L ${getX(p.pd)} ${getY(p.limit)}`).join(' ')} L ${getX(30)} 140 Z`;

  // Linha de corte: posição do teto pd_ref na curva
  const cutoffX = Math.min(getX(pdRef), getX(30));

  return (
    <div className="ajustes-page-layout" style={{ width: '100%' }}>
      <div className="ajustes-container">
        {/* Parameters Panel */}
        <div className="ajustes-card parametros-card">
          <h3 className="ajustes-card-title">Parâmetros do Modelo</h3>

          <p style={{ fontSize: '0.8rem', color: '#64748B', marginBottom: '16px', lineHeight: 1.5 }}>
            Parâmetros globais do solver — aplicados uniformemente a toda a carteira.
            Atributos individuais de cada cliente (PD, propensão, capacidade de pagamento)
            são lidos diretamente da base CSV enviada.
          </p>

          <div className="sliders-list">
            {/* Slider: Interchange */}
            <div className="slider-group">
              <div className="slider-header">
                <span className="slider-label">Taxa de Interchange Mensal (r)</span>
                <span className="slider-value-display">{interchange.toFixed(2).replace('.', ',')}%</span>
              </div>
              <input
                type="range"
                min="0.5"
                max="5.0"
                step="0.05"
                value={interchange}
                onChange={(e) => setInterchange(parseFloat(e.target.value))}
                className="ajustes-range-input"
              />
            </div>

            {/* Slider: LGD */}
            <div className="slider-group">
              <div className="slider-header">
                <span className="slider-label">LGD — Perda dado o Default</span>
                <span className="slider-value-display">{lgd.toFixed(0)}%</span>
              </div>
              <input
                type="range"
                min="10"
                max="100"
                step="1"
                value={lgd}
                onChange={(e) => setLgd(parseFloat(e.target.value))}
                className="ajustes-range-input"
              />
            </div>
          </div>

          <div style={{ marginTop: '16px', padding: '10px 14px', background: '#F1F5F9', borderRadius: '8px', fontSize: '0.8rem', color: '#475569' }}>
            <strong>Teto de PD (pd_ref):</strong> {pdRef.toFixed(2).replace('.', ',')}% — configurado em Nova Execução
          </div>
        </div>

        {/* Decision Balance Panel */}
        <div className="ajustes-card balanca-card">
          <div>
            <h3 className="ajustes-card-title">Balança de Decisão</h3>
            
            {/* Usage Context Box */}
            <div className="contexto-uso-card">
              <span className="contexto-uso-badge">Contexto de Uso</span>
              <p className="contexto-uso-text">
                Simulador de sensibilidade do coeficiente de rentabilidade unitária do algoritmo. 
                As barras horizontais indicam o equilíbrio entre a receita operacional de interchange e a provisão por inadimplência esperada.
              </p>
            </div>
          </div>
          
          {/* Horizontal Graph Area */}
          <div className="balanca-graph-container-horizontal">
            {/* Retorno Bar Row */}
            <div className="graph-bar-row-horizontal">
              <span className="graph-bar-label-horizontal">Retorno</span>
              <div className="graph-bar-track-horizontal">
                <div 
                  className="graph-bar-fill-horizontal fill-retorno" 
                  style={{ width: `${retornoWidth}%` }}
                ></div>
              </div>
              <span className="graph-bar-value-horizontal">{(retorno * 100).toFixed(2).replace('.', ',')}%</span>
            </div>

            {/* Perda Bar Row */}
            <div className="graph-bar-row-horizontal">
              <span className="graph-bar-label-horizontal">Perda</span>
              <div className="graph-bar-track-horizontal">
                <div 
                  className="graph-bar-fill-horizontal fill-perda" 
                  style={{ width: `${perdaWidth}%` }}
                ></div>
              </div>
              <span className="graph-bar-value-horizontal">{(perda * 100).toFixed(2).replace('.', ',')}%</span>
            </div>
          </div>

          {/* Indicators Row */}
          <div className="indicators-row">
            <div className="indicator-box">
              <span className="indicator-label">Retorno líquido esperado (Pi unitário)</span>
              <span className={`indicator-value ${piUnit < 0 ? 'negative' : 'positive'}`}>
                {piUnit >= 0 ? '+' : ''}{piUnit.toFixed(4)}
              </span>
            </div>

            <div className="indicator-box">
              <span className="indicator-label">Limite de PD para viabilidade (pi &gt; 0)</span>
              <span className="indicator-value highlight-cyan">
                PD &lt; {pdThreshold.toFixed(2).replace('.', ',')}%
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Dynamic SVG Line Chart Sensitivity Section */}
      <div className="ajustes-card sensibilidade-card">
        <h3 className="ajustes-card-title">Curva de Sensibilidade de Limites vs. Risco (PD)</h3>
        <div className="contexto-uso-card">
          <span className="contexto-uso-badge">Visualização de Sensibilidade Matemática</span>
          <p className="contexto-uso-text">
            Curva teórica do limite sugerido em função da PD do cliente (0%–30%), para os parâmetros de interchange e LGD configurados.
            A linha vermelha indica o teto de PD definido em Nova Execução — clientes acima desse limiar são reprovados pelo solver.
            Valores de referência usados na curva: propensão {REF_PROPENSAO}%, capacidade {formatCurrencyValue(REF_CAPACIDADE)}/mês.
          </p>
        </div>

        <div className="sensibilidade-graph-container-svg">
          <svg viewBox="0 0 600 200" width="100%" height="100%" style={{ overflow: 'visible' }}>
            <defs>
              <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#5CCFEE" stopOpacity="0.4" />
                <stop offset="100%" stopColor="#5CCFEE" stopOpacity="0.0" />
              </linearGradient>
              <linearGradient id="lineGrad" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#5CCFEE" />
                <stop offset="100%" stopColor="#002266" />
              </linearGradient>
            </defs>
            
            {/* Grid lines */}
            <line x1="60" y1="40" x2="540" y2="40" stroke="#E2E8F0" strokeDasharray="4 4" />
            <line x1="60" y1="90" x2="540" y2="90" stroke="#E2E8F0" strokeDasharray="4 4" />
            <line x1="60" y1="140" x2="540" y2="140" stroke="#CBD5E1" strokeWidth="1.5" />
            
            {/* Y axis labels */}
            <text x="50" y="44" textAnchor="end" fontSize="10" fill="#64748B" fontWeight="600">{formatCurrencyValue(maxLimit)}</text>
            <text x="50" y="94" textAnchor="end" fontSize="10" fill="#64748B" fontWeight="600">{formatCurrencyValue(maxLimit / 2)}</text>
            <text x="50" y="144" textAnchor="end" fontSize="10" fill="#64748B" fontWeight="600">R$ 0</text>
            
            {/* X axis labels & ticks */}
            {points.map((p, idx) => {
              const x = getX(p.pd);
              return (
                <g key={idx}>
                  <line x1={x} y1="140" x2={x} y2="145" stroke="#CBD5E1" />
                  <text x={x} y="160" textAnchor="middle" fontSize="10" fill="#64748B" fontWeight="600">{p.pd}%</text>
                </g>
              );
            })}
            <text x="300" y="185" textAnchor="middle" fontSize="11" fill="#0F172A" fontWeight="700">Probabilidade de Inadimplência (PD)</text>
            <text x="20" y="25" textAnchor="start" fontSize="10" fill="#64748B" fontWeight="600">Limite Sugerido (BRL)</text>
            
            {/* Area under the line */}
            <path d={areaD} fill="url(#areaGrad)" />
            
            {/* Curve line */}
            <path d={pathD} fill="none" stroke="url(#lineGrad)" strokeWidth="3" strokeLinecap="round" />
            
            {/* Grid dots */}
            {points.map((p, idx) => (
              <circle key={idx} cx={getX(p.pd)} cy={getY(p.limit)} r="4" fill="#FFFFFF" stroke="#00A3E0" strokeWidth="2" />
            ))}
            
            {/* Linha de corte: teto de PD (pd_ref) configurado em Nova Execução */}
            {pdRef <= 30 && (
              <g>
                <line x1={cutoffX} y1="40" x2={cutoffX} y2="140" stroke="#EF4444" strokeDasharray="5 3" strokeWidth="1.5" />
                <g transform={`translate(${cutoffX - 42}, 28)`}>
                  <rect x="0" y="0" width="84" height="18" rx="4" fill="#FEF2F2" stroke="#EF4444" strokeWidth="1" />
                  <text x="42" y="12" textAnchor="middle" fill="#EF4444" fontSize="9" fontWeight="700">
                    Teto PD: {pdRef.toFixed(1).replace('.', ',')}%
                  </text>
                </g>
              </g>
            )}
          </svg>
        </div>
      </div>
    </div>
  );
}

export default Ajustes;
