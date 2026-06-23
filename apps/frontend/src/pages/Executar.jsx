/**
 * @file Página de configuração e disparo de uma nova execução do solver.
 *
 * Responsável por:
 * - Coletar os parâmetros de risco e metas de produção em um fluxo de 2 etapas
 * - Sincronizar campos com os parâmetros compartilhados do app
 * - Disparar a execução (via upload de base ou base mock) e acompanhar o status
 *   por polling até a conclusão, criando a comparação Simplex vs OR-Tools
 * - Exibir a tela de carregamento animada (p5.js) com checklist de progresso
 */
import { useState, useEffect, useRef } from 'react';
import { api } from '../services/api';
import './Executar.css';

// Campos do formulário que são espelhados nos parâmetros compartilhados do app
const SHARED_FIELDS = ['inadFisica', 'inadFinanceira', 'lgd', 'interchange', 'utilizacao', 'limMin', 'minClientes', 'minVolume'];

/**
 * Página de nova execução do solver de otimização.
 *
 * Gerencia o formulário em duas etapas, o disparo da execução e o ciclo de
 * polling do status. Usa refs para manter os callbacks e o estado de polling
 * estáveis entre re-renderizações e evitar disparos duplicados.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {(tab: string) => void} props.setActiveTab - Callback para navegar a outra aba.
 * @param {(executionId: number) => void} props.onExecutionComplete - Callback ao concluir a execução.
 * @param {(execId: number, cmpId: number) => void} props.onComparisonCreated - Callback ao criar a comparação.
 * @param {Object} [props.user] - Usuário autenticado.
 * @param {File|null} props.uploadedFile - Base enviada pelo usuário; se ausente, usa a base mock.
 * @param {string} props.selectedCsv - Identificador da base selecionada.
 * @param {Object} props.sharedParams - Parâmetros compartilhados (valores iniciais do formulário).
 * @param {(updater: Function|Object) => void} props.onSharedParamsChange - Callback para sincronizar os parâmetros compartilhados.
 * @returns {JSX.Element} A página de execução (formulário ou tela de carregamento).
 */
function Executar({ setActiveTab, onExecutionComplete, onComparisonCreated, user, uploadedFile, selectedCsv, sharedParams, onSharedParamsChange }) {
  const userId = user?.usuario_id;
  const [step, setStep] = useState(1);
  const [isAdvancedOpen, setIsAdvancedOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [executionId, setExecutionId] = useState(null);
  const [error, setError] = useState('');
  const pollTimeoutRef = useRef(null);
  const taskIdRef = useRef(null);
  const paramsRef = useRef(null);
  const completionFiredRef = useRef(false);
  const isActiveRef = useRef(false);
  const onComparisonCreatedRef = useRef(onComparisonCreated);
  useEffect(() => { onComparisonCreatedRef.current = onComparisonCreated; }, [onComparisonCreated]);
  const onExecutionCompleteRef = useRef(onExecutionComplete);
  useEffect(() => { onExecutionCompleteRef.current = onExecutionComplete; }, [onExecutionComplete]);
  const setActiveTabRef = useRef(setActiveTab);
  useEffect(() => { setActiveTabRef.current = setActiveTab; }, [setActiveTab]);

  const [formData, setFormData] = useState(() => ({
    inadFisica: sharedParams?.inadFisica || '',
    inadFinanceira: sharedParams?.inadFinanceira || '',
    lgd: sharedParams?.lgd || '',
    interchange: sharedParams?.interchange || '1.75',
    utilizacao: sharedParams?.utilizacao || '75',
    limMin: sharedParams?.limMin || '200',
    minClientes: sharedParams?.minClientes || '',
    minVolume: sharedParams?.minVolume || '',
  }));

  // Sync shared params into formData whenever they change externally (e.g. from Ajustes)
  useEffect(() => {
    if (!sharedParams) return;
    setFormData((prev) => {
      const next = { ...prev };
      SHARED_FIELDS.forEach((f) => {
        if (sharedParams[f] !== undefined && sharedParams[f] !== '') next[f] = sharedParams[f];
      });
      return next;
    });
  }, [sharedParams]);

  /**
   * Atualiza um campo do formulário e, se for compartilhado, propaga ao app.
   *
   * @param {string} field - Nome do campo do formulário.
   * @param {string} value - Novo valor do campo.
   * @returns {void}
   */
  const handleInputChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    if (SHARED_FIELDS.includes(field) && onSharedParamsChange) {
      onSharedParamsChange((prev) => ({ ...prev, [field]: value }));
    }
  };

  /**
   * Avança o fluxo: da etapa 1 para a 2, ou dispara a execução na etapa 2.
   *
   * Na etapa 2, converte os campos do formulário em parâmetros do solver,
   * envia via upload (quando há arquivo) ou via base mock e guarda o ID da
   * execução para iniciar o polling. Erros são exibidos na interface.
   *
   * @param {React.FormEvent} e - Evento de submit do formulário.
   * @returns {Promise<void>}
   */
  const handleNext = async (e) => {
    e.preventDefault();
    if (step === 1) {
      setStep(2);
      return;
    }

    setIsLoading(true);
    setProgress(0);
    setError('');
    setExecutionId(null);
    taskIdRef.current = null;
    completionFiredRef.current = false;

    try {
      const params = {
        pd_ref: Number(formData.inadFisica) / 100,
        pd_fin_ref: Number(formData.inadFinanceira) / 100,
        lgd: Number(formData.lgd) / 100,
        r: Number(formData.interchange) / 100,
        u: Number(formData.utilizacao) / 100,
        l_min: Number(formData.limMin),
        min_clientes: formData.minClientes ? Number(formData.minClientes) : undefined,
        min_volume: formData.minVolume ? Number(formData.minVolume) : undefined,
      };

      let run;
      if (uploadedFile instanceof File) {
        const formData = new FormData();
        formData.append('file', uploadedFile);
        formData.append('parametros', JSON.stringify(params));
        formData.append('base_origem', selectedCsv || uploadedFile.name);
        run = await api.upload('/run/upload', formData);
      } else {
        run = await api.post('/run', {
          usuario_id: userId,
          dataset: 'mock',
          parametros: params,
          base_origem: 'mock',
        });
      }

      paramsRef.current = params;
      setExecutionId(run.execucao_id);
    } catch (err) {
      setError(err.message || 'Erro ao iniciar execução.');
      setIsLoading(false);
    }
  };

  /**
   * Volta uma etapa do formulário ou retorna ao início se já na etapa 1.
   *
   * @returns {void}
   */
  const handleBack = () => {
    if (step === 2) {
      setStep(1);
    } else {
      if (setActiveTab) setActiveTab('inicio');
    }
  };

  /**
   * Cancela a execução em andamento e reseta o estado de carregamento.
   *
   * Solicita ao backend a terminação da task (se houver ID), interrompe o
   * polling pendente e limpa o progresso. Erros na terminação são ignorados,
   * pois a task pode já ter finalizado.
   *
   * @returns {Promise<void>}
   */
  const handleCancelLoading = async () => {
    if (taskIdRef.current) {
      try {
        await api.delete(`/optimize/tasks/${taskIdRef.current}?terminate=true`);
      } catch {
        // Ignore errors; task may have already finished.
      }
    }
    if (pollTimeoutRef.current) clearTimeout(pollTimeoutRef.current);
    setIsLoading(false);
    setProgress(0);
    setExecutionId(null);
    taskIdRef.current = null;
  };

  // Poll execution status
  useEffect(() => {
    if (!isLoading || !executionId) return;

    // Mark this effect instance as the active poller. Any stale poll from a
    // previous effect run checks isActiveRef.current before proceeding and
    // stops immediately when it finds false.
    isActiveRef.current = true;

    /**
     * Consulta o status da execução e atualiza o progresso, reagendando-se.
     *
     * Mapeia o status do backend para a barra de progresso. Ao concluir, fixa
     * 100%, cria a comparação (idempotente) e, após breve atraso, navega para
     * os resultados. Em falha/revogação, exibe o erro e encerra. O guard
     * `isActiveRef` evita que pollers obsoletos continuem após desmontagem.
     *
     * @returns {Promise<void>}
     */
    const poll = async () => {
      if (!isActiveRef.current) return;
      try {
        const exec = await api.get(`/executions/${executionId}`);
        if (!isActiveRef.current) return;

        if (exec.task_id) taskIdRef.current = exec.task_id;

        if (exec.status === 'em_fila') setProgress(15);
        else if (exec.status === 'em_execucao') setProgress(60);
        else if (exec.status === 'concluida') {
          if (completionFiredRef.current) return;
          completionFiredRef.current = true;
          setProgress(100);
          if (pollTimeoutRef.current) clearTimeout(pollTimeoutRef.current);

          // Primary done — fire comparison with idempotency key so the
          // backend rejects any duplicate that might slip through.
          if (paramsRef.current) {
            const capturedExecId = executionId;
            api.post('/comparisons', {
              usuario_id: userId,
              parametros: paramsRef.current,
              base_origem: 'mock',
              base_hash: null,
              primary_execucao_id: capturedExecId,
            }).then((cmp) => {
              onComparisonCreatedRef.current?.(capturedExecId, cmp.comparacao_id);
            }).catch((err) => {
              // 409 with existing comparacao_id means it was already created — still propagate
              if (err?.status === 409 && err?.body?.comparacao_id) {
                onComparisonCreatedRef.current?.(capturedExecId, err.body.comparacao_id);
              }
            });
          }

          setTimeout(() => {
            setIsLoading(false);
            setProgress(0);
            setStep(1);
            onExecutionCompleteRef.current?.(executionId);
            setActiveTabRef.current?.('resultados');
          }, 800);
          return;
        } else if (exec.status === 'falhou' || exec.status === 'revogada') {
          setError(exec.mensagem_erro || `Execução ${exec.status}.`);
          setIsLoading(false);
          return;
        }
      } catch (err) {
        if (!isActiveRef.current) return;
        setError(err.message || 'Erro ao consultar status da execução.');
        setIsLoading(false);
        return;
      }

      if (!isActiveRef.current) return;
      pollTimeoutRef.current = setTimeout(poll, 2000);
    };

    poll();

    return () => {
      isActiveRef.current = false;
      if (pollTimeoutRef.current) clearTimeout(pollTimeoutRef.current);
    };
  }, [isLoading, executionId, userId]);

  // p5.js Animation Effect
  useEffect(() => {
    if (!isLoading || !window.p5) return;

    const sketch = (p) => {
      let angle = 0;
      let particles = [];

      p.setup = () => {
        // Create canvas inside the circle wrapper
        p.createCanvas(100, 100);
        p.angleMode(p.DEGREES);
        
        // Initialize floating money particles
        for (let i = 0; i < 15; i++) {
          particles.push({
            x: p.random(20, 80),
            y: p.random(50, 100),
            speed: p.random(0.5, 1.2),
            size: p.random(3, 6),
            isGold: Math.random() > 0.4,
            opacity: p.random(100, 255)
          });
        }
      };

      p.draw = () => {
        p.clear();

        // 1. Draw floating particles
        for (let part of particles) {
          let col = part.isGold 
            ? p.color(255, 215, 0, part.opacity) // Gold
            : p.color(16, 185, 129, part.opacity); // Green (Cash)
          
          p.fill(col);
          p.noStroke();
          p.ellipse(part.x, part.y, part.size, part.size);
          
          // Animate particle upwards
          part.y -= part.speed;
          part.x += p.sin(p.frameCount * 2 + part.y * 3) * 0.4;
          part.opacity -= 1.8;

          // Recycle particle
          if (part.y < 10 || part.opacity <= 0) {
            part.y = p.random(80, 100);
            part.x = p.random(20, 80);
            part.opacity = p.random(180, 255);
          }
        }

        // 2. Draw spinning gold coin in the center
        p.translate(50, 50);
        let coinWidth = 36 * p.cos(angle);
        
        // Gold Coin Outer Ring
        p.fill(255, 215, 0); // Gold
        p.stroke(218, 165, 32); // Darker Gold
        p.strokeWeight(1.5);
        p.ellipse(0, 0, coinWidth, 36);

        // Dollar sign symbol on the face of the coin
        if (p.abs(coinWidth) > 8) {
          p.noStroke();
          p.fill(139, 90, 0); // Brownish Gold
          p.textSize(16);
          p.textStyle(p.BOLD);
          p.textAlign(p.CENTER, p.CENTER);
          p.text('$', 0, -1);
        }

        angle += 3.5; // Controls spin speed
      };
    };

    // Instantiate p5
    const myP5 = new window.p5(sketch, 'p5-canvas-container');

    return () => {
      myP5.remove();
    };
  }, [isLoading]);

  // Calculate items statuses
  const item1Status = progress >= 30 ? 'completed' : 'active';
  const item2Status = progress >= 65 ? 'completed' : (progress >= 30 ? 'active' : 'pending');
  const item3Status = progress >= 95 ? 'completed' : (progress >= 65 ? 'active' : 'pending');

  const secondsRemaining = Math.max(0, Math.ceil(6 - (progress * 6 / 100)));

  if (isLoading) {
    return (
      <div className="executar-container" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', minHeight: '80vh' }}>
        <div className="loading-card">
          {/* Central p5.js Container */}
          <div className="loading-icon-circle" id="p5-canvas-container">
            {/* The p5 canvas mounts here */}
          </div>

          <h2 className="loading-title">Calculando limites ótimos...</h2>

          {/* Progress Bar */}
          <div className="loading-bar-wrapper">
            <div className="loading-bar-header">
              <span>{progress}%</span>
            </div>
            <div className="loading-bar-bg">
              <div className="loading-bar-fill" style={{ width: `${progress}%` }}></div>
            </div>
            <div className="loading-bar-footer">
              <span>Processando os clientes, isso pode levar alguns minutos</span>
              <span>~{secondsRemaining}s restantes</span>
            </div>
          </div>

          {/* Steps Checklist */}
          <div className="loading-checklist">
            <div className={`checklist-item ${item1Status}`}>
              <span className="checklist-circle">{item1Status === 'completed' ? '✓' : '1'}</span>
              <span>Filtros e elegibilidade aplicados</span>
            </div>
            
            <div className={`checklist-item ${item2Status}`}>
              <span className="checklist-circle">{item2Status === 'completed' ? '✓' : '2'}</span>
              <span>Rentabilidade calculada por cliente</span>
            </div>
            
            <div className={`checklist-item ${item3Status}`}>
              <span className="checklist-circle">{item3Status === 'completed' ? '✓' : '3'}</span>
              <span>Aplicando restrições de inadimplência...</span>
            </div>
          </div>

          {/* Cancel Button */}
          <button 
            type="button" 
            className="loading-cancel-btn"
            onClick={handleCancelLoading}
          >
            Cancelar execução
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="executar-container">
      {error && (
        <div style={{ color: '#EF4444', marginBottom: '16px', padding: '12px 16px', background: '#FEF2F2', borderRadius: '8px' }}>
          {error}
        </div>
      )}

      {/* Steps Progress Indicator */}
      <div className="steps-indicator">
        <div className={`step-item ${step === 1 ? 'active' : 'inactive'}`}>
          <span className="step-circle">1</span>
          <span>Parâmetros de Risco</span>
        </div>
        <div className="steps-divider"></div>
        <div className={`step-item ${step === 2 ? 'active' : 'inactive'}`}>
          <span className="step-circle">2</span>
          <span>Metas de Produção</span>
        </div>
      </div>

      <form onSubmit={handleNext}>
        {step === 1 ? (
          <div>
            <h2 className="form-title">
              Quais são os limites de risco aceitáveis para esta execução?
            </h2>

            <div className="form-group">
              <label className="form-label">Teto de Inadimplência Física</label>
              <input
                type="text"
                className="form-input"
                placeholder=""
                value={formData.inadFisica}
                onChange={(e) => handleInputChange('inadFisica', e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Teto de Inadimplência Financeira</label>
              <input
                type="text"
                className="form-input"
                placeholder=""
                value={formData.inadFinanceira}
                onChange={(e) => handleInputChange('inadFinanceira', e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label">LGD — Perda dado o default</label>
              <input
                type="text"
                className="form-input"
                placeholder=""
                value={formData.lgd}
                onChange={(e) => handleInputChange('lgd', e.target.value)}
              />
            </div>

            {/* Advanced Parameters Accordion */}
            <div className="advanced-accordion">
              <div 
                className="advanced-header" 
                onClick={() => setIsAdvancedOpen(!isAdvancedOpen)}
              >
                <span className={`advanced-arrow ${isAdvancedOpen ? 'open' : ''}`}>▶</span>
                <span>Parâmetros avançados (interchange, utilização, limite mínimo)</span>
              </div>
              
              {isAdvancedOpen && (
                <div className="advanced-content">
                  <div className="form-group">
                    <label className="form-label">Taxa de Interchange Mensal (%)</label>
                    <input
                      type="text"
                      className="form-input"
                      value={formData.interchange}
                      onChange={(e) => handleInputChange('interchange', e.target.value)}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Taxa de Utilização Média (%)</label>
                    <input
                      type="text"
                      className="form-input"
                      value={formData.utilizacao}
                      onChange={(e) => handleInputChange('utilizacao', e.target.value)}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Piso Operacional do Limite (R$)</label>
                    <input
                      type="text"
                      className="form-input"
                      value={formData.limMin}
                      onChange={(e) => handleInputChange('limMin', e.target.value)}
                    />
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : (
          <div>
            <h2 className="form-title">
              Quais são as metas de produção para esta execução?
            </h2>

            <div className="form-group">
              <label className="form-label">Mínimo de Clientes Aprovados</label>
              <input
                type="text"
                className="form-input"
                placeholder=""
                value={formData.minClientes}
                onChange={(e) => handleInputChange('minClientes', e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Volume Financeiro Mínimo Ofertado (R$)</label>
              <input
                type="text"
                className="form-input"
                placeholder=""
                value={formData.minVolume}
                onChange={(e) => handleInputChange('minVolume', e.target.value)}
              />
            </div>

            {/* Redirect Trigger to Advanced Parameters */}
            <div 
              className="advanced-modal-trigger" 
              onClick={() => {
                if (setActiveTab) setActiveTab('ajustes');
              }}
              style={{ cursor: 'pointer' }}
            >
              <span className="info-icon">💡</span>
              <span>Deseja visualizar e simular o impacto financeiro (Balança de Retorno x Perda) e a sensibilidade dos parâmetros antes de executar? Clique aqui para acessar os Parâmetros Avançados.</span>
            </div>
          </div>
        )}

        {/* Buttons Panel */}
        <div className="buttons-panel">
          <button 
            type="button" 
            className="btn btn-cancelar" 
            onClick={handleBack}
          >
            {step === 1 ? '← Cancelar' : '← Voltar'}
          </button>
          
          <button 
            type="submit" 
            className="btn btn-proximo"
          >
            {step === 1 ? 'Próximo →' : 'Executar Solver →'}
          </button>
        </div>
      </form>
    </div>
  );
}

export default Executar;
