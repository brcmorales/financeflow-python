"""Run with streamlit run app.py."""
import os
from datetime import date

import plotly.graph_objects as go
import streamlit as st

from ledger import add, brl, month, report, summary

st.set_page_config(page_title="FinanceFlow", layout="wide")
st.title("FinanceFlow")
demo = st.sidebar.toggle("Demonstração", value=True)
today = date.today()
year = st.sidebar.number_input("Ano", 1900, 2100, today.year)
number = st.sidebar.selectbox("Mês", range(1, 13), index=today.month - 1,
                              format_func=lambda n: date(2000, n, 1).strftime("%m"))
period = f"{year}-{number:02}"
path = os.getenv("FINANCEFLOW_DB", "financeflow.sqlite3")
if demo:
    st.caption("Dados fictícios para o mês selecionado. Desative a demonstração para registrar lançamentos.")
    rows = [(period + day, category, amount) for day, category, amount in [
        ("-01", "Salário", 500000), ("-05", "Aluguel", -120000),
        ("-08", "Alimentação", -35000), ("-12", "Transporte", -20000)]]
else:
    with st.sidebar.form("entry", clear_on_submit=True):
        st.subheader("Novo lançamento")
        day = st.date_input("Data", today if period == today.isoformat()[:7]
                            else date(year, number, 1), min_value=date(1900, 1, 1),
                            max_value=date(2100, 12, 31))
        kind = st.radio("Tipo", ["Despesa", "Receita"], horizontal=True)
        category = st.text_input("Categoria", max_chars=50)
        value = st.text_input("Valor (R$)", placeholder="125,90")
        if st.form_submit_button("Salvar", type="primary"):
            try:
                add(path, day.isoformat(), category, kind, value)
                st.success(f"Salvo em {day:%m/%Y}.")
            except ValueError as error:
                st.error(str(error))
    rows = month(path, period)

income, spent, groups = summary(rows)
st.subheader(f"Visão mensal · {number:02}/{year}")
for col, label, amount in zip(st.columns(3), ["Receitas", "Despesas", "Saldo do mês"],
                              [income, spent, income - spent]):
    col.metric(label, brl(amount), border=True)

if not rows:
    st.info("Nenhum lançamento neste mês. Use o formulário na barra lateral.")
else:
    left, right = st.columns([2, 3])
    left.subheader("Despesas por categoria")
    if groups:
        ordered = sorted(groups, key=groups.get)
        fig = go.Figure(go.Bar(y=ordered, x=[groups[k] / 100 for k in ordered],
                               orientation="h", marker_color="#0D9488",
                               text=[brl(groups[k]) for k in ordered],
                               hovertemplate="%{y} · %{text}<extra></extra>"))
        fig.update_layout(height=max(240, 45 * len(groups)), yaxis_type="category",
                          margin=dict(l=0, t=10, r=10, b=10), xaxis_title="Reais")
        left.plotly_chart(fig)
    else:
        left.caption("Sem despesas no período.")
    right.subheader("Lançamentos")
    right.dataframe([{"Data": date.fromisoformat(d).strftime("%d/%m/%Y"),
                      "Categoria": c, "Valor": brl(a)} for d, c, a in rows],
                    hide_index=True)
    right.download_button("Baixar CSV", report(rows), f"financeflow-{period}.csv", "text/csv")
