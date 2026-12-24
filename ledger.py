"""Local BRL ledger. Amounts are stored as integer cents."""
import csv
import io
import re
import sqlite3
from contextlib import closing
from datetime import date


def cents(value):
    match = re.fullmatch(r"([0-9]{1,10})(?:[.,]([0-9]{1,2}))?", value.strip())
    if not match:
        raise ValueError("Use 1250,90 ou 1250.90, sem separador de milhar.")
    units, fraction = match.groups()
    result = int(units) * 100 + int((fraction or "").ljust(2, "0"))
    if not result:
        raise ValueError("O valor deve ser maior que zero.")
    return result


def brl(amount):
    units, fraction = divmod(abs(amount), 100)
    formatted = f"{units:,}".replace(",", ".")
    return ("-" if amount < 0 else "") + f"R$ {formatted},{fraction:02}"


def connect(path):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY, day TEXT NOT NULL,
        category TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount != 0)
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS entries_day ON entries(day)")
    return db


def add(path, day, category, kind, value):
    category = " ".join(category.split())
    if not category or len(category) > 50 or category[0] in "=+-@":
        raise ValueError("Informe uma categoria válida com até 50 caracteres.")
    if kind not in ("Receita", "Despesa"):
        raise ValueError("Tipo inválido.")
    amount = cents(value) * (1 if kind == "Receita" else -1)
    with closing(connect(path)) as db, db:
        db.execute("INSERT INTO entries(day,category,amount) VALUES(?,?,?)",
                   (date.fromisoformat(day).isoformat(), category, amount))


def month(path, period):
    date.fromisoformat(period + "-01")
    with closing(connect(path)) as db:
        return db.execute("""SELECT day, category, amount FROM entries
            WHERE day BETWEEN ? AND ? ORDER BY day, id""",
            (period + "-01", period + "-31")).fetchall()


def summary(rows):
    income, expenses = 0, {}
    for _, category, amount in rows:
        if amount > 0:
            income += amount
        else:
            expenses[category] = expenses.get(category, 0) - amount
    return income, sum(expenses.values()), expenses


def report(rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter=";")
    writer.writerow(["Data", "Categoria", "Valor (BRL)"])
    for day, category, amount in rows:
        units, fraction = divmod(abs(amount), 100)
        sign = "-" if amount < 0 else ""
        writer.writerow([day, category, f"{sign}{units},{fraction:02}"])
    return stream.getvalue().encode("utf-8-sig")
