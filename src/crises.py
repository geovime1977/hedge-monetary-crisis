"""Análise de performance por crise histórica."""
from __future__ import annotations

import pandas as pd

CRISES = {
    "2008_Lehman": ("2008-09-01", "2009-03-31"),
    "2020_COVID_choque": ("2020-02-15", "2020-03-31"),
    "2020_COVID_recuperacao": ("2020-04-01", "2020-12-31"),
    "2022_Russia_Ucrania": ("2022-02-15", "2022-06-30"),
    "2023_SVB": ("2023-03-01", "2023-04-30"),
}


def performance_in_period(prices: pd.DataFrame, start: str, end: str) -> pd.Series:
    """Retorno acumulado (%) entre start e end para cada coluna."""
    sub = prices.loc[start:end].dropna(how="all")
    if sub.empty:
        return pd.Series(dtype=float)
    out = {}
    for col in sub.columns:
        s = sub[col].dropna()
        if s.empty or len(s) < 2:
            out[col] = float("nan")
            continue
        p0 = s.iloc[0]
        p1 = s.iloc[-1]
        out[col] = (p1 / p0 - 1) * 100 if p0 else float("nan")
    return pd.Series(out).round(2)


def max_drawdown_in_period(prices: pd.DataFrame, start: str, end: str) -> pd.Series:
    """Max drawdown (%) por ativo no período."""
    sub = prices.loc[start:end].dropna(how="all")
    dd = {}
    for col in sub.columns:
        s = sub[col].dropna()
        if s.empty:
            dd[col] = float("nan")
            continue
        peak = s.cummax()
        drawdown = (s / peak - 1) * 100
        dd[col] = drawdown.min()
    return pd.Series(dd).round(2)


def crisis_summary(prices: pd.DataFrame) -> pd.DataFrame:
    """Tabela: linhas = crises, colunas MultiIndex = (ativo, [retorno, max_dd])."""
    rows = []
    for name, (s, e) in CRISES.items():
        ret = performance_in_period(prices, s, e)
        dd = max_drawdown_in_period(prices, s, e)
        row = {}
        for col in prices.columns:
            row[(col, "retorno_%")] = ret.get(col, float("nan"))
            row[(col, "max_dd_%")] = dd.get(col, float("nan"))
        rows.append(pd.Series(row, name=name))
    df = pd.DataFrame(rows)
    df.columns = pd.MultiIndex.from_tuples(df.columns, names=["ativo", "metrica"])
    return df
