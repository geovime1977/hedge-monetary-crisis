"""Pipeline principal — orquestra tudo."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.backtest import (
    HEDGE_WEIGHTS,
    PORT_60_40,
    backtest_portfolio,
    backtest_selic_only,
    performance_metrics,
)
from src.correlations import correlation_matrix, rolling_correlation
from src.crises import CRISES, crisis_summary
from src.data import load_prices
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
    print(f"     Universo: {list(prices.columns)}")

    # 2. Correlações
    print("\n[2/6] Calculando correlações…")
    returns = prices.pct_change().dropna(how="all")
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
    cs = crisis_summary(prices)
    fig_crises = plot_crisis_bars(cs, "crisis_performance.png")

    # 4. Backtest
    print("\n[4/6] Rodando backtest de portfólios…")
    bt_hedge = backtest_portfolio(prices, HEDGE_WEIGHTS, start="2011-01-01")
    bt_6040 = backtest_portfolio(prices, PORT_60_40, start="2011-01-01")
    bt_selic = backtest_selic_only(prices, start="2011-01-01", end="2025-12-31")

    metrics = {
        "hedge_sugerido": performance_metrics(bt_hedge["nav"]),
        "60_40_global": performance_metrics(bt_6040["nav"]),
        "100_selic_br": performance_metrics(bt_selic["nav"]),
    }

    fig_navs = plot_portfolio_navs({
        "hedge_sugerido": bt_hedge,
        "60_40_global": bt_6040,
        "100_selic_br": bt_selic,
    }, "portfolio_navs.png")
    fig_dds = plot_drawdowns({
        "hedge_sugerido": bt_hedge,
        "60_40_global": bt_6040,
        "100_selic_br": bt_selic,
    }, "portfolio_drawdowns.png")

    # 5. Otimização PO
    print("\n[5/6] Otimização de portfólio (Markowitz + CVaR)…")
    # subset de ativos hedge para otimização
    subset = [c for c in ("OURO_ETF", "PRATA_ETF", "BTC", "COMMODITIES", "USDBRL", "SP500", "IBOV") if c in returns.columns]
    r_opt = returns[subset].loc["2015-01-01":].dropna(how="any")
    compare_df, ports, cvar = compare_portfolios(r_opt, HEDGE_WEIGHTS)

    # frontier plot precisa dos dados brutos + métricas do sugerido
    from src.optimization import markowitz_efficient_frontier
    frontier = markowitz_efficient_frontier(r_opt)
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
        returns.to_excel(w, sheet_name="retornos")
        corr_full.round(4).to_excel(w, sheet_name="correlacao")
        cs.round(2).to_excel(w, sheet_name="crises")
        pd.DataFrame(metrics).T.to_excel(w, sheet_name="metricas_backtest")
        compare_df.to_excel(w, sheet_name="comparacao_po", index=False)
        bt_hedge.to_excel(w, sheet_name="nav_hedge")
        bt_6040.to_excel(w, sheet_name="nav_6040")
        bt_selic.to_excel(w, sheet_name="nav_selic")

    print(f"\n✓ Relatório: {report_path}")
    print(f"✓ Planilha:  {xlsx_path}")
    print(f"✓ Gráficos:  {OUT}")
    print("\nPipeline concluído.")


if __name__ == "__main__":
    main()
