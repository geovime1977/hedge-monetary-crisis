"""Correlações históricas em janelas rolling."""
from __future__ import annotations

import pandas as pd


def rolling_correlation(returns: pd.DataFrame, base: str, window: int) -> pd.DataFrame:
    """Correlação rolling de todos os ativos vs `base`."""
    if base not in returns.columns:
        raise KeyError(f"{base} não encontrado em returns")
    return returns.rolling(window).corr(returns[base]).dropna(how="all")


def correlation_matrix(returns: pd.DataFrame, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    """Matriz de correlação estática num período."""
    r = returns.copy()
    if start:
        r = r.loc[start:]
    if end:
        r = r.loc[:end]
    return r.corr()


def summary_correlations(returns: pd.DataFrame) -> pd.DataFrame:
    """Sumário: correlação de cada ativo vs USDBRL, XAU, DXY, SP500 em toda a amostra."""
    bases = [b for b in ("USDBRL", "OURO_ETF", "DXY", "SP500", "IBOV") if b in returns.columns]
    corr = returns.corr()
    return corr.loc[:, bases]
