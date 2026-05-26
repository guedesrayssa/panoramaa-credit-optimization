import React, { useState } from 'react';
import './Ajustes.css';

function Ajustes() {
  // Sliders state representing credit parameters
  const [pd, setPd] = useState(13.3); // in % (Probabilidade de Inadimplência)
  const [propensao, setPropensao] = useState(70); // in % (Propensão de contratação)
  const [capacidade, setCapacidade] = useState(5000); // in BRL (Capacidade de Pagamento)
  const [interchange, setInterchange] = useState(1.75); // in % (Taxa de interchange)
  const [lgd, setLgd] = useState(80); // in % (Perda dado o Default)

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

  return (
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
  );
}

export default Ajustes;
