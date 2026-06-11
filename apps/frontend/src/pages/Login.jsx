import { useState } from 'react';
import { loginUser } from '../services/auth';
import './Login.css';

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

function Login({ onLogin, onNavigateToSignup }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email || !password) {
      setError('Por favor, preencha todos os campos.');
      return;
    }

    setIsSubmitting(true);
    try {
      const session = await loginUser({ email, senha: password });
      setError('');
      onLogin(session);
    } catch (err) {
      setError(err.message || 'Credenciais inválidas.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="login-page-container">
      {/* Form Area */}
      <div className="login-form-side">
        <div className="login-form-wrapper">
          <h1 className="login-title">Login</h1>
          
          <form onSubmit={handleSubmit}>
            {error && <div className="login-error-message">{error}</div>}

            <div className="login-form-group">
              <label className="login-label">Seu Email</label>
              <div className="login-input-container">
                <input
                  type="email"
                  className="login-input"
                  placeholder="Contato@gmail.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>
            </div>

            <div className="login-form-group">
              <label className="login-label">Sua Senha</label>
              <div className="login-input-container">
                <input
                  type={showPassword ? 'text' : 'password'}
                  className="login-input"
                  placeholder="Senha@1234123"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <button
                  type="button"
                  className="login-password-toggle"
                  onClick={() => setShowPassword(!showPassword)}
                >
                  {showPassword ? <EyeOffIcon /> : <EyeIcon />}
                </button>
              </div>
            </div>

            <div className="login-buttons-row">
              <button
                type="button"
                className="login-btn login-btn-secondary"
                onClick={onNavigateToSignup}
              >
                Criar Conta
              </button>
              
              <button
                type="submit"
                className="login-btn login-btn-primary"
                disabled={isSubmitting}
              >
                {isSubmitting ? 'Entrando...' : 'Entrar'}
              </button>
            </div>
          </form>
        </div>
      </div>

      {/* Illustration Area */}
      <div className="login-illustration-side">
        <div className="login-glow-overlay" />
        <img
          src="/login_illustration.jpg"
          alt="Login Illustration"
          className="login-illustration-image"
        />
      </div>
    </div>
  );
}

export default Login;
