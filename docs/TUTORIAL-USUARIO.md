# Tutorial de usuário — hedge-monetary-crisis

Este projeto responde uma pergunta prática: **existe um portfólio que protege o capital brasileiro em cenários de crise monetária global (reset, CBDC, hiperinflação, desdolarização)?**

Não é conselho de investimento. É análise quantitativa que ajuda a decidir com dados.

## O que o projeto faz

1. **Baixa dados históricos 2007-2025** de dólar, ouro, prata, Bitcoin, commodities, índice do dólar (DXY), S&P 500 e Ibovespa
2. **Calcula correlações** entre esses ativos para entender quem sobe e quem cai junto
3. **Mede o que aconteceu em 5 crises reais:** Lehman (2008), COVID choque (fev-mar 2020), COVID recuperação (abr-dez 2020), Rússia-Ucrânia (2022), SVB (2023)
4. **Testa um portfólio hedge sugerido** contra dois baseline: 100% Selic e 60/40 global
5. **Compara com portfólios ótimos matemáticos** (Markowitz + CVaR) para saber se dá pra melhorar
6. **Entrega tudo em um relatório Markdown + planilha Excel + gráficos**

## Como rodar

Você precisa ter [uv](https://github.com/astral-sh/uv) instalado (`brew install uv` no Mac).

Depois:

```bash
cd ~/projetos/hedge-monetary-crisis
uv venv --python 3.12
uv pip install yfinance pandas numpy matplotlib openpyxl tabulate
.venv/bin/python run.py
```

Vai levar cerca de 2-3 minutos na primeira vez (baixa dados de Yahoo Finance). Nas próximas execuções fica em ~30 segundos porque usa cache CSV.

## Como ler os resultados

Abra `outputs/relatorio.md` em qualquer editor de Markdown. É a peça central. Contém:

- **Seção 1:** Universo de ativos e amostra
- **Seção 2:** Matriz de correlação (quem se move junto)
- **Seção 3:** Comportamento em cada crise (retorno acumulado e max drawdown)
- **Seção 4:** Backtest dos três portfólios com métricas comparadas
- **Seção 5:** Otimização PO (Markowitz + CVaR)
- **Seção 6:** Conclusões

## O que fazer com o resultado

- **Se você quer decidir uma alocação real:** leia primeiro a seção 4 (métricas comparadas) e a seção 5 (portfólios ótimos). Compare com o seu portfólio atual. Nunca copie e cole — o resultado é histórico e depende de premissas (custo zero, sem imposto, câmbio linear).

- **Se você quer entender o tradeoff:** olhe as tabelas de crise (seção 3). Ativo que se comportou bem em várias crises diferentes é candidato robusto a hedge; ativo que arrebentou em uma crise específica pode ser azar amostral.

- **Se você quer testar outra tese:** edite `HEDGE_WEIGHTS` em `src/backtest.py` com as suas ponderações e rode `run.py` de novo. O gráfico da fronteira eficiente vai reposicionar seu portfólio comparado ao ótimo Markowitz.

## Problemas conhecidos

- **Yahoo Finance às vezes falha em algum ticker.** Se ver `SEM DADOS — pulado` no console, é só isso. Rode de novo.
- **BTC só existe desde set/2014.** Nas crises anteriores a essa data, BTC aparece como `NaN` na tabela.
- **Selic é proxy.** yfinance não expõe CDI/Selic — o projeto usa faixas históricas por período. Se você quer precisão contábil, use dados do BCB.

## Perguntas frequentes

**Isso é recomendação de investimento?**
Não. É estudo quantitativo. Consulte um assessor certificado antes de aplicar capital real.

**Por que rebalanceamento trimestral e não mensal?**
Reduz custos de transação e efeito de whipsaw. Para testar outras frequências, altere `rebalance_freq="QE"` em `run.py` para `"ME"` (mensal) ou `"YE"` (anual).

**Por que o Sharpe da Selic aparece negativo?**
Porque foi calculado descontando 10% de risk-free anual. Como a Selic média do período não bateu 10% ao ano constante, o excess return fica negativo. É um artefato da fórmula, não da estratégia.
