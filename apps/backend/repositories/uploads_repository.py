import asyncpg

UPLOAD_COLUMNS = """
    file_id, usuario_id, status, original_filename, content_type, size_bytes,
    storage_bucket, storage_key, file_format, validation_error, created_at, updated_at
"""


class UploadsRepository:
    def __init__(self, connection: asyncpg.Connection):
        self.connection = connection

    async def create_pending(
        self,
        file_id: str,
        usuario_id: int,
        file_name: str,
        content_type: str,
        size_bytes: int,
        storage_bucket: str,
        storage_key: str,
    ) -> dict:
        row = await self.connection.fetchrow(
            f"""
            INSERT INTO uploads (
                file_id,
                usuario_id,
                status,
                original_filename,
                content_type,
                size_bytes,
                storage_bucket,
                storage_key
            )
            VALUES ($1, $2, 'pending', $3, $4, $5, $6, $7)
            RETURNING {UPLOAD_COLUMNS}
            """,
            file_id,
            usuario_id,
            file_name,
            content_type,
            size_bytes,
            storage_bucket,
            storage_key,
        )
        return dict(row)

    async def get(self, file_id: str) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            SELECT {UPLOAD_COLUMNS}
            FROM uploads
            WHERE file_id = $1
            """,
            file_id,
        )
        return dict(row) if row else None

    async def get_for_user(self, file_id: str, usuario_id: int) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            SELECT {UPLOAD_COLUMNS}
            FROM uploads
            WHERE file_id = $1 AND usuario_id = $2
            """,
            file_id,
            usuario_id,
        )
        return dict(row) if row else None

    async def mark_uploaded(
        self,
        file_id: str,
        content_type: str | None,
        size_bytes: int | None,
    ) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            UPDATE uploads
            SET status = 'uploaded',
                content_type = COALESCE($2, content_type),
                size_bytes = COALESCE($3, size_bytes),
                updated_at = NOW()
            WHERE file_id = $1
            RETURNING {UPLOAD_COLUMNS}
            """,
            file_id,
            content_type,
            size_bytes,
        )
        return dict(row) if row else None

    async def mark_validated(
        self,
        file_id: str,
        file_format: str,
    ) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            UPDATE uploads
            SET status = 'validated',
                file_format = $2,
                validation_error = NULL,
                updated_at = NOW()
            WHERE file_id = $1
            RETURNING {UPLOAD_COLUMNS}
            """,
            file_id,
            file_format,
        )
        return dict(row) if row else None

    async def mark_rejected(self, file_id: str, reason: str) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            UPDATE uploads
            SET status = 'rejected',
                validation_error = $2,
                updated_at = NOW()
            WHERE file_id = $1
            RETURNING {UPLOAD_COLUMNS}
            """,
            file_id,
            reason,
        )
        return dict(row) if row else None
