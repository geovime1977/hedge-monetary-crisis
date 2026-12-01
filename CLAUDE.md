# Diretiva de Contexto Global

Sempre consulte as configurações, comandos e subagentes definidos em `~/.claude/` antes de executar tarefas complexas.

---

# CLAUDE.md — hedge-monetary-crisis

## Sobre este projeto

- **O que faz:** Análise quantitativa de portfólio de hedge para brasileiro contra cenário de crise monetária global (reset / CBDC / hiperinflação / desdolarização). Baixa dados 2007-2025, mede correlações, backtest de portfólio + otimização PO (Markowitz + CVaR).
- **Stack:** Python 3.12 (venv via uv) · eixo-dados-fin · yfinance · pandas · numpy · matplotlib · openpyxl · tabulate
- **Como rodar:** `.venv/bin/python run.py`
- **Status:** ativo — v2 (2026-12-01): PTAX e CDI oficiais, calendário brasileiro, tudo em reais. Próximos: cardinalidade via MILP e validação fora da amostra.

## Localização

- **Local:** `~/projetos/hedge-monetary-crisis/`
- **GitHub:** `https://github.com/geovime1977/hedge-monetary-crisis` (privado)
- **Backup:** `onedrive-eixoestrategico10:projetos/hedge-monetary-crisis`
- **Nota no vault:** `geovime1977 — Repositórios GitHub.md` (seção hedge-monetary-crisis) + `Tino/COMO USAR.md`
- **Nota temática relacionada:** `02 - Pesquisas e Estudos/Ativas/The Economist — World Ahead 2026 — Análise Simbólica.md` (contexto simbólico que motivou o estudo)

## Comandos principais

```bash
# Setup
cd ~/projetos/hedge-monetary-crisis
uv venv --python 3.12
uv pip install -r requirements.txt

# Rodar pipeline completo
.venv/bin/python run.py

# Rodar módulos isolados
.venv/bin/python -m src.data           # apenas download/cache
.venv/bin/python -m src.correlations   # (não tem __main__; importar em REPL)

# Backup
rclone copy . onedrive-eixoestrategico10:projetos/hedge-monetary-crisis \
  --exclude ".venv/**" --exclude "__pycache__/**" --exclude ".git/**" --exclude "outputs/cache/**"
```

## Contexto relevante

- **Skill mãe:** `finance-quant` (`~/.claude/skills/finance-quant/SKILL.md`) — contém o template canônico de otimização de portfólio que este projeto formalizou
- **Dependências externas:** yfinance depende do Yahoo Finance (pode falhar em algum ticker; retry resolve)
- **Cache:** `outputs/cache/prices_*.csv` — regenerado automaticamente se apagado
- **Ressalvas metodológicas:** ver seção 6 do `outputs/relatorio.md`. Resultados da v1 não devem ser citados (`README.md`, tabela de mudanças).
- **Motivação:** análise simbólica da capa The Economist World Ahead 2026 identificou janela jun-jul 2026 como possível ponto crítico (4 jul = 250 anos EUA + Copa em curso + cifrão vermelho quebrado no antípoda da bandeira EUA). Este projeto quantifica os hedges possíveis para esse cenário.

## Governança e riscos

- **Dados sensíveis que entram:** nenhum
- **Indicador de sucesso:** CDI e PTAX iguais ao BCB; testes do modelo passando
- **Riscos principais:** viés de escolha do BTC; otimização na própria amostra; Yahoo não é fonte primária
- **HITL (revisão humana):** 100% antes de qualquer uso; não é recomendação de investimento
- **Próxima revisão:** 2027-03-01
- **Decisão de continuidade:** continuar
- **Última verificação:** 2026-12-01
