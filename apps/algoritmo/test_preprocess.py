# pytest apps/test_preprocess.py

"""Testes de preprocessamento e construção do LP.

Verificam:
- recalibrar_pd: calibração da PD por faixas (seção 5.1.2).
- calcular_alpha: definição do multiplicador alpha por faixa de risco (seção 5.1.3).
- preprocess: uso da PD calibrada, cálculo de alpha, anualização (T) e filtros.
- build_lp: aplicação de alpha * C_i e o teto L_max na restrição R1.
"""

import numpy as np
import pandas as pd
import pytest

from algoritmo.lp_builder import build_lp
from algoritmo.preprocess import calcular_alpha, preprocess, recalibrar_pd


# ---------------------------------------------------------------------------
# Testes para recalibrar_pd (seção 5.1.2)
# ---------------------------------------------------------------------------


def test_recalibrar_pd_faixa_zero():
    """pd_produto entre 0.02 e 0.04 deve retornar PD calibrada 0.00%"""
    serie = pd.Series([0.02, 0.03, 0.04])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.0, 0.0, 0.0], atol=1e-6)


def test_recalibrar_pd_faixa_196():
    """pd_produto entre 0.05 e 0.14 deve retornar PD calibrada 1.96%"""
    serie = pd.Series([0.05, 0.10, 0.14])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.0196, 0.0196, 0.0196], atol=1e-6)


def test_recalibrar_pd_faixa_273():
    """pd_produto igual a 0.15 deve retornar PD calibrada 2.73%"""
    serie = pd.Series([0.15])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.0273], atol=1e-4)


def test_recalibrar_pd_faixa_412():
    """pd_produto entre 0.18 e 0.20 deve retornar PD calibrada 4.12%"""
    serie = pd.Series([0.18, 0.19, 0.20])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.0412, 0.0412, 0.0412], atol=1e-4)


def test_recalibrar_pd_faixa_1410():
    """pd_produto entre 0.44 e 0.45 deve retornar PD calibrada 14.10%"""
    serie = pd.Series([0.44, 0.45])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.1410, 0.1410], atol=1e-4)


def test_recalibrar_pd_faixa_2500():
    """pd_produto entre 0.58 e 0.61 deve retornar PD calibrada 25.00%"""
    serie = pd.Series([0.58, 0.60, 0.61])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.2500, 0.2500, 0.2500], atol=1e-4)


def test_recalibrar_pd_saturacao():
    """pd_produto >= 0.63 deve retornar PD calibrada saturada em 28.57%"""
    serie = pd.Series([0.63, 0.80, 1.00])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.2857, 0.2857, 0.2857], atol=1e-4)


def test_recalibrar_pd_abaixo_da_menor_faixa():
    """pd_produto < 0.02 deve retornar PD calibrada 0.00%"""
    serie = pd.Series([0.00, 0.01, 0.019])
    resultado = recalibrar_pd(serie)
    np.testing.assert_allclose(resultado.values, [0.0, 0.0, 0.0], atol=1e-6)


# ---------------------------------------------------------------------------
# Testes para calcular_alpha (seção 5.1.3)
# ---------------------------------------------------------------------------


def test_calcular_alpha_risco_muito_baixo():
    """PD calibrada em [0%, 2%] deve retornar alpha 1.50"""
    assert calcular_alpha(0.00) == pytest.approx(1.50)
    assert calcular_alpha(0.02) == pytest.approx(1.50)


def test_calcular_alpha_risco_baixo():
    """PD calibrada em (2%, 5%] deve retornar alpha 1.20"""
    assert calcular_alpha(0.0201) == pytest.approx(1.20)
    assert calcular_alpha(0.05) == pytest.approx(1.20)


def test_calcular_alpha_risco_medio():
    """PD calibrada em (5%, 10%] deve retornar alpha 1.00"""
    assert calcular_alpha(0.0501) == pytest.approx(1.00)
    assert calcular_alpha(0.10) == pytest.approx(1.00)


def test_calcular_alpha_risco_alto():
    """PD calibrada em (10%, 20%] deve retornar alpha 0.60"""
    assert calcular_alpha(0.1001) == pytest.approx(0.60)
    assert calcular_alpha(0.20) == pytest.approx(0.60)


def test_calcular_alpha_risco_muito_alto():
    """PD calibrada > 20% deve retornar alpha 0.30"""
    assert calcular_alpha(0.2001) == pytest.approx(0.30)
    assert calcular_alpha(0.2857) == pytest.approx(0.30)


# ---------------------------------------------------------------------------
# Testes para preprocess atualizado
# ---------------------------------------------------------------------------


def _base_cliente(**kwargs):
    """Cria um DataFrame de um cliente base, sobrescrevendo campos via kwargs."""
    defaults = {
        "token": "teste",
        "pd_produto": 0.10,
        "score_propensao_contrato": 0.80,
        "capacidade_pagamento": 3000,
        "flag_filtros": 0,
    }
    defaults.update(kwargs)
    return pd.DataFrame([defaults])


def test_preprocess_pd_recalibrada_e_nao_bruta():
    """Coluna PD no resultado deve ser a PD calibrada Y1, não pd_produto bruta"""
    # pd_produto=0.20 bruta → calibrada=4.12%  (faixa 0.18-0.20)
    df = _base_cliente(pd_produto=0.20)
    resultado = preprocess(df, r=0.0175, u=0.75, lgd=0.80)
    assert resultado["PD"].iloc[0] == pytest.approx(0.0412, abs=1e-4)


def test_preprocess_alpha_calculado_e_armazenado():
    """Coluna alpha deve existir no DataFrame resultante"""
    # pd_produto=0.03 → calibrada=0.00% → alpha=1.50
    df = _base_cliente(pd_produto=0.03)
    resultado = preprocess(df, r=0.0175, u=0.75, lgd=0.80)
    assert "alpha" in resultado.columns
    assert resultado["alpha"].iloc[0] == pytest.approx(1.50)


def test_preprocess_pi_unit_usa_anulizacao_T12():
    """pi_unit deve usar T*r*u (T=12) e não apenas r*u"""
    # pd_produto=0.10 → calibrada=1.96%
    df = _base_cliente(pd_produto=0.10)
    T, r, u, lgd = 12, 0.0175, 0.75, 0.80
    resultado = preprocess(df, r=r, u=u, lgd=lgd, T=T)
    pd_cal = resultado["PD"].iloc[0]
    esperado = T * r * u - pd_cal * lgd
    assert resultado["pi_unit"].iloc[0] == pytest.approx(esperado, rel=1e-6)


def test_preprocess_filtro_retorno_com_T12():
    """Com T=12, cliente com PD calibrada > ~19.69% deve ser filtrado"""
    # pd_produto=0.65 → calibrada=28.57% → pi_unit = 0.1575 - 0.2857*0.80 < 0
    df = pd.DataFrame([
        {"token": "aprovado", "pd_produto": 0.10, "score_propensao_contrato": 0.80,
         "capacidade_pagamento": 3000, "flag_filtros": 0},
        {"token": "cortado",  "pd_produto": 0.65, "score_propensao_contrato": 0.80,
         "capacidade_pagamento": 3000, "flag_filtros": 0},
    ])
    resultado = preprocess(df, r=0.0175, u=0.75, lgd=0.80, T=12)
    assert len(resultado) == 1
    assert resultado["token"].iloc[0] == "aprovado"


# ---------------------------------------------------------------------------
# Testes para build_lp atualizado (alpha * C_i na restrição R1)
# ---------------------------------------------------------------------------


def test_build_lp_cap_usa_multiplicador_alpha_risco_muito_baixo():
    """R1: cliente de risco muito baixo deve ter cap = 1.50 * C_i"""
    # pd_produto=0.03 → calibrada=0.00% → alpha=1.50
    df = _base_cliente(pd_produto=0.03, capacidade_pagamento=5000)
    df_s = preprocess(df, r=0.0175, u=0.75, lgd=0.80)
    lp = build_lp(df_s, r=0.0175, u=0.75, lgd=0.80, l_min=200, l_max=25_000, pd_fin_ref=0.02)
    assert lp["cap"][0] == pytest.approx(7500.0)


def test_build_lp_cap_usa_multiplicador_alpha_risco_alto():
    """R1: cliente de risco alto deve ter cap = 0.60 * C_i"""
    # pd_produto=0.44 → calibrada=14.10% → alpha=0.60
    df = _base_cliente(pd_produto=0.44, capacidade_pagamento=5000)
    df_s = preprocess(df, r=0.0175, u=0.75, lgd=0.80)
    lp = build_lp(df_s, r=0.0175, u=0.75, lgd=0.80, l_min=200, l_max=25_000, pd_fin_ref=0.02)
    assert lp["cap"][0] == pytest.approx(3000.0)


def test_build_lp_cap_limitado_por_l_max():
    """R1: cap nunca deve ultrapassar L_max mesmo com alpha alto"""
    # pd_produto=0.03 → alpha=1.50, C=20000 → alpha*C=30000 > l_max=25000
    df = _base_cliente(pd_produto=0.03, capacidade_pagamento=20_000)
    df_s = preprocess(df, r=0.0175, u=0.75, lgd=0.80)
    lp = build_lp(df_s, r=0.0175, u=0.75, lgd=0.80, l_min=200, l_max=25_000, pd_fin_ref=0.02)
    assert lp["cap"][0] == pytest.approx(25_000.0)
