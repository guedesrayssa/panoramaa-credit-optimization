import asyncpg


class UserRepository:
    def __init__(self, connection: asyncpg.Connection):
        self.connection = connection

    async def create(self, nome: str, email: str, senha_hash: str) -> dict:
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
        row = await self.connection.fetchrow(
            """
            SELECT usuario_id, nome, email, senha_hash, criado_em
            FROM usuarios
            WHERE email = $1
            """,
            email.lower(),
        )
        return dict(row) if row else None
