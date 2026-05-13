import pandas as pd


def load_mock_data():
    data = [
        {'token': 5644981, 'pd_produto': 0.894, 'score_propensao_contrato': 229.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1},
        {'token': 1631653, 'pd_produto': 0.6679999999999999, 'score_propensao_contrato': 280.0, 'capacidade_pagamento': 1475.0, 'flag_filtros': 0},
        {'token': 4724772, 'pd_produto': 0.795, 'score_propensao_contrato': 359.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1},
        {'token': 5885886, 'pd_produto': 0.273, 'score_propensao_contrato': 277.0, 'capacidade_pagamento': 5675.0, 'flag_filtros': 1},
        {'token': 10077978, 'pd_produto': 0.5680000000000001, 'score_propensao_contrato': 229.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 0},
        {'token': 5631268, 'pd_produto': 0.784, 'score_propensao_contrato': 263.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1},
        {'token': 2107133, 'pd_produto': 0.675, 'score_propensao_contrato': 249.0, 'capacidade_pagamento': 2325.0, 'flag_filtros': 1},
        {'token': 2321652, 'pd_produto': 0.643, 'score_propensao_contrato': 287.0, 'capacidade_pagamento': 2025.0, 'flag_filtros': 1},
        {'token': 5726690, 'pd_produto': 0.859, 'score_propensao_contrato': 232.0, 'capacidade_pagamento': 0.0, 'flag_filtros': 1},
        {'token': 11378190, 'pd_produto': 0.502, 'score_propensao_contrato': 338.0, 'capacidade_pagamento': 3350.0, 'flag_filtros': 1},
    ]

    return pd.DataFrame(data)