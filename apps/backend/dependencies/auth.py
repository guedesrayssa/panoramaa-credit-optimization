"""Módulo de dependências de autenticação para rotas FastAPI.

Este módulo é responsável por:
- Extrair e validar o token Bearer das requisições
- Decodificar o token JWT e identificar o usuário autenticado
- Recuperar o usuário correspondente no banco de dados

Exemplo de uso:
    >>> from fastapi import Depends
    >>> from apps.backend.dependencies.auth import get_current_user
    >>> async def rota(user = Depends(get_current_user)):
    ...     return user
"""

import asyncpg
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from apps.backend.core.auth import decode_access_token
from apps.backend.core.database import get_connection
from apps.backend.repositories.user_repository import UserRepository

_security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_security),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Resolve o usuário autenticado a partir do token Bearer da requisição.

    Decodifica e valida o token JWT, extrai o identificador do usuário do claim
    'sub', converte-o para inteiro e busca o usuário correspondente no banco de
    dados.

    Args:
        credentials (HTTPAuthorizationCredentials): Credenciais Bearer extraídas
            do cabeçalho Authorization. Injetadas via Depends.
        connection (asyncpg.Connection): Conexão com o banco de dados obtida do
            pool. Injetada via Depends.

    Returns:
        dict: Registro do usuário autenticado.

    Raises:
        HTTPException: Status 401 se o token for inválido ou expirado, se o
            usuário não puder ser identificado a partir do claim 'sub' ou se o
            usuário não for encontrado no banco de dados.
    """
    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado.",
        )

    usuario_id = payload.get("sub")
    if usuario_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido: usuário não identificado.",
        )

    try:
        usuario_id = int(usuario_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido: usuário não identificado.",
        )

    user = await UserRepository(connection).get(usuario_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado.",
        )

    return user
