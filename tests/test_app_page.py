"""Drive the Streamlit page itself, without a browser or network."""

from pathlib import Path

import pytest

streamlit = pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

from reversedcf.data import CompanyValuationInputs

APP = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"


@pytest.fixture
def page():
    return AppTest.from_file(str(APP), default_timeout=60).run()


def slider(page, label):
    return next(item for item in page.slider if item.label == label)


def test_page_survives_a_wacc_close_to_terminal_growth(page):
    slider(page, "WACC").set_value(0.04).run()

    assert [error.value for error in page.exception] == []


def load_company(page, monkeypatch, fcf_margin):
    company = CompanyValuationInputs(
        ticker="XYZ",
        company_name="Example Co",
        current_share_price=50.0,
        market_cap=500e9,
        enterprise_value=500e9,
        current_revenue=100e9,
        fcf_margin=fcf_margin,
        net_debt=0.0,
        shares_outstanding=10e9,
        source="unit-test",
        as_of="2026-01-01",
    )
    streamlit.cache_data.clear()
    monkeypatch.setattr("reversedcf.data.load_company_valuation_inputs", lambda query: company)
    page.text_input[0].set_value("XYZ")
    page.button[0].click().run()
    return " ".join(warning.value for warning in page.warning)


def test_page_says_when_the_company_has_no_fcf_margin(page, monkeypatch):
    warnings = load_company(page, monkeypatch, fcf_margin=None)

    assert "Missing from live data: FCF margin" in warnings


def test_page_says_when_it_cannot_use_the_fcf_margin(page, monkeypatch):
    warnings = load_company(page, monkeypatch, fcf_margin=-0.20)

    assert "FCF margin of -20.0%" in warnings
    assert "the model uses 1.0%" in warnings
