# Tutorial técnico — hedge-monetary-crisis

Guia para quem quer entender o código, estender ou reusar em outros projetos.

## Stack

- Python 3.12 (venv via `uv`)
- `yfinance` 1.5+ — download de dados
- `pandas` / `numpy` — análise
- `matplotlib` (backend Agg) — gráficos
- `openpyxl` — exportar xlsx
- `tabulate` — Markdown tables via `df.to_markdown()`

Nada de sklearn/scipy/cvxpy — Markowitz e CVaR são feitos via Monte Carlo (Dirichlet sampling) porque a dimensão é pequena (~7 ativos) e Monte Carlo é mais legível para propósito didático.

## Arquitetura

```
run.py                # Orquestrador — 6 etapas sequenciais
├── src/data.py       # (1) yfinance + cache CSV
├── src/correlations.py # (2) matriz + rolling
├── src/crises.py     # (3) 5 crises hardcoded
├── src/backtest.py   # (4) portfolio simulation + métricas
├── src/optimization.py # (5) Markowitz + CVaR
└── src/report.py     # (6) matplotlib + Markdown writer
```

Cada módulo é independente. Você pode importar só `optimization.py` num notebook Jupyter e brincar com as funções sem rodar o pipeline inteiro.

## Decisões de design

### Cache em CSV, não Parquet
Parquet exige `pyarrow` ou `fastparquet` — dependências pesadas. CSV é 5x maior no disco mas legível em qualquer editor e não trava se o pandas atualizar.

### Retornos em BRL via aproximação linear
Para brasileiro, retorno em USD precisa virar retorno em BRL. Usei `r_brl ≈ r_usd + r_usdbrl` (soma dos retornos), que é boa aproximação para retornos pequenos (< 5% ao dia).

Para retornos grandes ou horizonte longo, o correto é `(1 + r_brl) = (1 + r_usd) × (1 + r_usdbrl)`. Se quiser rigor multiplicativo, altere `_to_br_returns` em `backtest.py`.

### Selic como proxy por faixas
yfinance não expõe CDI. Usei faixas históricas aproximadas (11%aa 2007-2016, 7%aa 2017-2019, 3%aa 2020-2021, 13%aa 2022-2024, 11%aa 2025). Se você quer o CDI real, baixe da série 12 do SGS/BCB e substitua `selic_daily_series` em `backtest.py`.

### Markowitz via Monte Carlo, não QP formal
Para 7 ativos, 10.000 sorteios Dirichlet cobrem a fronteira eficiente com boa densidade. QP formal (`cvxpy` ou `scipy.optimize.minimize`) dá o ponto ótimo exato, mas exige mais dependências e é overkill aqui.

Para universo com 100+ ativos, migre para `cvxpy` — Monte Carlo perde qualidade em dimensão alta (curse of dimensionality).

### CVaR aproximado
O método formal de Rockafellar-Uryasev resolve um LP com variáveis auxiliares para representar VaR. O código atual faz Monte Carlo e escolhe o portfólio com menor CVaR — resultado próximo do formal quando `n_sim` é alto.

## Como estender

### Adicionar novo ativo

Em `src/data.py`, adicione ao dict `TICKERS`:

```python
TICKERS = {
    ...
    "NASDAQ": "^IXIC",
    "OURO_BR": "GOLD11.SA",  # ETF ouro Ibovespa
}
```

E rode `run.py` de novo. O cache CSV vai ser regenerado automaticamente porque a coluna nova não existe no arquivo antigo.

### Adicionar nova crise

Em `src/crises.py`:

```python
CRISES = {
    ...
    "2026_hipotese": ("2026-06-01", "2026-07-31"),
}
```

Vai aparecer em todas as tabelas e no gráfico automaticamente.

### Alterar pesos do portfólio hedge

Em `src/backtest.py`:

```python
HEDGE_WEIGHTS = {
    "OURO_ETF": 0.60,  # mais peso em ouro
    "USDBRL": 0.30,
    "COMMODITIES": 0.10,
}
```

Pesos são normalizados internamente (soma pode não dar 1.0 exato — o backtest divide pelo total).

### Trocar frequência de rebalanceamento

Em `run.py`, na chamada de `backtest_portfolio`:

```python
bt_hedge = backtest_portfolio(prices, HEDGE_WEIGHTS, start="2011-01-01", rebalance_freq="ME")
```

Opções: `"ME"` (mensal), `"QE"` (trimestral, default), `"YE"` (anual), `"W-FRI"` (semanal sexta).

### Substituir Monte Carlo por QP formal

Adicione ao `requirements.txt`: `cvxpy`. Em `optimization.py`:

```python
import cvxpy as cp

def markowitz_qp(mu, cov, target_return):
    n = len(mu)
    w = cp.Variable(n)
    obj = cp.Minimize(cp.quad_form(w, cov))
    cons = [cp.sum(w) == 1, w >= 0, mu @ w >= target_return]
    cp.Problem(obj, cons).solve()
    return w.value
```

E chame em loop sobre `target_return` para construir a fronteira exata.

## Testes

Não há testes automatizados. Para validar:

1. Rodar `run.py` — se completa sem erro, os módulos importam corretamente
2. Abrir `outputs/portfolio_backtest.xlsx` no Excel — checar valores esperados (NAV do hedge > NAV do 60/40 > NAV do Selic no período longo)
3. Recalcular à mão o retorno de UM ativo em UMA crise (ex: OURO em 2008) — deve bater com a tabela 3.1

## Performance

- Download inicial: 60-90 segundos
- Com cache: 20-30 segundos total
- Gargalo: Monte Carlo (10k portfólios × 20k simulações CVaR)

Se precisar acelerar, reduza `n_sim=10_000` para `n_sim=2_000` em `markowitz_efficient_frontier` — perde granularidade da fronteira mas resultado geral fica igual.

## Integrações possíveis

- **Motor PO Eixo:** módulo `optimization.py` pode virar entrada para o Motor PO como um Case de otimização quadrática validado
- **finance-quant skill:** os padrões usados aqui (retorno em BRL, backtest com rebalanceamento, métricas Sharpe/DD/VaR) devem virar templates da skill
- **backtest-win:** compartilhar helpers de métricas (max_drawdown, sharpe) entre projetos
