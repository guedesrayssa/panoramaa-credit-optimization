/**
 * @file Serviço de autenticação e gerenciamento de sessão.
 *
 * Responsável por:
 * - Persistir e restaurar a sessão do usuário no localStorage
 * - Normalizar o payload de sessão retornado pela API
 * - Sincronizar o token de autenticação com o cliente HTTP (api.js)
 * - Expor as operações de login e registro de usuário
 */
import { api, clearAuthToken, setAuthToken } from './api';

// Chave usada para persistir a sessão de autenticação no localStorage
const AUTH_STORAGE_KEY = 'panorama_auth_session';

/**
 * Valida e normaliza um objeto de sessão de autenticação.
 *
 * Garante que apenas os campos esperados sejam mantidos e aplica um
 * token_type padrão ('bearer') quando ausente.
 *
 * @param {Object} session - Sessão bruta (geralmente vinda da API ou do storage).
 * @param {string} session.access_token - Token de acesso.
 * @param {Object} session.user - Dados do usuário autenticado.
 * @param {string} [session.token_type] - Tipo do token.
 * @returns {Object|null} Sessão normalizada, ou null se inválida/incompleta.
 */
function normalizeSession(session) {
  if (!session || !session.access_token || !session.user) {
    return null;
  }

  return {
    access_token: session.access_token,
    token_type: session.token_type || 'bearer',
    user: session.user,
  };
}

/**
 * Persiste a sessão no localStorage e ativa o token no cliente HTTP.
 *
 * Se a sessão for inválida, limpa qualquer sessão existente.
 *
 * @param {Object} session - Sessão a persistir (será normalizada).
 * @returns {Object|null} A sessão normalizada persistida, ou null se inválida.
 */
function persistSession(session) {
  const normalized = normalizeSession(session);
  if (!normalized) {
    clearAuthSession();
    return null;
  }

  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(normalized));
  setAuthToken(normalized.access_token);
  return normalized;
}

/**
 * Restaura a sessão de autenticação persistida no localStorage.
 *
 * Lê e valida a sessão armazenada; em caso de sucesso, reativa o token no
 * cliente HTTP. Qualquer erro de parsing ou sessão inválida resulta em limpeza.
 *
 * @returns {Object|null} A sessão restaurada e normalizada, ou null se ausente/inválida.
 */
export function restoreAuthSession() {
  try {
    const raw = localStorage.getItem(AUTH_STORAGE_KEY);
    if (!raw) {
      clearAuthToken();
      return null;
    }

    const stored = normalizeSession(JSON.parse(raw));
    if (!stored) {
      clearAuthSession();
      return null;
    }

    setAuthToken(stored.access_token);
    return stored;
  } catch {
    clearAuthSession();
    return null;
  }
}

/**
 * Encerra a sessão: remove do localStorage e limpa o token em memória.
 *
 * @returns {void}
 */
export function clearAuthSession() {
  localStorage.removeItem(AUTH_STORAGE_KEY);
  clearAuthToken();
}

/**
 * Autentica um usuário e persiste a sessão resultante.
 *
 * @param {Object} credentials - Credenciais de login.
 * @param {string} credentials.email - E-mail do usuário.
 * @param {string} credentials.senha - Senha do usuário.
 * @returns {Promise<Object|null>} A sessão autenticada normalizada, ou null se inválida.
 * @throws {Error} Se a requisição de login falhar (ex.: credenciais inválidas).
 */
export async function loginUser({ email, senha }) {
  const session = await api.post('/auth/login', { email, senha });
  return persistSession(session);
}

/**
 * Registra um novo usuário e persiste a sessão resultante.
 *
 * @param {Object} dados - Dados de cadastro.
 * @param {string} dados.nome - Nome do usuário.
 * @param {string} dados.email - E-mail do usuário.
 * @param {string} dados.senha - Senha do usuário.
 * @returns {Promise<Object|null>} A sessão criada e normalizada, ou null se inválida.
 * @throws {Error} Se a requisição de registro falhar (ex.: e-mail já existente).
 */
export async function registerUser({ nome, email, senha }) {
  const session = await api.post('/auth/register', { nome, email, senha });
  return persistSession(session);
}