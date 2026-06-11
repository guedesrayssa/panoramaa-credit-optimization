import { api, clearAuthToken, setAuthToken } from './api';

const AUTH_STORAGE_KEY = 'panorama_auth_session';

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

export function clearAuthSession() {
  localStorage.removeItem(AUTH_STORAGE_KEY);
  clearAuthToken();
}

export async function loginUser({ email, senha }) {
  const session = await api.post('/auth/login', { email, senha });
  return persistSession(session);
}

export async function registerUser({ nome, email, senha }) {
  const session = await api.post('/auth/register', { nome, email, senha });
  return persistSession(session);
}