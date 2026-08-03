# hedge-monetary-crisis

Análise quantitativa de portfólio de hedge para investidor brasileiro contra cenários de crise monetária global (reset / CBDC / hiperinflação / desdolarização).

Valida a tese *"ouro é o único hedge que funciona em qualquer cenário de crise monetária"* com dados históricos 2007-2025 e ferramentas de Pesquisa Operacional.

## Uso rápido

```bash
uv venv --python 3.12
uv pip install yfinance pandas numpy matplotlib openpyxl tabulate
.venv/bin/python run.py
```

Saídas em `outputs/`:
- `relatorio.md` — relatório principal com tabelas e conclusões
- `portfolio_backtest.xlsx` — dados brutos + backtest completo
- `*.png` — 6 gráficos (correlações, crises, curvas de patrimônio, drawdowns, fronteira eficiente)

## Documentação

- `docs/TUTORIAL-USUARIO.md` — para quem quer entender os resultados
- `docs/TUTORIAL-TECNICO.md` — para quem quer estender o código

## Estrutura

```
src/
├── data.py           # Download yfinance com cache CSV
├── correlations.py   # Matriz + rolling correlations
├── crises.py         # Análise de 5 crises (2008, 2020 choque, 2020 recovery, 2022, 2023)
├── backtest.py       # Backtest com rebalanceamento trimestral em BRL
├── optimization.py   # Markowitz (fronteira eficiente) + CVaR-min
└── report.py         # Gráficos matplotlib + relatório Markdown
run.py                # Orquestrador principal
```

## Achados principais

Ver `outputs/relatorio.md` para números completos. Highlights:

- **USDBRL foi o melhor hedge em 3 das 4 crises analisadas** (Lehman +40.84%, COVID choque +20.84%)
- **Ouro positivo em Lehman e SVB**, correlação -0.40 com DXY confirma hedge natural contra fortalecimento do dólar
- **Portfólio hedge sugerido (45% ouro + 15% prata + 12% BTC + 10% commodities + 13% USD + 5% Selic) superou 60/40 global e 100% Selic** por larga margem: CAGR 23.44% vs 19.19% vs 12.82%
- **Markowitz min-variância e CVaR-min convergem para mesma solução:** ~34% USDBRL + 33% commodities + 29% ouro. Prata e BTC funcionam como *aumentadores de retorno*, não como hedge.

## Ressalvas

- Backtest histórico não é garantia de comportamento futuro
- SELIC_PROXY é aproximação por faixas (yfinance não expõe CDI)
- Custos de transação e imposto não modelados
- Retorno em BRL para ativos USD via aproximação `r_brl ≈ r_usd + r_usdbrl`
