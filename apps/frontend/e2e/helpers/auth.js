/**
 * @file Helpers de autenticação para os testes E2E (Playwright).
 *
 * Todos os helpers assumem que a stack Docker está rodando com:
 *   - Frontend:  http://localhost:5173
 *   - Backend:   http://localhost:8001
 */

export const TEST_USER = {
  nome: 'Playwright Test',
  email: 'playwright_e2e@panorama.test',
  senha: 'Playwright@1234',
};

const API_BASE = 'http://localhost:8001/api/v1';

/**
 * Garante a existência do usuário de teste e retorna sua sessão.
 *
 * Registra o usuário (ignora 409 se já existir), faz login e retorna o
 * objeto de sessão completo.
 *
 * @param {import('@playwright/test').APIRequestContext} request - Contexto de
 *   requisição HTTP do Playwright.
 * @returns {Promise<Object>} Objeto de sessão (inclui o access_token).
 */
export async function ensureTestUser(request) {
  await request.post(`${API_BASE}/auth/register`, { data: TEST_USER });
  const res = await request.post(`${API_BASE}/auth/login`, {
    data: { email: TEST_USER.email, senha: TEST_USER.senha },
  });
  return res.json();
}

/**
 * Injeta a sessão de autenticação no localStorage antes da página carregar,
 * permitindo que os testes pulem o fluxo de login pela interface.
 *
 * @param {import('@playwright/test').Page} page - Página do Playwright.
 * @param {Object} session - Objeto de sessão a ser persistido no localStorage.
 * @returns {Promise<void>} Promise resolvida após registrar o init script.
 */
export async function injectSession(page, session) {
  await page.addInitScript((s) => {
    localStorage.setItem('panorama_auth_session', JSON.stringify(s));
  }, session);
}

/**
 * Atalho que registra/loga o usuário de teste e injeta a sessão em um passo.
 *
 * @param {import('@playwright/test').Page} page - Página do Playwright.
 * @param {import('@playwright/test').APIRequestContext} request - Contexto de
 *   requisição HTTP do Playwright.
 * @returns {Promise<Object>} A sessão autenticada (inclui o access_token).
 *
 * @example
 *   test.beforeEach(async ({ page, request }) => {
 *     await setupAuth(page, request);
 *     await page.goto('/');
 *   });
 */
export async function setupAuth(page, request) {
  const session = await ensureTestUser(request);
  await injectSession(page, session);
  return session;
}
