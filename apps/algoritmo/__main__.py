"""Ponto de entrada executável do pacote de otimização.

Permite rodar o pacote diretamente com ``python -m algoritmo``, delegando
a execução para a interface de linha de comando definida em ``cli.main``.
"""

from algoritmo.cli import main

if __name__ == "__main__":
    main()
