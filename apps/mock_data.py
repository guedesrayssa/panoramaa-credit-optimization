import pandas as pd


def load_mock_data():
    # pd_produto escolhidos para cobrir diferentes faixas da tabela de recalibração (seção 5.1.2):
    #   mock_A: 0.03  → faixa [0.02, 0.04] → PD calibrada=0.00%,  alpha=1.50
    #   mock_B: 0.10  → faixa [0.05, 0.14] → PD calibrada=1.96%,  alpha=1.50
    #   mock_C: 0.25  → faixa [0.25, 0.28] → PD calibrada=5.75%,  alpha=1.00
    #   mock_D: 0.40  → faixa [0.37, 0.43] → PD calibrada=9.57%,  alpha=1.00
    #   mock_E: 0.65  → saturação >= 0.63  → PD calibrada=28.57%, alpha=0.30 (filtrado: pi_unit < 0)
    data = [
        {
            "token": "mock_A",
            "pd_produto": 0.03,
            "score_propensao_contrato": 0.85,
            "capacidade_pagamento": 3000,
            "flag_filtros": 0,
        },
        {
            "token": "mock_B",
            "pd_produto": 0.10,
            "score_propensao_contrato": 0.65,
            "capacidade_pagamento": 1800,
            "flag_filtros": 0,
        },
        {
            "token": "mock_C",
            "pd_produto": 0.25,
            "score_propensao_contrato": 0.40,
            "capacidade_pagamento": 2500,
            "flag_filtros": 0,
        },
        {
            "token": "mock_D",
            "pd_produto": 0.40,
            "score_propensao_contrato": 0.92,
            "capacidade_pagamento": 5200,
            "flag_filtros": 0,
        },
        {
            "token": "mock_E",
            "pd_produto": 0.65,
            "score_propensao_contrato": 0.55,
            "capacidade_pagamento": 1200,
            "flag_filtros": 0,
        },
    ]

    return pd.DataFrame(data)
