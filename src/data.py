"""Download de dados históricos via yfinance."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yfinance as yf

TICKERS = {
    "USDBRL": "BRL=X",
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

CACHE_DIR = Path(__file__).resolve().parents[1] / "outputs" / "cache"


def _cache_path(name: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR / f"{name}.csv"


def _download_one(ticker: str, start: str, end: str) -> pd.Series:
    df = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)
    if df.empty:
        return pd.Series(dtype=float, name="Close")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df["Close"].rename(ticker)


def load_prices(start: str = "2007-01-01", end: str = "2025-12-31", use_cache: bool = True) -> pd.DataFrame:
    """Retorna DataFrame com preços de fechamento (colunas = TICKERS keys)."""
    cache = _cache_path(f"prices_{start}_{end}")
    if use_cache and cache.exists():
        return pd.read_csv(cache, index_col=0, parse_dates=True)

    series = {}
    for name, ticker in TICKERS.items():
        s = _download_one(ticker, start, end)
        if not s.empty:
            series[name] = s
            print(f"[data] {name} ({ticker}): {len(s)} pontos")
        else:
            print(f"[data] {name} ({ticker}): SEM DADOS — pulado")

    df = pd.concat(series, axis=1)
    df.columns = list(series.keys())
    df = df.dropna(how="all")
    df.to_csv(cache)
    return df


def to_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Retornos diários simples."""
    return prices.pct_change().dropna(how="all")


if __name__ == "__main__":
    df = load_prices()
    print(df.tail())
    print(f"\nShape: {df.shape}")
    print(f"Início: {df.index.min()} | Fim: {df.index.max()}")
