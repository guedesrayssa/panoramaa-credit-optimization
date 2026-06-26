"""Módulo de acesso a dados de usuários.

Este módulo é responsável por:
- Persistir usuários na tabela ``usuarios`` (nome, email e hash de senha)
- Consultar usuários por ID ou por email
- Recuperar o hash de senha para o fluxo de autenticação

As consultas públicas (``create``, ``get``, ``get_by_email``) nunca expõem o
campo ``senha_hash``; apenas ``get_by_email_with_password`` o retorna, para uso
restrito na verificação de credenciais.
"""

import asyncpg


class UserRepository:
    """Repositório de persistência e consulta de usuários.

    Encapsula o acesso à tabela ``usuarios``, oferecendo criação e consultas
    por ID e por email, com uma variante que inclui o hash de senha para
    autenticação.

    Attributes:
        connection (asyncpg.Connection): Conexão ativa com o banco usada para
            executar as consultas e mutações.
    """

    def __init__(self, connection: asyncpg.Connection):
        """Inicializa o repositório com uma conexão de banco.

        Args:
            connection (asyncpg.Connection): Conexão asyncpg ativa que será
                usada por todos os métodos da instância.
        """
        self.connection = connection

    async def create(self, nome: str, email: str, senha_hash: str) -> dict:
        """Cria um novo usuário e retorna seus dados públicos.

        Insere o usuário na tabela ``usuarios`` e devolve os campos não
        sensíveis (sem o hash de senha).

        Args:
            nome (str): Nome do usuário.
            email (str): Email do usuário.
            senha_hash (str): Hash da senha já calculado (ex.: bcrypt).

        Returns:
            dict: Dicionário com ``usuario_id``, ``nome``, ``email`` e
            ``criado_em`` do usuário recém-criado.
        """
        row = await self.connection.fetchrow(
            """
            INSERT INTO usuarios (nome, email, senha_hash)
            VALUES ($1, $2, $3)
            RETURNING usuario_id, nome, email, criado_em
            """,
            nome,
            email,
            senha_hash,
        )
        return dict(row)

    async def get(self, usuario_id: int) -> dict | None:
        """Obtém um usuário pelo seu ID.

        Consulta a tabela ``usuarios`` retornando apenas os campos públicos
        (sem o hash de senha).

        Args:
            usuario_id (int): ID do usuário a consultar.

        Returns:
            dict | None: Dicionário com os dados públicos do usuário, ou None
            se não existir.
        """
        row = await self.connection.fetchrow(
            """
            SELECT usuario_id, nome, email, criado_em
            FROM usuarios
            WHERE usuario_id = $1
            """,
            usuario_id,
        )
        return dict(row) if row else None

    async def get_by_email(self, email: str) -> dict | None:
        """Obtém um usuário pelo email.

        Consulta a tabela ``usuarios`` retornando apenas os campos públicos
        (sem o hash de senha). O email é normalizado para minúsculas antes da
        busca, garantindo correspondência case-insensitive.

        Args:
            email (str): Email do usuário a consultar.

        Returns:
            dict | None: Dicionário com os dados públicos do usuário, ou None
            se não existir.
        """
        row = await self.connection.fetchrow(
            """
            SELECT usuario_id, nome, email, criado_em
            FROM usuarios
            WHERE email = $1
            """,
            email.lower(),
        )
        return dict(row) if row else None

    async def get_by_email_with_password(self, email: str) -> dict | None:
        """Obtém um usuário pelo email incluindo o hash de senha.

        Variante de ``get_by_email`` que também retorna ``senha_hash``, para
        uso exclusivo no fluxo de autenticação (verificação de credenciais). O
        email é normalizado para minúsculas antes da busca.

        Args:
            email (str): Email do usuário a consultar.

        Returns:
            dict | None: Dicionário com os dados do usuário incluindo
            ``senha_hash``, ou None se não existir.
        """
        row = await self.connection.fetchrow(
            """
            SELECT usuario_id, nome, email, senha_hash, criado_em
            FROM usuarios
            WHERE email = $1
            """,
            email.lower(),
        )
        return dict(row) if row else None
