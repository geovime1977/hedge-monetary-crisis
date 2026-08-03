"""Backtest de portfólio com rebalanceamento periódico."""
from __future__ import annotations

import numpy as np
import pandas as pd

# Portfólios em USD-return space (para brasileiro, USD faz parte dos hedges)
HEDGE_WEIGHTS = {
    "OURO_ETF": 0.45,
    "PRATA_ETF": 0.15,
    "BTC": 0.12,
    "COMMODITIES": 0.10,
    "USDBRL": 0.13,  # posição em USD (via câmbio) sob a ótica BR
    "SELIC_PROXY": 0.05,  # renda fixa BR representada pela variação positiva do câmbio interno; usaremos Selic diária estimada
}

PORT_60_40 = {
    "SP500": 0.60,
    "OURO_ETF": 0.20,
    "COMMODITIES": 0.10,
    "USDBRL": 0.10,
}

# Selic média histórica aproximada (%aa) — usada como proxy pois yfinance não tem CDI/Selic
# Faixas: 2007-2016 ~11%; 2017-2019 ~7%; 2020-2021 ~3%; 2022-2024 ~13%; 2025 ~11%
def selic_daily_series(index: pd.DatetimeIndex) -> pd.Series:
    def rate_for(year: int) -> float:
        if year <= 2016:
            return 0.11
        if year <= 2019:
            return 0.07
        if year <= 2021:
            return 0.03
        if year <= 2024:
            return 0.13
        return 0.11
    annual = pd.Series(index=index, data=[rate_for(d.year) for d in index])
    daily = (1 + annual) ** (1 / 252) - 1
    return daily


def _returns_from_prices(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change().fillna(0.0)


def _rebalance_dates(index: pd.DatetimeIndex, freq: str = "Q") -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.date_range(index.min(), index.max(), freq="QE")).intersection(index)


def _to_br_returns(returns_usd: pd.DataFrame, usdbrl_returns: pd.Series) -> pd.DataFrame:
    """Converte retornos em USD para retorno em BRL somando a variação do câmbio.
    Aproximação: r_brl ≈ r_usd + r_usdbrl."""
    out = returns_usd.copy()
    for col in out.columns:
        if col in ("USDBRL", "IBOV", "SELIC_PROXY"):
            continue
        out[col] = out[col] + usdbrl_returns.reindex(out.index).fillna(0.0)
    return out


def backtest_portfolio(
    prices: pd.DataFrame,
    weights: dict[str, float],
    start: str = "2010-01-01",
    end: str = "2025-12-31",
    rebalance_freq: str = "QE",
    convert_to_brl: bool = True,
) -> pd.DataFrame:
    """Retorna DataFrame com colunas: nav, drawdown."""
    # 1. Preparar retornos
    available = [c for c in weights if c in prices.columns or c == "SELIC_PROXY"]
    missing = set(weights) - set(available)
    if missing:
        print(f"[backtest] Aviso: ativos ausentes serão pulados: {missing}")
    weights = {k: v for k, v in weights.items() if k in available}
    total = sum(weights.values())
    weights = {k: v / total for k, v in weights.items()}

    # 2. Fatiar período
    px = prices.loc[start:end].copy()

    # 3. Retornos base
    rets_usd = _returns_from_prices(px)

    # 4. Adicionar Selic proxy se pedido
    if "SELIC_PROXY" in weights:
        rets_usd["SELIC_PROXY"] = selic_daily_series(rets_usd.index)

    # 5. Converter para BRL se solicitado
    if convert_to_brl and "USDBRL" in rets_usd.columns:
        rets = _to_br_returns(rets_usd, rets_usd["USDBRL"])
    else:
        rets = rets_usd

    # 6. Simular portfólio
    cols = list(weights.keys())
    rets_used = rets[cols].fillna(0.0)
    w0 = np.array([weights[c] for c in cols])

    nav = 1.0
    holdings = w0.copy()  # valor por ativo
    reb_dates = pd.DatetimeIndex(pd.date_range(rets_used.index.min(), rets_used.index.max(), freq=rebalance_freq))

    navs = []
    for date, row in rets_used.iterrows():
        holdings = holdings * (1 + row.values)
        nav = holdings.sum()
        navs.append((date, nav))
        if date in reb_dates:
            holdings = nav * w0

    nav_series = pd.Series(dict(navs), name="nav")
    peak = nav_series.cummax()
    drawdown = (nav_series / peak - 1) * 100
    return pd.DataFrame({"nav": nav_series, "drawdown_%": drawdown})


def backtest_selic_only(prices: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Baseline 100% Selic em BRL."""
    idx = prices.loc[start:end].index
    daily = selic_daily_series(idx)
    nav = (1 + daily).cumprod()
    peak = nav.cummax()
    dd = (nav / peak - 1) * 100
    return pd.DataFrame({"nav": nav, "drawdown_%": dd})


def performance_metrics(nav: pd.Series, rf_annual: float = 0.10) -> dict:
    """Métricas: retorno acumulado, CAGR, vol anual, Sharpe, max DD, VaR 95%."""
    if len(nav) < 2:
        return {}
    ret = nav.pct_change().dropna()
    n_years = (nav.index[-1] - nav.index[0]).days / 365.25
    total_return = (nav.iloc[-1] / nav.iloc[0] - 1) * 100
    cagr = ((nav.iloc[-1] / nav.iloc[0]) ** (1 / n_years) - 1) * 100 if n_years > 0 else float("nan")
    vol = ret.std() * np.sqrt(252) * 100
    excess = ret.mean() * 252 - rf_annual
    sharpe = excess / (ret.std() * np.sqrt(252)) if ret.std() > 0 else float("nan")
    peak = nav.cummax()
    dd = (nav / peak - 1) * 100
    max_dd = dd.min()
    var95 = np.percentile(ret, 5) * 100
    return {
        "n_anos": round(n_years, 2),
        "retorno_total_%": round(total_return, 2),
        "cagr_%": round(cagr, 2),
        "vol_anual_%": round(vol, 2),
        "sharpe_ex_rf10%": round(sharpe, 2),
        "max_dd_%": round(max_dd, 2),
        "var95_diario_%": round(var95, 2),
    }
