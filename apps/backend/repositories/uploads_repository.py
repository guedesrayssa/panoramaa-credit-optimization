"""Módulo de acesso a dados de uploads de arquivos.

Este módulo é responsável por:
- Persistir metadados de uploads de arquivos na tabela ``uploads`` (nome,
  content-type, tamanho, bucket e chave de armazenamento)
- Gerenciar o ciclo de vida do upload por meio do campo ``status``:
  ``pending`` -> ``uploaded`` -> ``validated`` ou ``rejected``
- Consultar um upload por ID (geral ou restrito ao usuário dono)

Os arquivos em si residem no storage de objetos; aqui persiste-se apenas a
referência (``storage_bucket`` / ``storage_key``) e o estado do processamento.
"""

import asyncpg

# Colunas de upload retornadas pelas consultas e cláusulas RETURNING;
# centralizadas para manter o mesmo conjunto de campos em todas as operações.
UPLOAD_COLUMNS = """
    file_id, usuario_id, status, original_filename, content_type, size_bytes,
    storage_bucket, storage_key, file_format, validation_error, created_at, updated_at
"""


class UploadsRepository:
    """Repositório de persistência e consulta de uploads de arquivos.

    Encapsula o acesso à tabela ``uploads``, controlando a criação do registro
    pendente e as transições de status (uploaded, validated, rejected), além
    das consultas por ID.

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
        """Cria o registro de um upload no estado pendente.

        Insere o metadado do arquivo com status ``'pending'`` e a referência
        de armazenamento (bucket e chave), retornando a linha criada. Este é o
        primeiro passo do fluxo, antes do envio efetivo do arquivo ao storage.

        Args:
            file_id (str): Identificador único do upload.
            usuario_id (int): ID do usuário dono do upload.
            file_name (str): Nome original do arquivo enviado.
            content_type (str): Tipo MIME informado do arquivo.
            size_bytes (int): Tamanho do arquivo em bytes.
            storage_bucket (str): Bucket do storage de objetos.
            storage_key (str): Chave/caminho do objeto no bucket.

        Returns:
            dict: Dicionário com os campos do upload recém-criado.
        """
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
        """Obtém um upload pelo seu ID, sem restrição de usuário.

        Args:
            file_id (str): Identificador único do upload.

        Returns:
            dict | None: Dicionário com os campos do upload, ou None se não
            existir.
        """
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
        """Obtém um upload pelo ID, restrito ao usuário dono.

        Variante de ``get`` que adiciona o filtro por ``usuario_id`` para
        isolamento entre usuários.

        Args:
            file_id (str): Identificador único do upload.
            usuario_id (int): ID do usuário dono do upload.

        Returns:
            dict | None: Dicionário com os campos do upload, ou None se não
            existir ou não pertencer ao usuário.
        """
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
        """Marca um upload como concluído (status 'uploaded').

        Atualiza o status para ``'uploaded'`` e o ``updated_at``, preservando
        os valores atuais de ``content_type``/``size_bytes`` via ``COALESCE``
        quando os novos forem None (o storage pode reportar os valores reais
        após o envio).

        Args:
            file_id (str): Identificador único do upload.
            content_type (str | None): Content-type efetivo do arquivo, ou None
                para manter o valor existente.
            size_bytes (int | None): Tamanho efetivo em bytes, ou None para
                manter o valor existente.

        Returns:
            dict | None: Dicionário com o upload atualizado, ou None se o
            ``file_id`` não existir.
        """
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
        """Marca um upload como validado (status 'validated').

        Atualiza o status para ``'validated'``, grava o formato detectado,
        limpa eventual ``validation_error`` anterior e atualiza ``updated_at``.

        Args:
            file_id (str): Identificador único do upload.
            file_format (str): Formato do arquivo identificado na validação.

        Returns:
            dict | None: Dicionário com o upload atualizado, ou None se o
            ``file_id`` não existir.
        """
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
        """Marca um upload como rejeitado (status 'rejected').

        Atualiza o status para ``'rejected'``, grava o motivo da rejeição em
        ``validation_error`` e atualiza ``updated_at``.

        Args:
            file_id (str): Identificador único do upload.
            reason (str): Motivo da rejeição (erro de validação).

        Returns:
            dict | None: Dicionário com o upload atualizado, ou None se o
            ``file_id`` não existir.
        """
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
