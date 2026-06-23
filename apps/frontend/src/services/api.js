/**
 * @file Cliente HTTP central da aplicação.
 *
 * Responsável por:
 * - Centralizar a baseURL e os headers de autenticação (Bearer token)
 * - Tratar respostas de erro de forma uniforme (normalizando o payload de erro)
 * - Expor um objeto `api` com métodos de acesso à API de otimização
 *   (get, post, delete, download de arquivos e upload de bases)
 */

// URL base da API; lida do ambiente Vite ou usando o backend local como fallback
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Token de autenticação mantido em memória durante a sessão do app
let authToken = null;

/**
 * Define o token de autenticação usado nas próximas requisições.
 *
 * @param {string} token - Token de acesso (JWT) a ser anexado como Bearer.
 * @returns {void}
 */
export function setAuthToken(token) {
  authToken = token;
}

/**
 * Limpa o token de autenticação em memória.
 *
 * @returns {void}
 */
export function clearAuthToken() {
  authToken = null;
}

/**
 * Retorna o token de autenticação atualmente em memória.
 *
 * @returns {string|null} O token de acesso atual, ou null se não autenticado.
 */
export function getAuthToken() {
  return authToken;
}

/**
 * Monta os headers HTTP padrão, incluindo autenticação quando disponível.
 *
 * @param {Object} [headers={}] - Headers adicionais a mesclar.
 * @returns {Object} Headers combinados com Content-Type e Authorization.
 */
function buildHeaders(headers = {}) {
  return {
    'Content-Type': 'application/json',
    ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
    ...headers,
  };
}

/**
 * Executa uma requisição HTTP autenticada e trata a resposta.
 *
 * Anexa os headers padrão, valida o status da resposta e desserializa o JSON.
 * Em caso de erro, normaliza o corpo de erro da API e anexa status/body ao Error.
 *
 * @param {string} path - Caminho relativo do endpoint (concatenado à baseURL).
 * @param {Object} [options={}] - Opções do fetch (method, body, headers, etc.).
 * @returns {Promise<Object|null>} O corpo JSON da resposta, ou null em 204.
 * @throws {Error} Se a resposta não for ok; o erro carrega `status` e `body`.
 */
async function request(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;
  const { headers: customHeaders, ...fetchOptions } = options;
  const response = await fetch(url, {
    ...fetchOptions,
    headers: buildHeaders(customHeaders),
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    const error = new Error(errorBody.detail || `HTTP ${response.status}`);
    error.status = response.status;
    error.body = errorBody;
    throw error;
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

/**
 * Baixa um recurso binário (arquivo) de um endpoint autenticado.
 *
 * Usado para exportações (CSV/Excel) que retornam um Blob em vez de JSON.
 *
 * @param {string} path - Caminho relativo do endpoint de download.
 * @returns {Promise<Blob>} O conteúdo binário do arquivo.
 * @throws {Error} Se a resposta não for ok; o erro carrega `status` e `body`.
 */
async function download(path) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'GET',
    headers: buildHeaders(),
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    const error = new Error(errorBody.detail || `HTTP ${response.status}`);
    error.status = response.status;
    error.body = errorBody;
    throw error;
  }

  return response.blob();
}

/**
 * Envia um upload multipart (FormData) para um endpoint autenticado.
 *
 * Não define Content-Type manualmente para que o navegador inclua o boundary
 * correto do multipart automaticamente.
 *
 * @param {string} path - Caminho relativo do endpoint de upload.
 * @param {FormData} formData - Dados do formulário (arquivo + campos).
 * @returns {Promise<Object>} O corpo JSON da resposta.
 * @throws {Error} Se a resposta não for ok; o erro carrega `status` e `body`.
 */
async function upload(path, formData) {
  const url = `${API_BASE_URL}${path}`;
  const response = await fetch(url, {
    method: 'POST',
    headers: authToken ? { Authorization: `Bearer ${authToken}` } : {},
    body: formData,
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    const error = new Error(errorBody.detail || `HTTP ${response.status}`);
    error.status = response.status;
    error.body = errorBody;
    throw error;
  }

  return response.json();
}

/**
 * Fachada de acesso à API, agrupando os verbos HTTP e helpers de arquivo.
 *
 * @property {(path: string) => Promise<Object|null>} get - Requisição GET.
 * @property {(path: string, body: Object) => Promise<Object|null>} post - POST com corpo JSON.
 * @property {(path: string) => Promise<Object|null>} delete - Requisição DELETE.
 * @property {(path: string) => Promise<Blob>} download - Download de arquivo (Blob).
 * @property {(path: string, formData: FormData) => Promise<Object>} upload - Upload multipart.
 */
export const api = {
  get: (path) => request(path, { method: 'GET' }),
  post: (path, body) => request(path, { method: 'POST', body: JSON.stringify(body) }),
  delete: (path) => request(path, { method: 'DELETE' }),
  download,
  upload,
};

export { API_BASE_URL };
