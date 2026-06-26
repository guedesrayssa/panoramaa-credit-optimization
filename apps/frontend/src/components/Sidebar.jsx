/**
 * @file Barra lateral de navegação principal da aplicação.
 *
 * Responsável por:
 * - Renderizar a marca, o menu de navegação e o rodapé de perfil
 * - Destacar a aba ativa e disparar a troca de aba
 * - Exibir as iniciais do usuário e a ação de logout
 */
import './Sidebar.css';

// SVG Icons defined as inline components for ease of use and high performance
const HomeIcon = () => (
  <svg className="menu-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
    <polyline points="9 22 9 12 15 12 15 22" />
  </svg>
);

const ExecutarIcon = () => (
  <svg className="menu-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="12" cy="12" r="10" />
    <polygon points="10 8 16 12 10 16 10 8" />
  </svg>
);

const ResultadosIcon = () => (
  <svg className="menu-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="18" y1="20" x2="18" y2="10" />
    <line x1="12" y1="20" x2="12" y2="4" />
    <line x1="6" y1="20" x2="6" y2="14" />
  </svg>
);

const CenariosIcon = () => (
  <svg className="menu-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <rect x="2" y="9" width="12" height="13" rx="2" ry="2" />
    <path d="M22 15V5a2 2 0 0 0-2-2H10a2 2 0 0 0-2 2v2" />
  </svg>
);

const AjustesIcon = () => (
  <svg className="menu-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="4" y1="21" x2="4" y2="14" />
    <line x1="4" y1="10" x2="4" y2="3" />
    <line x1="12" y1="21" x2="12" y2="12" />
    <line x1="12" y1="8" x2="12" y2="3" />
    <line x1="20" y1="21" x2="20" y2="16" />
    <line x1="20" y1="12" x2="20" y2="3" />
    <line x1="2" y1="14" x2="6" y2="14" />
    <line x1="10" y1="8" x2="14" y2="8" />
    <line x1="18" y1="16" x2="22" y2="16" />
  </svg>
);

/**
 * Barra lateral de navegação principal.
 *
 * Renderiza os links de navegação, destaca a rota/aba ativa e exibe o bloco
 * de perfil com as iniciais do usuário e o botão de logout.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {string} props.activeTab - Identificador da aba atualmente ativa.
 * @param {(tab: string) => void} props.setActiveTab - Callback para trocar a aba ativa.
 * @param {Object} [props.user] - Usuário autenticado (usado para nome/iniciais).
 * @param {() => void} [props.onLogout] - Callback de logout; o botão só aparece se fornecido.
 * @returns {JSX.Element} A barra lateral renderizada.
 */
function Sidebar({ activeTab, setActiveTab, user, onLogout }) {
  const name = user?.nome || user?.name || 'Joana Amorim';
  const initials = name
    .split(' ')
    .map(n => n[0])
    .join('')
    .substring(0, 2)
    .toUpperCase();
  const menuItems = [
    { id: 'inicio', label: 'Início', icon: <HomeIcon /> },
    { id: 'executar', label: 'Nova Execução', icon: <ExecutarIcon /> },
    { id: 'resultados', label: 'Resultados', icon: <ResultadosIcon /> },
    { id: 'cenarios', label: 'Cenários', icon: <CenariosIcon /> },
    { id: 'ajustes', label: 'Visualização', icon: <AjustesIcon /> },
  ];

  return (
    <aside className="panorama-sidebar">
      {/* Brand Header */}
      <div className="sidebar-brand">
        <h1 className="brand-title">PANORAMA</h1>
        <span className="brand-subtitle">Credit Optimizer</span>
      </div>

      {/* Navigation Menu */}
      <nav className="sidebar-menu">
        <ul>
          {menuItems.map((item) => {
            const isClickable = item.id === 'inicio' || item.id === 'executar' || item.id === 'resultados' || item.id === 'cenarios' || item.id === 'ajustes';
            return (
              <li key={item.id}>
                <button
                  type="button"
                  className={`menu-button ${activeTab === item.id ? 'active' : ''}`}
                  onClick={() => {
                    if (isClickable) setActiveTab(item.id);
                  }}
                  style={{
                    opacity: isClickable ? 1 : 0.52,
                    cursor: isClickable ? 'pointer' : 'default'
                  }}
                >
                  {item.icon}
                  <span className="menu-label">{item.label}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* Profile Footer */}
      <div className="sidebar-profile">
        <div className="profile-avatar">{initials}</div>
        <div className="profile-info">
          <span className="profile-name">{name}</span>
          {onLogout && (
            <button 
              type="button" 
              className="profile-logout-btn" 
              onClick={onLogout}
              title="Sair da conta"
            >
              Sair da conta
            </button>
          )}
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
