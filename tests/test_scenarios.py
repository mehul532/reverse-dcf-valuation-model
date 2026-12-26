import pytest

from reversedcf.dcf import DCFInputs
from reversedcf.financials import historical_revenue_cagr
from reversedcf.scenarios import default_scenarios, run_scenario, run_scenarios


def test_scenario_upside_downside_math():
    inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.0,
        fcf_margin=0.10,
        forecast_years=2,
        wacc=0.10,
        terminal_growth=0.0,
        net_debt=0.0,
        shares_outstanding=10.0,
    )

    result = run_scenario("Base", inputs, current_share_price=5.0)

    assert result.upside_downside == pytest.approx(result.implied_share_price / 5.0 - 1)


def test_historical_revenue_cagr_calculation():
    assert historical_revenue_cagr([100, 110, 121]) == pytest.approx(0.10)


def test_default_scenarios_allow_a_wacc_close_to_terminal_growth():
    inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.05,
        fcf_margin=0.20,
        forecast_years=5,
        wacc=0.04,
        terminal_growth=0.025,
        net_debt=0.0,
        shares_outstanding=10.0,
    )

    bull = default_scenarios(inputs)[2]

    assert bull.name == "Bull"
    assert bull.inputs.terminal_growth < bull.inputs.wacc < inputs.wacc


def test_default_scenarios_are_ordered_and_include_the_market_price():
    inputs = DCFInputs(391e9, 0.08, 0.27, 5, 0.08, 0.025, -50e9, 15.263e9)

    results = run_scenarios(default_scenarios(inputs, target_enterprise_value=2.85e12))

    price = {result.name: result.implied_share_price for result in results}
    growth = {result.name: result.revenue_cagr for result in results}
    assert growth["Bear"] < growth["Base"] < growth["Bull"]
    assert price["Bear"] < price["Base"] < price["Bull"]
    assert price["Market Implied"] == pytest.approx((2.85e12 + 50e9) / 15.263e9)
