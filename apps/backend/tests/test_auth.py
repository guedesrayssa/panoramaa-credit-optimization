"""Testes dos fluxos de autenticação (tokens JWT, registro e login).

Verificam:
- Round-trip de criação/decodificação de token JWT.
- Endpoint de registro retornando token bearer e dados do usuário.
- Endpoint de login com credenciais válidas.
- Proteção de rotas exigindo token bearer válido.
"""

from datetime import datetime, timezone

from apps.backend.core.auth import create_access_token, decode_access_token, hash_password


def test_access_token_roundtrip_preserves_subject():
    """Verifica que codificar e decodificar um token preserva o subject e define expiração futura."""
    token = create_access_token({"sub": 42})

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "42"
    assert "exp" in payload
    assert datetime.fromtimestamp(payload["exp"], tz=timezone.utc) > datetime.now(timezone.utc)


def test_register_returns_bearer_token_and_user(client, monkeypatch):
    """Verifica que o registro de um novo usuário retorna 201 com token bearer e dados do usuário."""
    monkeypatch.setattr("apps.backend.routers.auth.hash_password", lambda password: "hash-do-teste")

    async def _get_by_email(self, email):
        """Repositório simulado: e-mail ainda não cadastrado."""
        return None

    async def _create(self, nome, email, senha_hash):
        """Repositório simulado: valida os dados recebidos e retorna o usuário criado."""
        assert nome == "Maria"
        assert email == "maria@example.com"
        assert senha_hash != "segredo123"
        return {
            "usuario_id": 1,
            "nome": nome,
            "email": email,
            "criado_em": "2026-06-09T00:00:00Z",
        }

    monkeypatch.setattr("apps.backend.repositories.user_repository.UserRepository.get_by_email", _get_by_email)
    monkeypatch.setattr("apps.backend.repositories.user_repository.UserRepository.create", _create)

    response = client.post(
        "/api/v1/auth/register",
        json={
            "nome": "Maria",
            "email": "maria@example.com",
            "senha": "segredo123",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["usuario_id"] == 1
    assert decode_access_token(body["access_token"])["sub"] == "1"


def test_login_returns_bearer_token_for_valid_credentials(client, monkeypatch):
    """Verifica que o login com credenciais válidas retorna 200 com token bearer e dados do usuário."""
    monkeypatch.setattr("apps.backend.routers.auth.verify_password", lambda plain, hashed: True)
    senha_hash = "hash-do-teste"

    async def _get_by_email_with_password(self, email):
        """Repositório simulado: retorna usuário com senha hash para validação de login."""
        return {
            "usuario_id": 7,
            "nome": "João",
            "email": "joao@example.com",
            "senha_hash": senha_hash,
            "criado_em": "2026-06-09T00:00:00Z",
        }

    monkeypatch.setattr(
        "apps.backend.repositories.user_repository.UserRepository.get_by_email_with_password",
        _get_by_email_with_password,
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "joao@example.com",
            "senha": "senha-real",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["usuario_id"] == 7
    assert decode_access_token(body["access_token"])["sub"] == "7"


def test_protected_route_accepts_valid_bearer_token(client, monkeypatch):
    """Verifica que uma rota protegida aceita token bearer válido e retorna os dados do usuário."""
    async def _get(self, usuario_id):
        """Repositório simulado: retorna o usuário pelo ID informado."""
        return {
            "usuario_id": usuario_id,
            "nome": "Ana",
            "email": "ana@example.com",
            "criado_em": "2026-06-09T00:00:00Z",
        }

    monkeypatch.setattr("apps.backend.repositories.user_repository.UserRepository.get", _get)

    token = create_access_token({"sub": 99})

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["usuario_id"] == 99
    assert body["email"] == "ana@example.com"


def test_protected_route_rejects_invalid_bearer_token(client):
    """Verifica que uma rota protegida rejeita token bearer inválido com 401."""
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer token-invalido"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Token inválido ou expirado."