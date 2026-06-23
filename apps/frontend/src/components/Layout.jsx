/**
 * @file Estrutura (template) principal do workspace autenticado.
 *
 * Responsável por:
 * - Compor a barra lateral (Sidebar), o cabeçalho do workspace e a área de conteúdo
 * - Exibir o título da página conforme a aba ativa
 * - Oferecer o seletor de base (CSV) e o fluxo de upload de nova base via modal
 */
import { useState } from 'react';
import { api } from '../services/api';
import Sidebar from './Sidebar';
import './Layout.css';

const UploadIcon = () => (
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="upload-btn-icon">
    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
    <polyline points="17 8 12 3 7 8" />
    <line x1="12" y1="3" x2="12" y2="15" />
  </svg>
);

const CheckIcon = () => (
  <svg viewBox="0 0 24 24" width="10" height="10" fill="none" stroke="#10B981" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" className="check-success-icon">
    <polyline points="20 6 9 17 4 12" />
  </svg>
);

/**
 * Template visual do workspace autenticado.
 *
 * Renderiza a sidebar, o cabeçalho (título da aba, seletor de base e botão de
 * upload) e a área de conteúdo dinâmico (children). Gerencia internamente o
 * estado do modal de upload de CSV em duas etapas (seleção e confirmação).
 *
 * @param {Object} props - Propriedades do componente.
 * @param {string} props.activeTab - Aba ativa, usada para definir o título da página.
 * @param {(tab: string) => void} props.setActiveTab - Callback para trocar a aba ativa.
 * @param {Object} [props.user] - Usuário autenticado (repassado à Sidebar).
 * @param {() => void} [props.onLogout] - Callback de logout (repassado à Sidebar).
 * @param {Array<{value: string, label: string}>} props.csvOptions - Opções de base disponíveis no seletor.
 * @param {string} props.selectedCsv - Valor da base atualmente selecionada.
 * @param {(value: string) => void} props.onSelectedCsvChange - Callback ao trocar a base selecionada.
 * @param {boolean} props.isCsvUploaded - Indica se já houve upload bem-sucedido (exibe badge).
 * @param {(fileName: string, file: File) => void} props.onUploadSuccess - Callback ao confirmar o upload.
 * @param {React.ReactNode} props.children - Conteúdo da página a renderizar na área principal.
 * @returns {JSX.Element} O layout renderizado.
 */
function Layout({ activeTab, setActiveTab, user, onLogout, csvOptions, selectedCsv, onSelectedCsvChange, isCsvUploaded, onUploadSuccess, children }) {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [uploadStep, setUploadStep] = useState(1);
  const [fileName, setFileName] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState('');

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
          <div className="header-actions">
            <label className="csv-select-wrapper">
              <span className="csv-select-label">Modelo</span>
              <select
                className="csv-select"
                value={selectedCsv}
                onChange={(event) => onSelectedCsvChange(event.target.value)}
                aria-label="Selecionar CSV da safra"
              >
                {csvOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>
            <button 
              type="button" 
              className={`header-upload-btn ${isCsvUploaded ? 'uploaded' : ''}`}
              onClick={() => {
                setUploadStep(1);
                setFileName('');
                setSelectedFile(null);
                setUploadError('');
                setIsModalOpen(true);
              }}
              title="Subir nova base CSV"
            >
              <UploadIcon />
              {isCsvUploaded && <span className="upload-badge"><CheckIcon /></span>}
            </button>
          </div>
        </header>

        {/* Dynamic Page Content */}
        <section className="workspace-content">
          {children}
        </section>
      </main>

      {/* Upload CSV Modal */}
      {isModalOpen && (
        <div className="executar-modal-overlay">
          <div className="executar-modal-card" style={{ maxWidth: '440px' }}>
            <div className="executar-modal-header">
              <h3>Suba seus dados</h3>
              <button 
                type="button" 
                className="close-btn" 
                onClick={() => setIsModalOpen(false)}
              >
                ✕
              </button>
            </div>
            
            {uploadStep === 1 ? (
              <div className="executar-modal-body" style={{ textAlign: 'center', padding: '36px 24px' }}>
                <div 
                  className="upload-dropzone"
                  onClick={() => document.getElementById('csv-file-input').click()}
                  style={{
                    border: '2px dashed #CBD5E1',
                    borderRadius: '12px',
                    padding: '32px 20px',
                    backgroundColor: '#F8FAFC',
                    cursor: 'pointer',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: '12px',
                    transition: 'border-color 0.2s'
                  }}
                >
                  <div style={{ fontSize: '2.5rem', color: '#64748B' }}>📤</div>
                  <span style={{ fontWeight: '600', color: '#0F172A' }}>
                    {fileName || 'Suba seu CSV'}
                  </span>
                  <span style={{ fontSize: '0.8rem', color: '#94A3B8' }}>
                    Arraste ou clique para selecionar o arquivo
                  </span>
                  <input
                    type="file"
                    id="csv-file-input"
                    accept=".csv,.parquet"
                    style={{ display: 'none' }}
                    onChange={(e) => {
                      if (e.target.files && e.target.files[0]) {
                        setFileName(e.target.files[0].name);
                        setSelectedFile(e.target.files[0]);
                        setUploadError('');
                      }
                    }}
                  />
                </div>
                
                <div style={{
                  marginTop: '16px',
                  padding: '10px 14px',
                  background: '#FFFBEB',
                  border: '1px solid #FCD34D',
                  borderRadius: '8px',
                  fontSize: '0.78rem',
                  color: '#92400E',
                  lineHeight: '1.5',
                  textAlign: 'left',
                }}>
                  <strong>⚠ Atenção:</strong> safras muito grandes podem levar <strong>mais de 20 minutos</strong> para serem processadas. O limite de upload é de <strong>300 MB</strong> — use o formato Parquet para arquivos maiores.
                </div>

                {uploadError && (
                  <div style={{ color: '#EF4444', marginTop: '12px', fontSize: '0.9rem' }}>
                    {uploadError}
                  </div>
                )}

                <div style={{ marginTop: '16px', display: 'flex', gap: '12px', justifyContent: 'center' }}>
                  <button
                    type="button"
                    className="modal-btn modal-btn-secondary"
                    onClick={() => setIsModalOpen(false)}
                  >
                    Voltar
                  </button>
                  <button
                    type="button"
                    className="modal-btn modal-btn-primary"
                    disabled={!fileName}
                    onClick={() => {
                      if (!selectedFile) return;
                      if (onUploadSuccess) {
                        onUploadSuccess(selectedFile.name, selectedFile);
                      }
                      setUploadStep(2);
                    }}
                  >
                    Confirmar
                  </button>
                </div>
              </div>
            ) : (
              <div className="executar-modal-body" style={{ textAlign: 'center', padding: '48px 24px' }}>
                <div style={{ 
                  width: '64px', 
                  height: '64px', 
                  borderRadius: '50%', 
                  backgroundColor: '#DCFCE7', 
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center',
                  margin: '0 auto 20px auto',
                  fontSize: '2rem'
                }}>
                  ✅
                </div>
                <h4 style={{ margin: '0 0 8px 0', fontSize: '1.25rem', color: '#0F172A', fontWeight: '700' }}>
                  CSV salvo com sucesso!
                </h4>
                <p style={{ margin: '0 0 28px 0', fontSize: '0.9rem', color: '#64748B' }}>
                  O arquivo <strong>{fileName}</strong> foi integrado com sucesso à sessão atual.
                </p>
                <button 
                  type="button" 
                  className="modal-btn modal-btn-primary"
                  onClick={() => setIsModalOpen(false)}
                  style={{ minWidth: '160px' }}
                >
                  Fechar
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default Layout;
