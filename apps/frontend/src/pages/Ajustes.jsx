import { useEffect, useState } from 'react';
import { api } from '../services/api';
import './Ajustes.css';

function Ajustes() {
  // Sliders state representing credit parameters
  const [pd, setPd] = useState(13.3); // in % (Probabilidade de Inadimplência)
  const [propensao, setPropensao] = useState(70); // in % (Propensão de contratação)
  const [capacidade, setCapacidade] = useState(5000); // in BRL (Capacidade de Pagamento)
  const [interchange, setInterchange] = useState(1.75); // in % (Taxa de interchange)
  const [lgd, setLgd] = useState(80); // in % (Perda dado o Default)

  useEffect(() => {
    api.get('/optimize/defaults')
      .then((defaults) => {
        setPd(defaults.pd_ref * 100);
        setInterchange(defaults.r * 100);
        setLgd(defaults.lgd * 100);
      })
      .catch(() => {
        // Keep existing hardcoded defaults if backend is unreachable
      });
  }, []);

  // Calculations based on the algorithm logic
  const pdVal = pd / 100;
  const lgdVal = lgd / 100;
  const rVal = interchange / 100;

  // Monthly model calculation:
  // Retorno = interchange rate (r)
  // Perda = PD * LGD
  // Pi unitário = Retorno - Perda
  const retorno = rVal;
  const perda = pdVal * lgdVal;
  const piUnit = retorno - perda;

  // Threshold where pi_unit is 0:
  // PD_threshold = r / LGD
  const pdThreshold = lgdVal > 0 ? (rVal / lgdVal) * 100 : 0;

  // Bar widths scaling for horizontal layout (max 100%)
  const maxVal = Math.max(retorno, perda, 0.05); // ensure min value to avoid zero scaling
  const retornoWidth = (retorno / maxVal) * 100;
  const perdaWidth = (perda / maxVal) * 100;

  // Formatting function for BRL Currency
  const formatCurrencyValue = (val) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 }).format(val);
  };

  // Generate 7 points for the Line Chart representing PD from 0% to 30%
  const points = [];
  for (let i = 0; i <= 6; i++) {
    const tempPd = i * 5;
    const decay = (tempPd * lgd) / 100;
    const tempLimit = Math.max(200, capacidade * 1.5 * (1 - decay / 50) * (propensao / 100));
    points.push({ pd: tempPd, limit: tempLimit });
  }

  const maxLimit = Math.max(...points.map(p => p.limit), 1000);
  const getX = (pVal) => 60 + (pVal / 30) * 480;
  const getY = (lVal) => 140 - (lVal / maxLimit) * 100;

  const pathD = points.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${getX(p.pd)} ${getY(p.limit)}`).join(' ');
  const areaD = `M ${getX(0)} 140 ${points.map(p => `L ${getX(p.pd)} ${getY(p.limit)}`).join(' ')} L ${getX(30)} 140 Z`;

  // Calculate coordinates for current selected PD point on the curve
  const currentDecay = (pd * lgd) / 100;
  const currentLimit = Math.max(200, capacidade * 1.5 * (1 - currentDecay / 50) * (propensao / 100));
  const currentX = getX(pd);
  const currentY = getY(currentLimit);

  return (
    <div className="ajustes-page-layout" style={{ width: '100%' }}>
      <div className="ajustes-container">
        {/* Parameters Panel */}
        <div className="ajustes-card parametros-card">
          <h3 className="ajustes-card-title">Parâmetros do Modelo</h3>
          
          <div className="sliders-list">
            {/* Slider 1: PD */}
            <div className="slider-group">
              <div className="slider-header">
                <span className="slider-label">PD (Probabilidade de Inadimplência)</span>
                <span className="slider-value-display">{pd.toFixed(1).replace('.', ',')}%</span>
              </div>
              <input 
                type="range" 
                min="0" 
                max="30" 
                step="0.1"
                value={pd} 
                onChange={(e) => setPd(parseFloat(e.target.value))}
                className="ajustes-range-input"
              />
            </div>

            {/* Slider 2: Propensão */}
            <div className="slider-group">
              <div className="slider-header">
                <span className="slider-label">Propensão de Contratação</span>
                <span className="slider-value-display">{propensao}%</span>
              </div>
              <input 
                type="range" 
                min="0" 
                max="100" 
                step="1"
                value={propensao} 
                onChange={(e) => setPropensao(parseInt(e.target.value))}
                className="ajustes-range-input"
              />
            </div>

            {/* Slider 3: Capacidade */}
            <div className="slider-group">
              <div className="slider-header">
                <span className="slider-label">Capacidade de Pagamento Mensal</span>
                <span className="slider-value-display">
                  {new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 }).format(capacidade)}
                </span>
              </div>
              <input 
                type="range" 
                min="1000" 
                max="20000" 
                step="500"
                value={capacidade} 
                onChange={(e) => setCapacidade(parseInt(e.target.value))}
                className="ajustes-range-input"
              />
            </div>

            {/* Slider 4: Interchange */}
            <div className="slider-group">
              <div className="slider-header">
                <span className="slider-label">Taxa de Interchange (r)</span>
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

            {/* Slider 5: LGD */}
            <div className="slider-group">
              <div className="slider-header">
                <span className="slider-label">LGD (Perda dado o Default)</span>
                <span className="slider-value-display">{lgd}%</span>
              </div>
              <input 
                type="range" 
                min="10" 
                max="100" 
                step="1"
                value={lgd} 
                onChange={(e) => setLgd(parseInt(e.target.value))}
                className="ajustes-range-input"
              />
            </div>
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
            Este gráfico de linha interativo mapeia o limite sugerido ótimo em relação à probabilidade de inadimplência (PD) de 0% a 30%. 
            O ponto destacado indica a configuração atual do slider, e a curva se ajusta dinamicamente ao mover LGD, Capacidade e Propensão.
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
            
            {/* Current point highlight */}
            {pd <= 30 && (
              <g>
                <line x1={currentX} y1="140" x2={currentX} y2={currentY} stroke="#00A3E0" strokeDasharray="3 3" strokeWidth="1.5" />
                <circle cx={currentX} cy={currentY} r="7" fill="#00A3E0" opacity="0.3" className="pulse-animation" />
                <circle cx={currentX} cy={currentY} r="5" fill="#00A3E0" stroke="#FFFFFF" strokeWidth="1.5" />
                
                {/* Floating tooltip label */}
                <g transform={`translate(${currentX - 50}, ${currentY - 32})`}>
                  <rect x="0" y="0" width="100" height="20" rx="4" fill="#0F172A" />
                  <text x="50" y="13" textAnchor="middle" fill="#FFFFFF" fontSize="9.5" fontWeight="700">
                    {formatCurrencyValue(currentLimit)}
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
