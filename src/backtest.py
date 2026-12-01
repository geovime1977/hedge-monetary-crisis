"""Backtest em reais, com rebalanceamento no último pregão de cada trimestre."""
from __future__ import annotations

import numpy as np
import pandas as pd

HEDGE_WEIGHTS = {
    "OURO_ETF": 0.45,
    "PRATA_ETF": 0.15,
    "BTC": 0.12,
    "COMMODITIES": 0.10,
    "USDBRL": 0.13,
    "CDI": 0.05,
}

PORT_60_40 = {
    "SP500": 0.60,
    "OURO_ETF": 0.20,
    "COMMODITIES": 0.10,
    "USDBRL": 0.10,
}


def sem(weights: dict[str, float], ativo: str) -> dict[str, float]:
    resto = {k: v for k, v in weights.items() if k != ativo}
    return {k: v / sum(resto.values()) for k, v in resto.items()}


def _fim_de_periodo(index: pd.DatetimeIndex, freq: str) -> set:
    s = pd.Series(index, index=index)
    return set(s.groupby(index.to_period(freq)).last())


def backtest_portfolio(returns_brl: pd.DataFrame, weights: dict[str, float], start: str = "2011-01-01",
                       end: str = "2025-12-31", rebalance_freq: str = "Q") -> pd.DataFrame:
    """Ativo ainda inexistente tem o peso redistribuído até o rebalanceamento seguinte à estreia."""
    faltam = set(weights) - set(returns_brl.columns)
    if faltam:
        raise KeyError(f"ativos sem dado: {faltam}")
    r = returns_brl.loc[start:end, list(weights)]
    alvo = pd.Series(weights) / sum(weights.values())
    datas = _fim_de_periodo(r.index, rebalance_freq)

    def alocar(valor: float, linha: pd.Series) -> pd.Series:
        w = alvo.where(linha.notna(), 0.0)
        return valor * w / w.sum()

    posicao = alocar(1.0, r.iloc[0])
    navs = {}
    for data, linha in r.iterrows():
        posicao = posicao * (1 + linha.fillna(0.0))
        navs[data] = posicao.sum()
        if data in datas:
            posicao = alocar(navs[data], linha)
    nav = pd.Series(navs, name="nav")
    return pd.DataFrame({"nav": nav, "drawdown_%": (nav / np.maximum(nav.cummax(), 1.0) - 1) * 100})


def performance_metrics(nav: pd.Series, cdi: pd.Series) -> dict:
    """Sharpe sobre o CDI do mesmo dia. Sem excesso (o próprio CDI), Sharpe fica ausente."""
    ret = pd.concat([pd.Series([nav.iloc[0] - 1], index=nav.index[:1]), nav.pct_change(fill_method=None).iloc[1:]])
    n_anos = len(ret) / 252
    exc = ret - cdi.reindex(ret.index)
    vol_exc = exc.std()
    dd = nav / np.maximum(nav.cummax(), 1.0) - 1
    return {
        "n_anos": round(n_anos, 2),
        "retorno_total_%": round((nav.iloc[-1] - 1) * 100, 2),
        "cagr_%": round((nav.iloc[-1] ** (1 / n_anos) - 1) * 100, 2),
        "vol_anual_%": round(ret.std() * np.sqrt(252) * 100, 2),
        "sharpe_sobre_cdi": round(exc.mean() / vol_exc * np.sqrt(252), 2) if vol_exc > 1e-9 else float("nan"),
        "max_dd_%": round(dd.min() * 100, 2),
        "var95_diario_%": round(np.percentile(ret, 5) * 100, 2),
    }
