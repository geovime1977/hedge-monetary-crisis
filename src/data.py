"""Dados: câmbio e CDI oficiais (BCB, via eixo-dados-fin); demais ativos do Yahoo Finance.

Calendário = dias com PTAX. Sem isso o BTC, que negocia todo dia, criava linhas de fim de semana
(365 por ano), que inflavam o CDI e apagavam os retornos de segunda-feira.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from eixo_fin import bcb

TICKERS = {
    "OURO": "GC=F",
    "OURO_ETF": "GLD",
    "PRATA": "SI=F",
    "PRATA_ETF": "SLV",
    "BTC": "BTC-USD",
    "COMMODITIES": "DBC",
    "DXY": "DX-Y.NYB",
    "SP500": "^GSPC",
    "IBOV": "^BVSP",
}
EM_USD = ("OURO", "OURO_ETF", "PRATA", "PRATA_ETF", "BTC", "COMMODITIES", "SP500")
FONTES = {"USDBRL": "BCB SGS 1 (PTAX venda)", "CDI": "BCB SGS 12"}
CACHE_DIR = Path(__file__).resolve().parents[1] / "outputs" / "cache"
MAX_FFILL = 5  # feriado estrangeiro; buraco maior fica como lacuna


def _download_one(ticker: str, start: str, end: str) -> pd.Series:
    import yfinance as yf

    df = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)
    if df.empty:
        return pd.Series(dtype=float)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df["Close"]


def _yahoo(start: str, end: str, use_cache: bool) -> pd.DataFrame:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache = CACHE_DIR / f"prices_{start}_{end}.csv"
    if use_cache and cache.exists():
        df = pd.read_csv(cache, index_col=0, parse_dates=True)
    else:
        series = {n: _download_one(t, start, end) for n, t in TICKERS.items()}
        vazios = [n for n, s in series.items() if s.empty]
        if vazios:
            raise RuntimeError(f"Yahoo sem dados para {vazios}; rode de novo")
        df = pd.concat(series, axis=1)
        df.to_csv(cache)
    return df[list(TICKERS)]


def alinhar(precos: pd.DataFrame, calendario: pd.DatetimeIndex) -> pd.DataFrame:
    """Leva os preços ao calendário do BCB: último fechamento conhecido, até MAX_FFILL dias corridos."""
    uniao = precos.index.union(calendario)
    return precos.reindex(uniao).ffill(limit=MAX_FFILL).reindex(calendario)


def load_prices(start: str = "2007-01-01", end: str = "2025-12-31", use_cache: bool = True) -> pd.DataFrame:
    """Preços na moeda de origem, com USDBRL oficial, no calendário brasileiro."""
    ptax = bcb.serie("dolar_venda", start, end).rename("USDBRL")
    return pd.concat([ptax, alinhar(_yahoo(start, end, use_cache), ptax.index)], axis=1)


def load_cdi(index: pd.DatetimeIndex) -> pd.Series:
    """CDI do intervalo que termina em cada data (a taxa de D remunera de D até o dia útil seguinte)."""
    cdi = bcb.serie("cdi_dia", str(index[0].date()), str(index[-1].date())) / 100
    return cdi.reindex(index).shift(1).fillna(0.0).rename("CDI")


def to_brl(prices: pd.DataFrame) -> pd.DataFrame:
    """Conversão exata: preço em dólar vezes PTAX. DXY é índice e não é convertido."""
    out = prices.copy()
    for c in EM_USD:
        if c in out:
            out[c] = out[c] * out["USDBRL"]
    return out


def to_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change(fill_method=None).iloc[1:]
