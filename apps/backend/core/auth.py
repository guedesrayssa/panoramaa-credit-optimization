"""Módulo de autenticação e geração de tokens JWT.

Este módulo é responsável por:
- Hash e verificação de senhas com bcrypt
- Criação e validação de tokens JWT para autenticação
- Gerenciamento de expiração de sessões

Exemplo de uso:
    >>> from auth import hash_password, create_access_token
    >>> hashed = hash_password('minha_senha')
    >>> token = create_access_token({'sub': 'user@example.com'})
"""

from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt

from apps.backend.core.config import get_settings


def hash_password(password: str) -> str:
    """Calcula hash seguro de senha com bcrypt.

    Usa salt com 12 rounds para garantir segurança contra força bruta.

    Args:
        password (str): Senha em texto plano.

    Returns:
        str: Hash bcrypt da senha em formato string.
    """
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Verifica se senha em texto plano corresponde ao hash.

    Usa comparação segura (timing-safe) para evitar timing attacks.

    Args:
        plain (str): Senha em texto plano.
        hashed (str): Hash bcrypt armazenado.

    Returns:
        bool: True se senha corresponde ao hash, False caso contrário.
    """
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def create_access_token(data: dict) -> str:
    """Cria token JWT assinado com credenciais da aplicação.

    Adiciona tempo de expiração e converte claim 'sub' para string.

    Args:
        data (dict): Dados a incluir no token (ex: {'sub': 'user_id'}).

    Returns:
        str: Token JWT codificado e assinado.

    Note:
        Tempo de expiração é configurável em settings.jwt_expiration_minutes.
        Algoritmo padrão é HS256.
    """
    settings = get_settings()
    to_encode = data.copy()
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expiration_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict | None:
    """Decodifica e valida token JWT.

    Retorna None se token é inválido ou expirado.

    Args:
        token (str): Token JWT a validar.

    Returns:
        dict | None: Dicionário com claims do token se válido, None caso contrário.

    Note:
        Exceções JWTError (token expirado, inválido, etc) retornam None.
    """
    settings = get_settings()
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError:
        return None
