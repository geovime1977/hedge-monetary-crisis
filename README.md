# hedge-monetary-crisis

Análise quantitativa de portfólio de hedge para investidor brasileiro contra cenários de crise monetária global (reset / CBDC / hiperinflação / desdolarização).

Valida a tese *"ouro é o único hedge que funciona em qualquer cenário de crise monetária"* com dados históricos 2007-2025 e ferramentas de Pesquisa Operacional.

## Uso rápido

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
.venv/bin/python -m pytest -q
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
├── data.py           # PTAX e CDI (BCB) + Yahoo, calendário brasileiro
├── correlations.py   # Matriz + rolling correlations
├── crises.py         # Análise de 5 crises (2008, 2020 choque, 2020 recovery, 2022, 2023)
├── backtest.py       # Backtest com rebalanceamento trimestral em BRL
├── optimization.py   # Markowitz (fronteira eficiente) + CVaR-min
└── report.py         # Gráficos matplotlib + relatório Markdown
run.py                # Orquestrador principal
```

## Achados principais (v2, 2011-2025, em reais)

| Portfólio | CAGR | Sharpe sobre CDI | Queda máxima |
|---|---|---|---|
| hedge_sugerido | 23,05% | 0,71 | -23,43% |
| hedge_sem_btc | 14,29% | 0,33 | -22,82% |
| 60_40_global | 18,23% | 0,55 | -22,30% |
| 100_cdi | 9,72% | — | 0% |

- Quase nove pontos do CAGR do hedge vêm do BTC, escolhido conhecendo o passado. Sem BTC, o hedge perde para o 60/40 global em retorno e em Sharpe.
- Em reais, o ouro foi o melhor ativo em Lehman e no choque da COVID. Em 2022 o ouro caiu 1,7% e o melhor foi commodities.
- A tese "ouro funciona em qualquer crise" não se sustenta nesta amostra.
- Mínima variância e CVaR mínimo concentram em dólar (76% e 69%). São estimativas na própria amostra.

## O que mudou da v1 (`outputs/v1/relatorio.md`)

| Problema da v1 | Correção |
|---|---|
| BTC criava linhas de fim de semana: 365 "pregões" por ano, CDI inflado | calendário do BCB |
| Retornos de segunda-feira perdidos | alinhamento por último fechamento |
| Selic por faixas (12,82% a.a.) | CDI oficial, SGS 12 (9,72% a.a.) |
| Câmbio do Yahoo com horário deslocado | PTAX, SGS 1 |
| Otimização misturava retornos em dólar e em real | tudo em reais, conversão exata |
| Crises comparavam dólar em real com ativos em dólar | tudo em reais |
| Rebalanceamento perdido quando o trimestre acabava em dia sem pregão | último pregão do trimestre |
| BTC antes de 2014 contava como caixa sem rendimento | peso redistribuído |
| Sharpe com 10% fixo | excesso diário sobre o CDI |

## Limites

Ver a seção 6 do relatório. Ouro, prata, BTC, commodities e bolsas continuam no Yahoo Finance, que não é fonte primária. Não é recomendação de investimento.

## Exemplos de uso

```bash
uv venv --python 3.12 && uv pip install -r requirements.txt
.venv/bin/python run.py
```

A primeira execução baixa PTAX e CDI do Banco Central (SGS) e os preços do Yahoo Finance para `outputs/cache/`; as seguintes usam o cache. O relatório sai em `outputs/relatorio.md`, com a tabela de achados acima (hedge sugerido: CAGR 23,05%, Sharpe 0,71 sobre o CDI; sem BTC: 14,29% e 0,33).

## Licença

MIT — ver `LICENSE`.
