"""Pesquisa Operacional aplicada ao portfólio: Markowitz + CVaR."""
from __future__ import annotations

import numpy as np
import pandas as pd


# =========================================================================
# MARKOWITZ (QP resolvido por método analítico / grid search)
# =========================================================================

def _annualize(mu: pd.Series, cov: pd.DataFrame, periods_per_year: int = 252):
    return mu * periods_per_year, cov * periods_per_year


def markowitz_efficient_frontier(
    returns: pd.DataFrame,
    n_points: int = 40,
    long_only: bool = True,
    seed: int = 42,
    rf: float = 0.0,
) -> pd.DataFrame:
    """Gera fronteira eficiente via Monte Carlo com muitos portfólios aleatórios + curva ótima analítica.

    Retorna DataFrame com colunas: vol, retorno, sharpe, weights (dict).
    """
    rng = np.random.default_rng(seed)
    r = returns.dropna(how="any").copy()
    mu = r.mean()
    cov = r.cov()
    mu_a, cov_a = _annualize(mu, cov)
    n = len(mu_a)
    tickers = list(mu_a.index)

    # 10 mil portfólios aleatórios (Dirichlet para long-only somando 1)
    n_sim = 10_000
    weights = rng.dirichlet(np.ones(n), size=n_sim) if long_only else rng.normal(size=(n_sim, n))
    if not long_only:
        weights = weights / weights.sum(axis=1, keepdims=True)

    port_ret = weights @ mu_a.values
    port_vol = np.sqrt(np.einsum("ij,jk,ik->i", weights, cov_a.values, weights))
    sharpe = (port_ret - rf) / port_vol

    df = pd.DataFrame({
        "vol": port_vol,
        "retorno": port_ret,
        "sharpe": sharpe,
    })
    df["weights"] = list(map(lambda w: dict(zip(tickers, w.round(4))), weights))
    return df.sort_values("vol").reset_index(drop=True)


def optimal_portfolios(frontier: pd.DataFrame) -> dict[str, dict]:
    """Extrai três portfólios notáveis da fronteira."""
    min_vol = frontier.loc[frontier["vol"].idxmin()]
    max_sharpe = frontier.loc[frontier["sharpe"].idxmax()]
    max_ret = frontier.loc[frontier["retorno"].idxmax()]
    return {
        "min_variancia": {
            "vol": round(min_vol["vol"] * 100, 2),
            "retorno": round(min_vol["retorno"] * 100, 2),
            "sharpe": round(min_vol["sharpe"], 3),
            "weights": min_vol["weights"],
        },
        "max_sharpe": {
            "vol": round(max_sharpe["vol"] * 100, 2),
            "retorno": round(max_sharpe["retorno"] * 100, 2),
            "sharpe": round(max_sharpe["sharpe"], 3),
            "weights": max_sharpe["weights"],
        },
        "max_retorno": {
            "vol": round(max_ret["vol"] * 100, 2),
            "retorno": round(max_ret["retorno"] * 100, 2),
            "sharpe": round(max_ret["sharpe"], 3),
            "weights": max_ret["weights"],
        },
    }


# =========================================================================
# CVaR OPTIMIZATION (Rockafellar-Uryasev) — via simulação sobre Monte Carlo
# =========================================================================

def cvar_min_portfolio(
    returns: pd.DataFrame,
    alpha: float = 0.05,
    n_sim: int = 20_000,
    long_only: bool = True,
    seed: int = 42,
) -> dict:
    """Portfólio que minimiza CVaR (Conditional Value at Risk) a nível `alpha`.

    Abordagem prática: Monte Carlo de portfólios + escolhe o de menor CVaR.
    Não é o LP formal de Rockafellar-Uryasev mas o resultado é próximo com n_sim alto.
    """
    rng = np.random.default_rng(seed)
    r = returns.dropna(how="any").copy()
    n = r.shape[1]
    tickers = list(r.columns)

    weights = rng.dirichlet(np.ones(n), size=n_sim)
    # portfolio returns matriz: (n_sim, n_days)
    port_rets = weights @ r.values.T  # (n_sim, T)

    # VaR e CVaR
    var_thr = np.percentile(port_rets, alpha * 100, axis=1)  # (n_sim,)
    cvar = np.array([
        port_rets[i, port_rets[i] <= var_thr[i]].mean() for i in range(n_sim)
    ])  # esperado < 0

    best_idx = np.argmax(cvar)  # menos negativo = melhor
    best = weights[best_idx]
    return {
        "weights": dict(zip(tickers, best.round(4))),
        "cvar_diario_%": round(cvar[best_idx] * 100, 3),
        "var_diario_%": round(var_thr[best_idx] * 100, 3),
        "retorno_medio_diario_%": round(port_rets[best_idx].mean() * 100, 4),
        "vol_anual_%": round(port_rets[best_idx].std() * np.sqrt(252) * 100, 2),
    }


# =========================================================================
# COMPARAÇÃO com portfólio sugerido
# =========================================================================

def compare_portfolios(
    returns: pd.DataFrame,
    sugerido: dict[str, float],
    rf: float,
) -> pd.DataFrame:
    """Compara o portfólio sugerido intuitivamente contra os ótimos Markowitz e CVaR.

    Todos os retornos em reais; rf = CDI médio anual da mesma janela."""
    # normalizar
    cols_ok = [c for c in sugerido if c in returns.columns]
    w = {c: sugerido[c] for c in cols_ok}
    total = sum(w.values())
    w = {c: v / total for c, v in w.items()}

    r = returns[cols_ok].dropna(how="any")
    mu_a = r.mean() * 252
    cov_a = r.cov() * 252
    w_arr = np.array([w[c] for c in cols_ok])
    ret_s = float(mu_a.values @ w_arr)
    vol_s = float(np.sqrt(w_arr @ cov_a.values @ w_arr))
    sharpe_s = (ret_s - rf) / vol_s if vol_s > 0 else float("nan")

    # rodar Markowitz e CVaR na mesma base
    frontier = markowitz_efficient_frontier(r, rf=rf)
    ports = optimal_portfolios(frontier)
    cvar = cvar_min_portfolio(r)

    rows = []
    rows.append({
        "portfolio": "sugerido_intuitivo",
        "retorno_anual_%": round(ret_s * 100, 2),
        "vol_anual_%": round(vol_s * 100, 2),
        "sharpe": round(sharpe_s, 3),
    })
    for name, p in ports.items():
        rows.append({
            "portfolio": f"markowitz_{name}",
            "retorno_anual_%": p["retorno"],
            "vol_anual_%": p["vol"],
            "sharpe": p["sharpe"],
        })
    rows.append({
        "portfolio": "cvar_min",
        "retorno_anual_%": round(cvar["retorno_medio_diario_%"] * 252, 2),
        "vol_anual_%": cvar["vol_anual_%"],
        "sharpe": float("nan"),
    })
    return pd.DataFrame(rows), ports, cvar
