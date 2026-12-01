"""Pipeline principal — orquestra tudo."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.backtest import (
    HEDGE_WEIGHTS,
    PORT_60_40,
    backtest_portfolio,
    performance_metrics,
    sem,
)
from src.correlations import correlation_matrix, rolling_correlation
from src.crises import CRISES, crisis_summary
from src.data import load_cdi, load_prices, to_brl, to_returns
from src.optimization import compare_portfolios
from src.report import (
    OUT,
    plot_correlation_heatmap,
    plot_crisis_bars,
    plot_drawdowns,
    plot_efficient_frontier,
    plot_portfolio_navs,
    plot_prices_normalized,
    plot_rolling_corr,
    write_report,
)


def main():
    print("=" * 60)
    print("hedge-monetary-crisis — pipeline principal")
    print("=" * 60)

    # 1. Dados
    print("\n[1/6] Baixando/carregando preços…")
    prices = load_prices(start="2007-01-01", end="2025-12-31")
    cdi = load_cdi(prices.index)
    precos_brl = to_brl(prices)
    rets_brl = to_returns(precos_brl).join(cdi)
    print(f"     Universo: {list(prices.columns)} + CDI")

    # 2. Correlações
    print("\n[2/6] Calculando correlações…")
    returns = to_returns(prices)
    corr_full = correlation_matrix(returns, start="2010-01-01")
    fig_corr = plot_correlation_heatmap(
        corr_full, "correlation_heatmap.png",
        "Correlação de retornos diários (2010-2025)"
    )
    # rolling corr vs USDBRL
    rc_usdbrl = rolling_correlation(returns, "USDBRL", window=250)
    fig_rc = plot_rolling_corr(rc_usdbrl, "USDBRL", "rolling_corr_vs_usdbrl.png", 250)

    # 3. Crises
    print("\n[3/6] Analisando 4+1 crises…")
    cs = crisis_summary(precos_brl.join((1 + cdi).cumprod()))
    fig_crises = plot_crisis_bars(cs, "crisis_performance.png")

    # 4. Backtest
    print("\n[4/6] Rodando backtest de portfólios…")
    bt_hedge = backtest_portfolio(rets_brl, HEDGE_WEIGHTS)
    bt_sem_btc = backtest_portfolio(rets_brl, sem(HEDGE_WEIGHTS, "BTC"))
    bt_6040 = backtest_portfolio(rets_brl, PORT_60_40)
    bt_cdi = backtest_portfolio(rets_brl, {"CDI": 1.0})

    metrics = {
        "hedge_sugerido": performance_metrics(bt_hedge["nav"], cdi),
        "hedge_sem_btc": performance_metrics(bt_sem_btc["nav"], cdi),
        "60_40_global": performance_metrics(bt_6040["nav"], cdi),
        "100_cdi": performance_metrics(bt_cdi["nav"], cdi),
    }

    fig_navs = plot_portfolio_navs({
        "hedge_sugerido": bt_hedge,
        "60_40_global": bt_6040,
        "hedge_sem_btc": bt_sem_btc,
        "100_cdi": bt_cdi,
    }, "portfolio_navs.png")
    fig_dds = plot_drawdowns({
        "hedge_sugerido": bt_hedge,
        "60_40_global": bt_6040,
        "hedge_sem_btc": bt_sem_btc,
        "100_cdi": bt_cdi,
    }, "portfolio_drawdowns.png")

    # 5. Otimização PO
    print("\n[5/6] Otimização de portfólio (Markowitz + CVaR)…")
    # subset de ativos hedge para otimização
    subset = [c for c in ("OURO_ETF", "PRATA_ETF", "BTC", "COMMODITIES", "USDBRL", "SP500", "IBOV") if c in returns.columns]
    r_opt = rets_brl[subset].loc["2015-01-01":].dropna(how="any")
    rf = float(cdi.reindex(r_opt.index).mean() * 252)
    compare_df, ports, cvar = compare_portfolios(r_opt, HEDGE_WEIGHTS, rf)

    # frontier plot precisa dos dados brutos + métricas do sugerido
    from src.optimization import markowitz_efficient_frontier
    frontier = markowitz_efficient_frontier(r_opt[[c for c in HEDGE_WEIGHTS if c in r_opt]], rf=rf)
    # métricas do sugerido pra plot
    sugerido_row = compare_df[compare_df["portfolio"] == "sugerido_intuitivo"].iloc[0]
    sug_metric = {"vol": sugerido_row["vol_anual_%"], "retorno": sugerido_row["retorno_anual_%"]}
    fig_frontier = plot_efficient_frontier(frontier, sug_metric, ports, "efficient_frontier.png")

    # 6. Relatório + xlsx
    print("\n[6/6] Gerando relatório e planilha…")
    figs = {
        "corr_full": fig_corr,
        "rc_usdbrl": fig_rc,
        "crises": fig_crises,
        "navs": fig_navs,
        "dds": fig_dds,
        "frontier": fig_frontier,
    }
    report_path = write_report(
        prices, corr_full, cs, metrics, compare_df, ports, cvar, figs,
        OUT / "relatorio.md",
    )

    # xlsx
    xlsx_path = OUT / "portfolio_backtest.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as w:
        prices.to_excel(w, sheet_name="precos")
        rets_brl.to_excel(w, sheet_name="retornos_brl")
        corr_full.round(4).to_excel(w, sheet_name="correlacao")
        cs.round(2).to_excel(w, sheet_name="crises")
        pd.DataFrame(metrics).T.to_excel(w, sheet_name="metricas_backtest")
        compare_df.to_excel(w, sheet_name="comparacao_po", index=False)
        bt_hedge.to_excel(w, sheet_name="nav_hedge")
        bt_6040.to_excel(w, sheet_name="nav_6040")
        bt_sem_btc.to_excel(w, sheet_name="nav_sem_btc")
        bt_cdi.to_excel(w, sheet_name="nav_cdi")

    print(f"\n✓ Relatório: {report_path}")
    print(f"✓ Planilha:  {xlsx_path}")
    print(f"✓ Gráficos:  {OUT}")
    print("\nPipeline concluído.")


if __name__ == "__main__":
    main()
