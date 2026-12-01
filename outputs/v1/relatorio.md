# Hedge Monetary Crisis — Relatório

Amostra: 2007-01-01 → 2025-12-30 (6133 pregões)

## 1. Universo de ativos

| Ticker | Fonte | Primeiro pregão | Último pregão | Nº pontos |
|---|---|---|---|---|
| USDBRL | yfinance | 2007-01-01 | 2025-12-30 | 4919 |
| OURO | yfinance | 2007-01-02 | 2025-12-30 | 4779 |
| OURO_ETF | yfinance | 2007-01-03 | 2025-12-30 | 4779 |
| PRATA | yfinance | 2007-01-02 | 2025-12-30 | 4779 |
| PRATA_ETF | yfinance | 2007-01-03 | 2025-12-30 | 4779 |
| BTC | yfinance | 2014-09-17 | 2025-12-30 | 4123 |
| COMMODITIES | yfinance | 2007-01-03 | 2025-12-30 | 4779 |
| DXY | yfinance | 2007-01-02 | 2025-12-30 | 4781 |
| SP500 | yfinance | 2007-01-03 | 2025-12-30 | 4779 |
| IBOV | yfinance | 2007-01-02 | 2025-12-30 | 4705 |

## 2. Matriz de correlação (amostra completa, retornos diários)

![correlation](correlation_heatmap.png)

|             |   USDBRL |   OURO |   OURO_ETF |   PRATA |   PRATA_ETF |   BTC |   COMMODITIES |   DXY |   SP500 |   IBOV |
|:------------|---------:|-------:|-----------:|--------:|------------:|------:|--------------:|------:|--------:|-------:|
| USDBRL      |     1    |  -0.04 |       0    |   -0.06 |       -0.02 |  0.01 |         -0.07 |  0.03 |   -0.03 |  -0.02 |
| OURO        |    -0.04 |   1    |       0.89 |    0.79 |        0.71 |  0.08 |          0.3  | -0.36 |    0.06 |   0.11 |
| OURO_ETF    |     0    |   0.89 |       1    |    0.7  |        0.79 |  0.09 |          0.32 | -0.4  |    0.07 |   0.12 |
| PRATA       |    -0.06 |   0.79 |       0.7  |    1    |        0.89 |  0.1  |          0.39 | -0.35 |    0.16 |   0.17 |
| PRATA_ETF   |    -0.02 |   0.71 |       0.79 |    0.89 |        1    |  0.14 |          0.43 | -0.39 |    0.22 |   0.22 |
| BTC         |     0.01 |   0.08 |       0.09 |    0.1  |        0.14 |  1    |          0.09 | -0.08 |    0.24 |   0.17 |
| COMMODITIES |    -0.07 |   0.3  |       0.32 |    0.39 |        0.43 |  0.09 |          1    | -0.28 |    0.41 |   0.38 |
| DXY         |     0.03 |  -0.36 |      -0.4  |   -0.35 |       -0.39 | -0.08 |         -0.28 |  1    |   -0.21 |  -0.21 |
| SP500       |    -0.03 |   0.06 |       0.07 |    0.16 |        0.22 |  0.24 |          0.41 | -0.21 |    1    |   0.56 |
| IBOV        |    -0.02 |   0.11 |       0.12 |    0.17 |        0.22 |  0.17 |          0.38 | -0.21 |    0.56 |   1    |

## 3. Performance por crise histórica

![crises](crisis_performance.png)

### 3.1 Retorno acumulado por crise (%)

|                        |   USDBRL |   OURO |   OURO_ETF |   PRATA |   PRATA_ETF |    BTC |   COMMODITIES |   DXY |   SP500 |   IBOV |
|:-----------------------|---------:|-------:|-----------:|--------:|------------:|-------:|--------------:|------:|--------:|-------:|
| 2008_Lehman            |    40.84 |  14.61 |      13.99 |   -0.57 |       -1.16 | nan    |        -44.77 |  9.44 |  -37.55 | -25.81 |
| 2020_COVID_choque      |    20.84 |  -1.04 |      -1.9  |  -22.24 |      -23.28 | -34.89 |        -23.78 | -0.41 |  -23.31 | -36.67 |
| 2020_COVID_recuperacao |    -0.24 |  19.95 |      19.34 |   89.09 |       88.71 | 338.97 |         34.49 | -9.76 |   52.04 |  68.11 |
| 2022_Russia_Ucrania    |    -0.63 |  -2.73 |      -2.67 |  -13.09 |      -13.74 | -55.61 |         16.48 |  9.06 |  -15.34 | -14.06 |
| 2023_SVB               |    -4.96 |   8.29 |       8.22 |   19.28 |       19.23 |  23.78 |         -2.52 | -2.69 |    5.52 |   0.05 |

### 3.2 Max drawdown por crise (%)

|                        |   USDBRL |   OURO |   OURO_ETF |   PRATA |   PRATA_ETF |    BTC |   COMMODITIES |    DXY |   SP500 |   IBOV |
|:-----------------------|---------:|-------:|-----------:|--------:|------------:|-------:|--------------:|-------:|--------:|-------:|
| 2008_Lehman            |   -16.64 | -22.02 |     -22.14 |  -34.69 |      -33.71 | nan    |        -49.87 | -10.52 |  -47.05 | -46.64 |
| 2020_COVID_choque      |    -2.32 | -11.78 |     -12.53 |  -37.8  |      -35.57 | -50.99 |        -27.32 |  -4.98 |  -33.92 | -45.44 |
| 2020_COVID_recuperacao |   -18.09 | -13.44 |     -14.04 |  -22.96 |      -22.04 | -17.32 |        -10.71 | -10.98 |   -9.6  | -11.39 |
| 2022_Russia_Ucrania    |   -11.89 | -11.57 |     -12.04 |  -24.57 |      -23.76 | -59.93 |        -13.15 |  -3.03 |  -20.83 | -19.32 |
| 2023_SVB               |    -7.33 |  -3.03 |      -2.88 |   -5.16 |       -5.88 | -14.63 |         -7.28 |  -4.4  |   -4.76 |  -8.09 |

## 4. Backtest de portfólios (BRL, rebalanceamento trimestral)

![navs](portfolio_navs.png)

![drawdowns](portfolio_drawdowns.png)

### 4.1 Métricas comparadas

|                |   n_anos |   retorno_total_% |   cagr_% |   vol_anual_% |   sharpe_ex_rf10% |   max_dd_% |   var95_diario_% |
|:---------------|---------:|------------------:|---------:|--------------:|------------------:|-----------:|-----------------:|
| hedge_sugerido |    14.99 |           2248.22 |    23.44 |         17.2  |              0.41 |     -23.11 |            -1.68 |
| 60_40_global   |    14.99 |           1289.42 |    19.19 |         15.78 |              0.27 |     -19.6  |            -1.49 |
| 100_selic_br   |    14.99 |            510.25 |    12.82 |          0.19 |             -5.38 |       0    |             0.01 |

## 5. Pesquisa Operacional — Otimização de portfólio

Comparação do portfólio hedge sugerido intuitivamente contra soluções ótimas via Markowitz (fronteira eficiente por Monte Carlo, 10k portfólios) e minimização de CVaR (Rockafellar-Uryasev aproximado).

![frontier](efficient_frontier.png)

### 5.1 Comparação de portfólios (retornos anualizados)

| portfolio               |   retorno_anual_% |   vol_anual_% |   sharpe |
|:------------------------|------------------:|--------------:|---------:|
| sugerido_intuitivo      |             16.27 |         14.57 |    0.43  |
| markowitz_min_variancia |             11.81 |         10.12 |    0.179 |
| markowitz_max_sharpe    |             26.71 |         32.37 |    0.516 |
| markowitz_max_retorno   |             35.39 |         52.83 |    0.481 |
| cvar_min                |             11.77 |          9.98 |  nan     |

### 5.2 Pesos dos portfólios ótimos

**Markowitz min_variancia** (vol=10.12% · ret=11.81% · sharpe=0.179):

- USDBRL: 34.0%
- COMMODITIES: 33.0%
- OURO_ETF: 29.2%
- BTC: 2.0%
- PRATA_ETF: 1.8%

**Markowitz max_sharpe** (vol=32.37% · ret=26.71% · sharpe=0.516):

- PRATA_ETF: 46.7%
- BTC: 45.9%
- OURO_ETF: 4.8%
- USDBRL: 1.6%
- COMMODITIES: 1.1%

**Markowitz max_retorno** (vol=52.83% · ret=35.39% · sharpe=0.481):

- BTC: 86.5%
- PRATA_ETF: 9.4%
- COMMODITIES: 1.8%
- USDBRL: 1.5%
- OURO_ETF: 0.8%

**CVaR-min** (cvar_95%_dia=-1.326% · vol=9.98%):

- USDBRL: 35.9%
- OURO_ETF: 32.0%
- COMMODITIES: 29.4%
- BTC: 2.3%
- PRATA_ETF: 0.3%

## 6. Conclusões

Interpretações extraídas dos números acima:

1. **Correlação ouro × dólar (DXY):** verificar linha OURO_ETF × DXY na matriz. Correlação historicamente negativa (~-0.4) confirma ouro como hedge natural contra fortalecimento do dólar; em crises específicas essa correlação pode inverter momentaneamente.
2. **Comportamento em crises:** o ativo que mais aparece com retorno positivo consistente nas 4 crises é o candidato mais robusto a hedge. Verificar tabela 3.1.
3. **Sharpe do sugerido vs ótimo Markowitz:** se o portfólio sugerido tem Sharpe próximo do markowitz_max_sharpe, a intuição estava bem calibrada. Se muito distante, há espaço para melhoria via realocação.
4. **CVaR-min:** portfólio de risco de cauda mínimo. Se ouro predominar aqui, valida a tese central; se USD/Selic predominarem, sugere que o hedge mais robusto contra tail risk brasileiro passa por instrumentos locais.
5. **Ressalva metodológica:** SELIC_PROXY é aproximação por faixas históricas (yfinance não expõe CDI); resultados de portfólios com peso alto em Selic devem ser lidos com folga de ±1 p.p. ao ano.