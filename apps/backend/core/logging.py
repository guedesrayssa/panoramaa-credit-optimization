"""Módulo de configuração de logging da aplicação.

Centraliza setup de logging com nível configurável.

Exemplo de uso:
    >>> from logging import setup_logging
    >>> setup_logging('DEBUG')
"""

import logging


def setup_logging(level: str = "INFO") -> None:
    """Configura logging básico da aplicação.

    Args:
        level (str, optional): Nível de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL).
            Defaults to "INFO".
    """
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )
