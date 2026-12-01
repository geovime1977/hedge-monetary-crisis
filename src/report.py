"""Geração de gráficos matplotlib e relatório Markdown."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data import FONTES

OUT = Path(__file__).resolve().parents[1] / "outputs"
OUT.mkdir(parents=True, exist_ok=True)


def _save(fig, name: str):
    path = OUT / name
    fig.tight_layout()
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def plot_prices_normalized(prices: pd.DataFrame, cols: list[str], name: str):
    fig, ax = plt.subplots(figsize=(11, 5))
    for c in cols:
        if c in prices.columns:
            s = prices[c].dropna()
            (s / s.iloc[0] * 100).plot(ax=ax, label=c, linewidth=1.2)
    ax.set_title(f"Preços normalizados (100 no início) — {', '.join(cols)}")
    ax.set_ylabel("Base 100")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    return _save(fig, name)


def plot_correlation_heatmap(corr: pd.DataFrame, name: str, title: str):
    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(corr.values, vmin=-1, vmax=1, cmap="RdBu_r")
    ax.set_xticks(range(len(corr.columns)))
    ax.set_xticklabels(corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr.index)))
    ax.set_yticklabels(corr.index)
    for i in range(len(corr.index)):
        for j in range(len(corr.columns)):
            v = corr.iloc[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    color="white" if abs(v) > 0.5 else "black", fontsize=8)
    ax.set_title(title)
    fig.colorbar(im, ax=ax, fraction=0.046)
    return _save(fig, name)


def plot_rolling_corr(rc: pd.DataFrame, base: str, name: str, window: int):
    fig, ax = plt.subplots(figsize=(11, 5))
    for c in rc.columns:
        if c == base:
            continue
        rc[c].plot(ax=ax, label=c, linewidth=0.9, alpha=0.85)
    ax.axhline(0, color="black", linewidth=0.5)
    ax.set_title(f"Correlação rolling ({window}d) de todos os ativos vs {base}")
    ax.set_ylabel("Correlação")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=7, ncol=2)
    return _save(fig, name)


def plot_crisis_bars(cs: pd.DataFrame, name: str):
    """cs: MultiIndex columns (ativo, [retorno_%, max_dd_%])."""
    # extrai só retornos
    ret = cs.xs("retorno_%", level="metrica", axis=1)
    fig, ax = plt.subplots(figsize=(12, 6))
    ret.plot(kind="bar", ax=ax, width=0.85)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_title("Retorno acumulado (%) por ativo em cada crise")
    ax.set_ylabel("Retorno %")
    ax.grid(True, alpha=0.3, axis="y")
    ax.legend(loc="best", fontsize=8, ncol=2)
    plt.xticks(rotation=30, ha="right")
    return _save(fig, name)


def plot_portfolio_navs(navs: dict[str, pd.DataFrame], name: str):
    fig, ax = plt.subplots(figsize=(11, 5))
    for label, df in navs.items():
        df["nav"].plot(ax=ax, label=label, linewidth=1.3)
    ax.set_title("Curva de patrimônio — portfólios comparados (BRL)")
    ax.set_ylabel("NAV (base 1.0)")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best")
    return _save(fig, name)


def plot_drawdowns(navs: dict[str, pd.DataFrame], name: str):
    fig, ax = plt.subplots(figsize=(11, 5))
    for label, df in navs.items():
        df["drawdown_%"].plot(ax=ax, label=label, linewidth=1.1)
    ax.set_title("Drawdown (%) — portfólios comparados")
    ax.set_ylabel("Drawdown %")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best")
    return _save(fig, name)


def plot_efficient_frontier(frontier: pd.DataFrame, sugerido_metric: dict, ports: dict, name: str):
    fig, ax = plt.subplots(figsize=(9, 6))
    sc = ax.scatter(frontier["vol"] * 100, frontier["retorno"] * 100,
                    c=frontier["sharpe"], cmap="viridis", s=10, alpha=0.6)
    for pname, p in ports.items():
        ax.scatter(p["vol"], p["retorno"], marker="*", s=300, label=f"markowitz_{pname}",
                   edgecolor="black", linewidth=1)
    ax.scatter(sugerido_metric["vol"], sugerido_metric["retorno"],
               marker="X", s=250, color="red", label="sugerido_intuitivo", edgecolor="black", linewidth=1)
    ax.set_xlabel("Volatilidade anual (%)")
    ax.set_ylabel("Retorno anual (%)")
    ax.set_title("Fronteira Eficiente (Markowitz) — cor = Sharpe")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    fig.colorbar(sc, ax=ax, label="Sharpe")
    return _save(fig, name)


def write_report(
    prices: pd.DataFrame,
    corr_full: pd.DataFrame,
    crisis_summary_df: pd.DataFrame,
    metrics: dict[str, dict],
    compare_df: pd.DataFrame,
    ports: dict,
    cvar: dict,
    figs: dict[str, Path],
    path: Path,
):
    lines = []
    lines.append("# Hedge Monetary Crisis — Relatório")
    lines.append("")
    lines.append(f"Amostra: {prices.index.min().date()} → {prices.index.max().date()} ({len(prices)} pregões)")
    lines.append("")
    lines.append("## 1. Universo de ativos")
    lines.append("")
    lines.append("| Ticker | Fonte | Primeiro pregão | Último pregão | Nº pontos |")
    lines.append("|---|---|---|---|---|")
    for c in prices.columns:
        s = prices[c].dropna()
        if not s.empty:
            lines.append(f"| {c} | {FONTES.get(c, 'Yahoo Finance')} | {s.index.min().date()} | {s.index.max().date()} | {len(s)} |")
    lines.append("")

    lines.append("## 2. Matriz de correlação (2010-2025, retornos diários, moeda de origem)")
    lines.append("")
    lines.append(f"![correlation]({figs['corr_full'].name})")
    lines.append("")
    lines.append(corr_full.round(2).to_markdown())
    lines.append("")

    lines.append("## 3. Performance por crise histórica (em reais)")
    lines.append("")
    lines.append(f"![crises]({figs['crises'].name})")
    lines.append("")
    ret = crisis_summary_df.xs("retorno_%", level="metrica", axis=1)
    dd = crisis_summary_df.xs("max_dd_%", level="metrica", axis=1)
    lines.append("### 3.1 Retorno acumulado por crise (%)")
    lines.append("")
    lines.append(ret.round(2).to_markdown())
    lines.append("")
    lines.append("### 3.2 Max drawdown por crise (%)")
    lines.append("")
    lines.append(dd.round(2).to_markdown())
    lines.append("")

    lines.append("## 4. Backtest de portfólios (BRL, rebalanceamento trimestral)")
    lines.append("")
    lines.append(f"![navs]({figs['navs'].name})")
    lines.append("")
    lines.append(f"![drawdowns]({figs['dds'].name})")
    lines.append("")
    lines.append("### 4.1 Métricas comparadas")
    lines.append("")
    met_df = pd.DataFrame(metrics).T
    lines.append(met_df.to_markdown())
    lines.append("")

    lines.append("## 5. Pesquisa Operacional — Otimização de portfólio")
    lines.append("")
    lines.append("Comparação do portfólio hedge sugerido intuitivamente contra soluções ótimas via Markowitz (fronteira eficiente por Monte Carlo, 10k portfólios) e minimização de CVaR (Rockafellar-Uryasev aproximado).")
    lines.append("")
    lines.append(f"![frontier]({figs['frontier'].name})")
    lines.append("")
    lines.append("### 5.1 Comparação de portfólios (retornos anualizados)")
    lines.append("")
    lines.append(compare_df.to_markdown(index=False))
    lines.append("")
    lines.append("### 5.2 Pesos dos portfólios ótimos")
    lines.append("")
    for name, p in ports.items():
        lines.append(f"**Markowitz {name}** (vol={p['vol']}% · ret={p['retorno']}% · sharpe={p['sharpe']}):")
        lines.append("")
        for k, v in sorted(p["weights"].items(), key=lambda x: -x[1]):
            lines.append(f"- {k}: {v*100:.1f}%")
        lines.append("")
    lines.append(f"**CVaR-min** (cvar_95%_dia={cvar['cvar_diario_%']}% · vol={cvar['vol_anual_%']}%):")
    lines.append("")
    for k, v in sorted(cvar["weights"].items(), key=lambda x: -x[1]):
        lines.append(f"- {k}: {v*100:.1f}%")
    lines.append("")

    lines.append("## 6. Conclusões")
    lines.append("")
    lines.append("Interpretações extraídas dos números acima:")
    lines.append("")
    m = pd.DataFrame(metrics).T
    cdi_cagr = m.loc["100_cdi", "cagr_%"]
    for nome in m.index.drop("100_cdi"):
        lines.append(f"- **{nome}:** CAGR {m.loc[nome, 'cagr_%']:.2f}% contra {cdi_cagr:.2f}% do CDI; Sharpe sobre CDI "
                     f"{m.loc[nome, 'sharpe_sobre_cdi']:.2f}; queda máxima {m.loc[nome, 'max_dd_%']:.2f}%.")
    melhores = ret.drop(columns=["DXY"], errors="ignore").idxmax(axis=1)
    lines.append("- **Melhor ativo em reais por crise:** " + "; ".join(f"{k}: {v}" for k, v in melhores.items()) + ".")
    lines.append("")
    lines.append("### Limites")
    lines.append("")
    for t in (
        "Câmbio (PTAX) e CDI são oficiais; ouro, prata, BTC, commodities, S&P 500 e Ibovespa vêm do Yahoo Finance.",
        "A PTAX é apurada durante o dia e os mercados dos EUA fecham depois: correlações diárias com o câmbio ficam subestimadas.",
        "S&P 500 é índice de preço, sem dividendos; posição em dólar não rende juro. Isso prejudica esses ativos.",
        "Sem custo de transação, IOF, spread e imposto.",
        "O peso em BTC foi escolhido conhecendo o passado: compare sempre com hedge_sem_btc.",
        "Os pesos ótimos são estimados na própria amostra e não medem desempenho futuro. Não é recomendação de investimento.",
    ):
        lines.append(f"- {t}")

    path.write_text("\n".join(lines), encoding="utf-8")
    return path
