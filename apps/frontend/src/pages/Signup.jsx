/**
 * @file Página de cadastro de novo usuário.
 *
 * Responsável por:
 * - Coletar e-mail, senha e confirmação de senha
 * - Validar os campos (preenchimento, coincidência e tamanho mínimo da senha)
 * - Derivar um nome amigável a partir do e-mail
 * - Submeter o registro via serviço de autenticação e tratar erros
 */
import { useState } from 'react';
import { registerUser } from '../services/auth';
import './Signup.css';

// Inline Eye Icons for password visibility toggle
const EyeIcon = () => (
  <svg width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24">
    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
);

const EyeOffIcon = () => (
  <svg width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24">
    <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" />
    <line x1="1" y1="1" x2="23" y2="23" />
  </svg>
);

/**
 * Tela de cadastro de novo usuário.
 *
 * @param {Object} props - Propriedades do componente.
 * @param {(session: Object) => void} props.onLogin - Callback invocado com a sessão após cadastro bem-sucedido.
 * @param {() => void} props.onNavigateToLogin - Callback para navegar à tela de login.
 * @returns {JSX.Element} A página de cadastro renderizada.
 */
function Signup({ onLogin, onNavigateToLogin }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  /**
   * Deriva um nome amigável a partir do trecho local do e-mail.
   *
   * Usa a parte antes do '@', separa por '.', '_', '+' ou '-' e capitaliza
   * cada palavra (ex.: joana.amorim@gmail.com -> "Joana Amorim").
   *
   * @param {string} emailStr - E-mail de origem.
   * @returns {string} Nome formatado, ou 'Novo Usuário' como fallback.
   */
  // Helper to extract a friendly name from email (e.g. joana.amorim@gmail.com -> Joana Amorim)
  const deriveNameFromEmail = (emailStr) => {
    try {
      const parts = emailStr.split('@')[0];
      const nameFormatted = parts
        .split(/[._+-]/)
        .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
        .join(' ');
      return nameFormatted || 'Novo Usuário';
    } catch {
      return 'Novo Usuário';
    }
  };

  /**
   * Processa o envio do formulário de cadastro.
   *
   * Valida preenchimento, coincidência das senhas e tamanho mínimo; deriva o
   * nome a partir do e-mail e registra o usuário via `registerUser`, propagando
   * a sessão ao pai ou exibindo a mensagem de erro.
   *
   * @param {React.FormEvent} e - Evento de submit do formulário.
   * @returns {Promise<void>}
   */
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email || !password || !confirmPassword) {
      setError('Por favor, preencha todos os campos.');
      return;
    }

    if (password !== confirmPassword) {
      setError('As senhas não coincidem.');
      return;
    }

    if (password.length < 6) {
      setError('A senha deve ter no mínimo 6 caracteres.');
      return;
    }

    // Derive name from email
    const derivedName = deriveNameFromEmail(email);

    setIsSubmitting(true);
    try {
      const session = await registerUser({
        nome: derivedName,
        email,
        senha: password,
      });

      setError('');
      onLogin(session);
    } catch (err) {
      setError(err.message || 'Não foi possível criar a conta.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="signup-page-container">
      {/* Illustration Area */}
      <div className="signup-illustration-side">
        <div className="signup-glow-overlay" />
        <img
          src="/signup_illustration.jpg"
          alt="Signup Illustration"
          className="signup-illustration-image"
        />
      </div>

      {/* Form Area */}
      <div className="signup-form-side">
        <div className="signup-form-wrapper">
          <h1 className="signup-title">Criar Conta</h1>
          
          <form onSubmit={handleSubmit}>
            {error && <div className="signup-error-message">{error}</div>}

            <div className="signup-form-group">
              <label className="signup-label">Seu Email</label>
              <div className="signup-input-container">
                <input
                  type="email"
                  className="signup-input"
                  placeholder="Contato@gmail.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>
            </div>

            <div className="signup-form-group">
              <label className="signup-label">Sua Senha</label>
              <div className="signup-input-container">
                <input
                  type={showPassword ? 'text' : 'password'}
                  className="signup-input"
                  placeholder="Senha@1234123"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <button
                  type="button"
                  className="signup-password-toggle"
                  onClick={() => setShowPassword(!showPassword)}
                >
                  {showPassword ? <EyeOffIcon /> : <EyeIcon />}
                </button>
              </div>
            </div>

            <div className="signup-form-group">
              <label className="signup-label">Confirmar Senha</label>
              <div className="signup-input-container">
                <input
                  type={showConfirmPassword ? 'text' : 'password'}
                  className="signup-input"
                  placeholder="Senha@1234123"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                />
                <button
                  type="button"
                  className="signup-password-toggle"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                >
                  {showConfirmPassword ? <EyeOffIcon /> : <EyeIcon />}
                </button>
              </div>
            </div>

            <div className="signup-buttons-row">
              <button
                type="button"
                className="signup-btn signup-btn-secondary"
                onClick={onNavigateToLogin}
              >
                Login
              </button>
              
              <button
                type="submit"
                className="signup-btn signup-btn-primary"
                disabled={isSubmitting}
              >
                {isSubmitting ? 'Criando...' : 'Criar Conta'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default Signup;
