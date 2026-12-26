"""Loading a company, with a stand-in for yfinance (no network)."""

import sys
from types import SimpleNamespace

import pandas as pd
import pytest

from reversedcf.data import load_company_valuation_inputs_from_yfinance
from reversedcf.dcf import DCFInputs, run_dcf
from reversedcf.scenarios import market_implied_scenario


def _statement(rows):
    years = pd.to_datetime(["2025-12-31", "2024-12-31"])
    return pd.DataFrame({year: rows for year in years})


@pytest.fixture
def load(monkeypatch):
    """Load a company worth 400B with 20B debt, 10B cash and 40B short-term investments."""

    def load_company(**info):
        facts = {
            "currentPrice": 400.0,
            "marketCap": 400e9,
            "sharesOutstanding": 1e9,
            "enterpriseValue": 370e9,
            "currency": "USD",
            "financialCurrency": "USD",
        }
        stock = SimpleNamespace(
            get_info=lambda: {**facts, **info},
            fast_info={},
            financials=_statement({"Total Revenue": 100e9}),
            cashflow=_statement({"Operating Cash Flow": 30e9, "Capital Expenditure": -10e9}),
            balance_sheet=_statement(
                {
                    "Total Debt": 20e9,
                    "Cash And Cash Equivalents": 10e9,
                    "Cash Cash Equivalents And Short Term Investments": 50e9,
                }
            ),
        )
        monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(Ticker=lambda ticker: stock))
        return load_company_valuation_inputs_from_yfinance("XYZ")

    return load_company


def test_market_implied_case_returns_the_market_price(load):
    company = load()
    inputs = DCFInputs(
        current_revenue=company.current_revenue,
        revenue_cagr=0.05,
        fcf_margin=company.fcf_margin,
        forecast_years=5,
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=company.net_debt,
        shares_outstanding=company.shares_outstanding,
    )

    scenario = market_implied_scenario(company.enterprise_value, inputs)

    assert company.fcf_margin == pytest.approx(0.20)
    assert company.net_debt == pytest.approx(-30e9)
    assert run_dcf(scenario.inputs).implied_share_price == pytest.approx(400.0)


def test_statements_in_another_currency_are_refused(load):
    with pytest.raises(ValueError, match="TWD"):
        load(financialCurrency="TWD")
