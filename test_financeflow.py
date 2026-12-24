import pytest
from streamlit.testing.v1 import AppTest

from ledger import add, brl, cents, month, report, summary


@pytest.mark.parametrize("value", ["", "0", "-1", "NaN", "0.001", "1.200,30"])
def test_invalid_amount(value):
    with pytest.raises(ValueError):
        cents(value)


def test_precision():
    assert cents("0,1") + cents("0.20") == 30
    assert brl(-123456789) == "-R$ 1.234.567,89"


def test_month(tmp_path):
    db = tmp_path / "test.db"
    for day, kind, value in [("2025-12-31", "Receita", "5"),
                             ("2026-01-01", "Despesa", "1.20"),
                             ("2026-01-31", "Despesa", "2"),
                             ("2026-02-01", "Receita", "10")]:
        add(db, day, "Casa", kind, value)
    assert summary(month(db, "2026-01")) == (0, 320, {"Casa": 320})
    assert summary(month(db, "2026-02")) == (1000, 0, {})
    assert month(db, "2026-03") == []


@pytest.mark.parametrize("category", [" ", "=1+2", " @test"])
def test_category(tmp_path, category):
    with pytest.raises(ValueError):
        add(tmp_path / "test.db", "2026-02-01", category, "Receita", "5")


def test_csv():
    data = report([("2026-01-01", "Café; pão", -125)])
    assert '2026-01-01;"Café; pão";-1,25' in data.decode("utf-8-sig")


def test_dashboard(tmp_path, monkeypatch):
    db = tmp_path / "ui.db"
    monkeypatch.setenv("FINANCEFLOW_DB", str(db))
    app = AppTest.from_file("app.py", default_timeout=15).run()
    assert not app.exception
    assert app.metric[2].value == "R$ 3.250,00"
    assert not db.exists()
    app.toggle[0].set_value(False).run()
    assert app.metric[2].value == "R$ 0,00"
    app.text_input[0].input("Café")
    app.text_input[1].input("7,50")
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[2].value == "-R$ 7,50"
