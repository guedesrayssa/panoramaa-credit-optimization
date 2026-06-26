"""Router de autenticação de usuários.

Este módulo é responsável por:
- Expor o endpoint de cadastro de novos usuários (POST /auth/register)
- Expor o endpoint de login com e-mail e senha (POST /auth/login)
- Emitir tokens JWT de acesso após cadastro ou autenticação bem-sucedida

Os endpoints retornam um token JWT (claim 'sub' com o usuario_id) junto dos
dados públicos do usuário, conforme o schema AuthTokenResponse.
"""

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status

from apps.backend.core.auth import create_access_token, hash_password, verify_password
from apps.backend.core.database import get_connection
from apps.backend.repositories.user_repository import UserRepository
from apps.backend.schemas.users import AuthLogin, AuthTokenResponse, UserCreate, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: UserCreate,
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Cadastra um novo usuário e retorna um token de acesso.

    Valida que o e-mail ainda não está em uso, armazena a senha como hash
    bcrypt e emite um token JWT para o usuário recém-criado.

    Args:
        payload (UserCreate): Dados de cadastro (nome, e-mail e senha em texto plano).
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dicionário com access_token, token_type ('bearer') e os dados do
            usuário criado, compatível com AuthTokenResponse.

    Raises:
        HTTPException: 409 (CONFLICT) se o e-mail informado já estiver cadastrado.
    """
    repo = UserRepository(connection)

    existing = await repo.get_by_email(payload.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="E-mail já cadastrado.",
        )

    senha_hash = hash_password(payload.senha)
    user = await repo.create(payload.nome, payload.email, senha_hash)

    token = create_access_token({"sub": user["usuario_id"]})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
    }


@router.post("/login", response_model=AuthTokenResponse)
async def login(
    payload: AuthLogin,
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Autentica um usuário por e-mail e senha e retorna um token de acesso.

    Busca o usuário pelo e-mail e verifica a senha contra o hash armazenado
    usando comparação timing-safe. Em caso de sucesso, emite um token JWT.

    Args:
        payload (AuthLogin): Credenciais de login (e-mail e senha em texto plano).
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dicionário com access_token, token_type ('bearer') e os dados
            públicos do usuário autenticado, compatível com AuthTokenResponse.

    Raises:
        HTTPException: 401 (UNAUTHORIZED) se o e-mail não existir ou a senha
            não corresponder ao hash armazenado.
    """
    repo = UserRepository(connection)

    user = await repo.get_by_email_with_password(payload.email)
    if not user or not verify_password(payload.senha, user["senha_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha inválidos.",
        )

    token = create_access_token({"sub": user["usuario_id"]})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "usuario_id": user["usuario_id"],
            "nome": user["nome"],
            "email": user["email"],
            "criado_em": user["criado_em"],
        },
    }
