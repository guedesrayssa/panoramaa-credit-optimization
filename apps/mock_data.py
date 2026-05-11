import pandas as pd


def load_mock_data():
    data = [
        {
            "token": "mock_A",
            "pd_produto": 0.012,
            "score_propensao_contrato": 0.85,
            "capacidade_pagamento": 3000,
            "flag_filtros": 0,
        },
        {
            "token": "mock_B",
            "pd_produto": 0.028,
            "score_propensao_contrato": 0.65,
            "capacidade_pagamento": 1800,
            "flag_filtros": 0,
        },
        {
            "token": "mock_C",
            "pd_produto": 0.045,
            "score_propensao_contrato": 0.40,
            "capacidade_pagamento": 2500,
            "flag_filtros": 0,
        },
        {
            "token": "mock_D",
            "pd_produto": 0.009,
            "score_propensao_contrato": 0.92,
            "capacidade_pagamento": 5200,
            "flag_filtros": 0,
        },
        {
            "token": "mock_E",
            "pd_produto": 0.018,
            "score_propensao_contrato": 0.55,
            "capacidade_pagamento": 1200,
            "flag_filtros": 0,
        },
    ]

    return pd.DataFrame(data)
