"""Séries do SGS do Banco Central (PTAX e CDI), com cache local."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

SERIES = {"cdi_dia": 12, "dolar_venda": 1}
SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados?formato=json&dataInicial={}&dataFinal={}"
CACHE_DIR = Path(__file__).resolve().parents[1] / "outputs" / "cache"


def _baixar(url: str, nome: str) -> list[dict]:
    arq = CACHE_DIR / nome
    if not arq.exists():
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "hedge-monetary-crisis"})
        with urllib.request.urlopen(req, timeout=60) as r:
            arq.write_bytes(r.read())
    return json.loads(arq.read_text())


def serie(nome: str, inicio: str, fim: str | None = None) -> pd.Series:
    codigo = SERIES[nome]
    ini, ate = date.fromisoformat(inicio), date.fromisoformat(fim) if fim else date.today()
    linhas = []
    while ini <= ate:  # o SGS limita séries diárias a 10 anos por pedido
        corte = min(date(ini.year + 5, 1, 1), ate)
        url = SGS.format(codigo, ini.strftime("%d/%m/%Y"), corte.strftime("%d/%m/%Y"))
        try:
            linhas += _baixar(url, f"sgs_{codigo}_{ini}_{corte}.json")
        except urllib.error.HTTPError as e:
            if e.code != 404:  # 404 = janela sem dado
                raise
        ini = date.fromordinal(corte.toordinal() + 1)
    if not linhas:
        raise ValueError(f"série {codigo} sem dado no período")
    s = pd.Series([float(x["valor"]) for x in linhas],
                  index=pd.to_datetime([x["data"] for x in linhas], format="%d/%m/%Y"), name=nome)
    return s[~s.index.duplicated()].sort_index()
