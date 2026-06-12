/**
 * Test helpers for authentication.
 *
 * All helpers assume the Docker stack is running with:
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
 * Registers the test user (ignores 409 if already exists), then
 * performs a login and returns the full session object.
 */
export async function ensureTestUser(request) {
  await request.post(`${API_BASE}/auth/register`, { data: TEST_USER });
  const res = await request.post(`${API_BASE}/auth/login`, {
    data: { email: TEST_USER.email, senha: TEST_USER.senha },
  });
  return res.json();
}

/**
 * Injects the auth session into localStorage before the page loads,
 * so tests can skip the login UI flow.
 */
export async function injectSession(page, session) {
  await page.addInitScript((s) => {
    localStorage.setItem('panorama_auth_session', JSON.stringify(s));
  }, session);
}

/**
 * Convenience: register / login and inject in one step.
 * Usage:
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
