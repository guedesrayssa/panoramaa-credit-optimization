"""Pacote de otimização de limite de crédito (programação linear / Simplex).

Este pacote é responsável por:
- Pré-processar a base de clientes (recalibração de PD, cálculo de alpha e retorno).
- Montar o problema de programação linear (LP) de maximização de lucro.
- Resolver o LP via Simplex com variáveis limitadas (bounded variable simplex).
- Pós-processar a solução (piso de limite, arredondamento e controle de PD média).
- Expor a execução tanto via CLI quanto como tarefa Celery assíncrona.
"""
