# FinanceFlow

**Projeto de software | Python 3.12 · SQLite · Streamlit · Plotly**

[![Tests](https://github.com/brcmorales/financeflow-python/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/brcmorales/financeflow-python/actions/workflows/tests.yml)

[English](#english) · [Testes / Tests](https://github.com/brcmorales/financeflow-python/actions)

Painel de finanças pessoais em reais. Consulte o saldo do mês, identifique quais categorias concentram as despesas e exporte os lançamentos para uma planilha.

| Demonstração | Receitas | Despesas | Saldo mensal |
| --- | ---: | ---: | ---: |
| 4 lançamentos fictícios | R$ 5.000,00 | R$ 1.750,00 | R$ 3.250,00 |

## Visão rápida

- Painel mensal de receitas, despesas e saldo, com gráficos por categoria.
- Armazenamento local em SQLite e exportação CSV compatível com planilhas brasileiras.
- Modo demonstração com dados fictícios, sem acesso a registros privados.
- Testes de validação, precisão monetária, datas, CSV e integração do painel.

## Arquitetura

```text
Streamlit (app.py) → ledger.py → SQLite local
         └── gráficos Plotly / exportação CSV
```

## Executar no Windows

No terminal da pasta do projeto, com Python 3.12 instalado, execute

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost
```

Abra [localhost:8501](http://localhost:8501). A demonstração exibe o mesmo cenário em qualquer mês e não acessa o banco pessoal. Para começar, desative **Demonstração** na barra lateral, escolha a data e o tipo, informe a categoria e o valor positivo e clique em **Salvar**. Use 1250,90 ou 1250.90. Selecione o mês da operação para conferir o resultado.

O saldo considera apenas o período selecionado. **Baixar CSV** exporta esse período em UTF-8 com ponto e vírgula e vírgula decimal. O arquivo local financeflow.sqlite3 contém os dados em texto claro. Faça backup com o aplicativo fechado. A aplicação é individual e não tem autenticação. Mantenha o servidor em localhost.

## English

FinanceFlow is a local, single-user BRL dashboard. It expands on the idea behind the original FinanceFlow command-line project with a separate implementation for the web. It was developed with AI assistance.

### Linux / macOS

From the repository root with Python 3.12 installed, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address localhost
```

Open [localhost:8501](http://localhost:8501). The Portuguese interface starts with sample data. Turn off **Demonstração** to use SQLite. Choose **Receita** for income or **Despesa** for expenses. Enter a positive value without thousands separators and select **Salvar**. Choose the matching month and download its CSV with **Baixar CSV**.

### Design and testing

- [app.py](app.py) handles the sidebar, monthly metrics, category chart and CSV download.
- [ledger.py](ledger.py) stores signed integer cents and ISO dates using parameterized SQLite queries. Set FINANCEFLOW_DB to choose another database path. The monthly balance excludes previous months.
- [test_financeflow.py](test_financeflow.py) checks precision, date boundaries, input validation, CSV quoting and the dashboard with an isolated temporary database.

Keep the app local. The database is unencrypted and shared by all sessions of the same server. Demo mode never reads personal records.

Run tests in the activated virtual environment (on Windows, replace python with .venv\\Scripts\\python.exe).

```bash
python -m pip install pytest
python -m pytest -q
```
