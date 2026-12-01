import numpy as np
import pandas as pd
import pytest

from src.backtest import backtest_portfolio, performance_metrics, sem
from src.data import alinhar, to_brl, to_returns

DIAS = pd.bdate_range("2020-01-01", periods=252)


def test_fim_de_semana_nao_entra_e_segunda_nao_se_perde():
    diario = pd.date_range("2020-01-01", "2020-01-31")
    df = pd.DataFrame({"BTC": np.arange(1.0, 32)}, index=diario)
    df["SP500"] = df["BTC"].where(diario.dayofweek < 5)
    cal = pd.bdate_range("2020-01-01", "2020-01-31")
    r = to_returns(alinhar(df, cal))
    assert len(r) == len(cal) - 1 and not r.isna().any().any()
    assert (1 + r["SP500"]).prod() == pytest.approx(31 / 1)


def test_buraco_longo_fica_como_lacuna():
    df = pd.DataFrame({"X": [1.0]}, index=[DIAS[0]])
    assert alinhar(df, DIAS)["X"].iloc[20:].isna().all()


def test_conversao_exata_para_reais():
    p = pd.DataFrame({"USDBRL": [5.0, 5.5], "BTC": [100.0, 120.0], "IBOV": [10.0, 11.0], "DXY": [100.0, 90.0]}, index=DIAS[:2])
    r = to_returns(to_brl(p)).iloc[0]
    assert r["BTC"] == pytest.approx(1.1 * 1.2 - 1)
    assert r["IBOV"] == pytest.approx(0.1) and r["DXY"] == pytest.approx(-0.1)


def test_cdi_constante_rende_a_taxa_anual():
    d = (1.10) ** (1 / 252) - 1
    cdi = pd.Series(d, index=DIAS, name="CDI")
    bt = backtest_portfolio(cdi.to_frame(), {"CDI": 1.0}, start="2020-01-01")
    m = performance_metrics(bt["nav"], cdi)
    assert m["cagr_%"] == pytest.approx(10.0, abs=0.01) and np.isnan(m["sharpe_sobre_cdi"]) and m["max_dd_%"] == 0


def test_ativo_que_ainda_nao_existe_nao_vira_caixa_parado():
    r = pd.DataFrame({"A": 0.001, "B": np.nan}, index=DIAS)
    bt = backtest_portfolio(r, {"A": 0.5, "B": 0.5}, start="2020-01-01")
    assert bt["nav"].iloc[-1] == pytest.approx(1.001 ** 252)


def test_rebalanceia_no_ultimo_pregao_do_trimestre():
    r = pd.DataFrame({"A": 0.0, "B": 0.0}, index=DIAS)
    r.loc[DIAS[0], "A"] = 1.0          # A dobra: 2/3 da carteira até rebalancear
    r.loc[DIAS[-1], "A"] = 0.30        # depois do rebalanceamento pesa 50%
    bt = backtest_portfolio(r, {"A": 0.5, "B": 0.5}, start="2020-01-01")
    assert bt["nav"].iloc[-1] == pytest.approx(1.5 * 1.15)


def test_queda_no_primeiro_dia_conta_no_drawdown():
    r = pd.DataFrame({"A": 0.0}, index=DIAS)
    r.iloc[0] = -0.1
    assert backtest_portfolio(r, {"A": 1.0}, start="2020-01-01")["drawdown_%"].min() == pytest.approx(-10)


def test_sem_ativo_renormaliza():
    assert sem({"A": 0.6, "B": 0.4}, "B") == {"A": 1.0}
