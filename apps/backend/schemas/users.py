"""Módulo de schemas Pydantic para usuários e autenticação.

Este módulo é responsável por:
- Definir o payload de criação de usuário (request)
- Representar os dados públicos de um usuário (response)
- Definir o payload de login e a resposta com token de acesso

Os modelos aqui definidos cobrem os fluxos de request/response dos recursos
de usuários e autenticação, incluindo a normalização e validação de e-mail.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserCreate(BaseModel):
    """Payload de criação de um usuário.

    Modelo de request com os dados necessários para registrar um novo
    usuário.

    Attributes:
        nome (str): Nome do usuário (entre 1 e 120 caracteres).
        email (str): E-mail do usuário (entre 3 e 255 caracteres).
        senha (str): Senha em texto plano (entre 6 e 128 caracteres).
    """

    nome: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=255)
    senha: str = Field(min_length=6, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        """Normaliza e valida o e-mail informado.

        Remove espaços, converte para minúsculas e verifica a presença de um
        '@' em posição válida.

        Args:
            value (str): E-mail informado pelo usuário.

        Returns:
            str: E-mail normalizado (sem espaços e em minúsculas).

        Raises:
            ValueError: Se o e-mail não contiver '@' ou estiver em formato
                inválido (iniciando ou terminando com '@').
        """
        normalized = value.strip().lower()
        if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
            raise ValueError("E-mail inválido")
        return normalized


class UserResponse(BaseModel):
    """Representação pública dos dados de um usuário.

    Modelo de response com os dados de um usuário, sem informações
    sensíveis como a senha.

    Attributes:
        usuario_id (int): Identificador do usuário.
        nome (str): Nome do usuário.
        email (str): E-mail do usuário.
        criado_em (datetime): Momento de criação do usuário.
    """

    model_config = ConfigDict(from_attributes=True)

    usuario_id: int
    nome: str
    email: str
    criado_em: datetime


class AuthLogin(BaseModel):
    """Payload de login de um usuário.

    Modelo de request com as credenciais usadas para autenticação.

    Attributes:
        email (str): E-mail do usuário (entre 3 e 255 caracteres).
        senha (str): Senha em texto plano (entre 1 e 128 caracteres).
    """

    email: str = Field(min_length=3, max_length=255)
    senha: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        """Normaliza e valida o e-mail informado no login.

        Remove espaços, converte para minúsculas e verifica a presença de
        '@'.

        Args:
            value (str): E-mail informado pelo usuário.

        Returns:
            str: E-mail normalizado (sem espaços e em minúsculas).

        Raises:
            ValueError: Se o e-mail não contiver '@'.
        """
        normalized = value.strip().lower()
        if "@" not in normalized:
            raise ValueError("E-mail inválido")
        return normalized


class AuthTokenResponse(BaseModel):
    """Resposta de autenticação com token de acesso.

    Modelo de response retornado após login bem-sucedido, contendo o token
    JWT e os dados do usuário autenticado.

    Attributes:
        access_token (str): Token JWT de acesso.
        token_type (str): Tipo do token. Padrão é 'bearer'.
        user (UserResponse): Dados públicos do usuário autenticado.
    """

    access_token: str
    token_type: str = "bearer"
    user: UserResponse
