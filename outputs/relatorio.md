# Hedge Monetary Crisis — Relatório

Amostra: 2007-01-02 → 2025-12-31 (4773 pregões)

## 1. Universo de ativos

| Ticker | Fonte | Primeiro pregão | Último pregão | Nº pontos |
|---|---|---|---|---|
| USDBRL | BCB SGS 1 (PTAX venda) | 2007-01-02 | 2025-12-31 | 4773 |
| OURO | Yahoo Finance | 2007-01-02 | 2025-12-31 | 4773 |
| OURO_ETF | Yahoo Finance | 2007-01-03 | 2025-12-31 | 4772 |
| PRATA | Yahoo Finance | 2007-01-02 | 2025-12-31 | 4773 |
| PRATA_ETF | Yahoo Finance | 2007-01-03 | 2025-12-31 | 4772 |
| BTC | Yahoo Finance | 2014-09-17 | 2025-12-31 | 2835 |
| COMMODITIES | Yahoo Finance | 2007-01-03 | 2025-12-31 | 4772 |
| DXY | Yahoo Finance | 2007-01-02 | 2025-12-31 | 4773 |
| SP500 | Yahoo Finance | 2007-01-03 | 2025-12-31 | 4772 |
| IBOV | Yahoo Finance | 2007-01-02 | 2025-12-31 | 4773 |

## 2. Matriz de correlação (2010-2025, retornos diários, moeda de origem)

![correlation](correlation_heatmap.png)

|             |   USDBRL |   OURO |   OURO_ETF |   PRATA |   PRATA_ETF |   BTC |   COMMODITIES |   DXY |   SP500 |   IBOV |
|:------------|---------:|-------:|-----------:|--------:|------------:|------:|--------------:|------:|--------:|-------:|
| USDBRL      |     1    |  -0.16 |      -0.13 |   -0.22 |       -0.21 | -0.07 |         -0.27 |  0.24 |   -0.23 |  -0.36 |
| OURO        |    -0.16 |   1    |       0.9  |    0.78 |        0.71 |  0.08 |          0.29 | -0.37 |    0.05 |   0.08 |
| OURO_ETF    |    -0.13 |   0.9  |       1    |    0.7  |        0.78 |  0.09 |          0.32 | -0.4  |    0.06 |   0.1  |
| PRATA       |    -0.22 |   0.78 |       0.7  |    1    |        0.9  |  0.11 |          0.38 | -0.34 |    0.18 |   0.17 |
| PRATA_ETF   |    -0.21 |   0.71 |       0.78 |    0.9  |        1    |  0.13 |          0.43 | -0.38 |    0.23 |   0.22 |
| BTC         |    -0.07 |   0.08 |       0.09 |    0.11 |        0.13 |  1    |          0.1  | -0.08 |    0.22 |   0.17 |
| COMMODITIES |    -0.27 |   0.29 |       0.32 |    0.38 |        0.43 |  0.1  |          1    | -0.25 |    0.4  |   0.38 |
| DXY         |     0.24 |  -0.37 |      -0.4  |   -0.34 |       -0.38 | -0.08 |         -0.25 |  1    |   -0.19 |  -0.18 |
| SP500       |    -0.23 |   0.05 |       0.06 |    0.18 |        0.23 |  0.22 |          0.4  | -0.19 |    1    |   0.56 |
| IBOV        |    -0.36 |   0.08 |       0.1  |    0.17 |        0.22 |  0.17 |          0.38 | -0.18 |    0.56 |   1    |

## 3. Performance por crise histórica (em reais)

![crises](crisis_performance.png)

### 3.1 Retorno acumulado por crise (%)

|                        |   USDBRL |   OURO |   OURO_ETF |   PRATA |   PRATA_ETF |    BTC |   COMMODITIES |   DXY |   SP500 |   IBOV |   CDI |
|:-----------------------|---------:|-------:|-----------:|--------:|------------:|-------:|--------------:|------:|--------:|-------:|------:|
| 2008_Lehman            |    40.77 |  56.6  |      55.53 |   34.23 |       34.66 | nan    |        -24.27 | 10.4  |  -12.45 | -25.81 |  7.42 |
| 2020_COVID_choque      |    20.46 |  20.51 |      19.69 |   -4.14 |       -5.07 | -19.96 |         -7.5  | -0.07 |   -7.89 | -36.67 |  0.45 |
| 2020_COVID_recuperacao |    -0.83 |  18.95 |      18.35 |   87.51 |       87.14 | 335.31 |         33.37 | -9.76 |   50.77 |  68.11 |  1.72 |
| 2022_Russia_Ucrania    |     0.96 |  -1.8  |      -1.73 |  -12.26 |      -12.91 | -55.19 |         17.6  |  9.06 |  -14.52 | -14.06 |  4.19 |
| 2023_SVB               |    -3.96 |   4    |       3.93 |   14.55 |       14.51 |  19.16 |         -6.39 | -2.69 |    1.34 |   0.05 |  2.05 |

### 3.2 Max drawdown por crise (%)

|                        |   USDBRL |   OURO |   OURO_ETF |   PRATA |   PRATA_ETF |    BTC |   COMMODITIES |    DXY |   SP500 |   IBOV |   CDI |
|:-----------------------|---------:|-------:|-----------:|--------:|------------:|-------:|--------------:|-------:|--------:|-------:|------:|
| 2008_Lehman            |   -13.1  | -29.82 |     -29.46 |  -31.95 |      -29.54 | nan    |        -39.76 | -10.52 |  -31.72 | -46.64 |     0 |
| 2020_COVID_choque      |    -3.01 |  -9.52 |      -9.24 |  -26.28 |      -24.52 | -44.94 |        -15.63 |  -4.98 |  -23.23 | -45.44 |     0 |
| 2020_COVID_recuperacao |   -17.65 | -19.15 |     -18.74 |  -23.84 |      -23.03 | -19.09 |        -10.65 | -10.98 |   -9.96 | -11.39 |     0 |
| 2022_Russia_Ucrania    |   -11    | -16.09 |     -16.98 |  -25.19 |      -24.62 | -55.48 |        -13.91 |  -3.03 |  -18.71 | -19.32 |     0 |
| 2023_SVB               |    -7.33 |  -6.08 |      -6.21 |   -6.34 |       -7.06 | -15.07 |         -8.04 |  -4.4  |   -4.94 |  -8.09 |     0 |

## 4. Backtest de portfólios (BRL, rebalanceamento trimestral)

![navs](portfolio_navs.png)

![drawdowns](portfolio_drawdowns.png)

### 4.1 Métricas comparadas

|                |   n_anos |   retorno_total_% |   cagr_% |   vol_anual_% |   sharpe_sobre_cdi |   max_dd_% |   var95_diario_% |
|:---------------|---------:|------------------:|---------:|--------------:|-------------------:|-----------:|-----------------:|
| hedge_sugerido |    14.95 |           2122.66 |    23.05 |         18.63 |               0.71 |     -23.43 |            -1.69 |
| hedge_sem_btc  |    14.95 |            636.35 |    14.29 |         16.88 |               0.33 |     -22.82 |            -1.58 |
| 60_40_global   |    14.95 |           1122.5  |    18.23 |         15.73 |               0.55 |     -22.3  |            -1.47 |
| 100_cdi        |    14.95 |            300.49 |     9.72 |          0.21 |             nan    |       0    |             0.01 |

## 5. Pesquisa Operacional — Otimização de portfólio

Comparação do portfólio hedge sugerido intuitivamente contra soluções ótimas via Markowitz (fronteira eficiente por Monte Carlo, 10k portfólios) e minimização de CVaR (Rockafellar-Uryasev aproximado).

![frontier](efficient_frontier.png)

### 5.1 Comparação de portfólios (retornos anualizados)

| portfolio               |   retorno_anual_% |   vol_anual_% |   sharpe |
|:------------------------|------------------:|--------------:|---------:|
| sugerido_intuitivo      |             25.96 |         19.03 |    0.876 |
| markowitz_min_variancia |             10.43 |         14.21 |    0.08  |
| markowitz_max_sharpe    |             49.06 |         35.35 |    1.125 |
| markowitz_max_retorno   |             73.14 |         59.68 |    1.07  |
| cvar_min                |             11.49 |         14.26 |  nan     |

### 5.2 Pesos dos portfólios ótimos

**Markowitz min_variancia** (vol=14.21% · ret=10.43% · sharpe=0.08):

- USDBRL: 76.0%
- COMMODITIES: 17.4%
- PRATA_ETF: 3.9%
- BTC: 1.5%
- OURO_ETF: 1.2%

**Markowitz max_sharpe** (vol=35.35% · ret=49.06% · sharpe=1.125):

- BTC: 45.9%
- OURO_ETF: 27.4%
- PRATA_ETF: 24.4%
- COMMODITIES: 1.7%
- USDBRL: 0.6%

**Markowitz max_retorno** (vol=59.68% · ret=73.14% · sharpe=1.07):

- BTC: 86.5%
- PRATA_ETF: 9.4%
- COMMODITIES: 1.8%
- USDBRL: 1.5%
- OURO_ETF: 0.8%

**CVaR-min** (cvar_95%_dia=-1.916% · vol=14.26%):

- USDBRL: 68.5%
- COMMODITIES: 18.6%
- PRATA_ETF: 10.1%
- BTC: 1.5%
- OURO_ETF: 1.4%

## 6. Conclusões

Interpretações extraídas dos números acima:

- **hedge_sugerido:** CAGR 23.05% contra 9.72% do CDI; Sharpe sobre CDI 0.71; queda máxima -23.43%.
- **hedge_sem_btc:** CAGR 14.29% contra 9.72% do CDI; Sharpe sobre CDI 0.33; queda máxima -22.82%.
- **60_40_global:** CAGR 18.23% contra 9.72% do CDI; Sharpe sobre CDI 0.55; queda máxima -22.30%.
- **Melhor ativo em reais por crise:** 2008_Lehman: OURO; 2020_COVID_choque: OURO; 2020_COVID_recuperacao: BTC; 2022_Russia_Ucrania: COMMODITIES; 2023_SVB: BTC.

### Limites

- Câmbio (PTAX) e CDI são oficiais; ouro, prata, BTC, commodities, S&P 500 e Ibovespa vêm do Yahoo Finance.
- A PTAX é apurada durante o dia e os mercados dos EUA fecham depois: correlações diárias com o câmbio ficam subestimadas.
- S&P 500 é índice de preço, sem dividendos; posição em dólar não rende juro. Isso prejudica esses ativos.
- Sem custo de transação, IOF, spread e imposto.
- O peso em BTC foi escolhido conhecendo o passado: compare sempre com hedge_sem_btc.
- Os pesos ótimos são estimados na própria amostra e não medem desempenho futuro. Não é recomendação de investimento.