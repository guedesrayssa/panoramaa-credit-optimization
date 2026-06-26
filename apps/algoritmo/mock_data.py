"""Dados mock para testes e demonstrações do otimizador.

Este módulo é responsável por:
- Fornecer uma amostra fixa de clientes no formato bruto da base real
  (token, pd_produto, score, capacidade, flags de filtro e grupo de amostra).
- Permitir rodar o pipeline sem depender de arquivos externos ou storage.
"""

import pandas as pd


def load_mock_data():
    """Retorna uma base mock de clientes no formato bruto de entrada.

    Os registros reproduzem as colunas esperadas pelo pré-processamento e
    cobrem variações relevantes (PDs altas/baixas, capacidade nula, flags de
    filtro ligadas/desligadas) para exercitar o pipeline.

    Returns:
        pandas.DataFrame: Base mock com colunas ``token``, ``pd_produto``,
        ``score_propensao_contrato``, ``capacidade_pagamento``,
        ``flag_filtros`` e ``grupo_amostra``.
    """
    data = [
        {'token': 8774592, 'pd_produto': 0.815, 'score_propensao_contrato': 608.0, 'capacidade_pagamento': 150.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 3860107, 'pd_produto': 0.798, 'score_propensao_contrato': 281.0, 'capacidade_pagamento': 25.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 9232428, 'pd_produto': 0.623, 'score_propensao_contrato': 339.0, 'capacidade_pagamento': 3150.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 1549442, 'pd_produto': 0.6890000000000001, 'score_propensao_contrato': 271.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 1774166, 'pd_produto': 0.4599999999999999, 'score_propensao_contrato': 643.0, 'capacidade_pagamento': 350.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 1032609, 'pd_produto': 0.817, 'score_propensao_contrato': 705.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 6436006, 'pd_produto': 0.128, 'score_propensao_contrato': 93.0, 'capacidade_pagamento': 2975.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 9131957, 'pd_produto': 0.6970000000000001, 'score_propensao_contrato': 382.0, 'capacidade_pagamento': 425.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 1120970, 'pd_produto': 0.4569999999999999, 'score_propensao_contrato': 251.0, 'capacidade_pagamento': 275.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 8825304, 'pd_produto': 0.279, 'score_propensao_contrato': 141.0, 'capacidade_pagamento': 5350.0, 'flag_filtros': 0, 'grupo_amostra': 'considera_flag_filtros'},
        {'token': 3468674, 'pd_produto': 0.726, 'score_propensao_contrato': 325.0, 'capacidade_pagamento': 725.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 8832735, 'pd_produto': 0.747, 'score_propensao_contrato': 395.0, 'capacidade_pagamento': 675.0, 'flag_filtros': 0, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 6873510, 'pd_produto': 0.871, 'score_propensao_contrato': 227.0, 'capacidade_pagamento': 1250.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 9361242, 'pd_produto': 0.746, 'score_propensao_contrato': 516.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 5083322, 'pd_produto': 0.6819999999999999, 'score_propensao_contrato': 266.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 7269150, 'pd_produto': 0.2069999999999999, 'score_propensao_contrato': 156.0, 'capacidade_pagamento': 4375.0, 'flag_filtros': 0, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 9253983, 'pd_produto': 0.3199999999999999, 'score_propensao_contrato': 45.0, 'capacidade_pagamento': 24525.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 8688191, 'pd_produto': 0.865, 'score_propensao_contrato': 435.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 792552, 'pd_produto': 0.776, 'score_propensao_contrato': 416.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
        {'token': 4218946, 'pd_produto': 0.894, 'score_propensao_contrato': 311.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1, 'grupo_amostra': 'ignora_flag_filtros'},
    ]

    return pd.DataFrame(data)