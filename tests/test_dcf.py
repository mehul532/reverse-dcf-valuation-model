import pytest

from reversedcf.dcf import (
    DCFInputs,
    enterprise_value,
    implied_share_price,
    run_dcf,
    terminal_value,
)


def test_enterprise_value_simple_known_example():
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

    expected = 10 / 1.1 + 10 / 1.1**2 + 100 / 1.1**2

    assert enterprise_value(inputs) == pytest.approx(expected)


def test_terminal_value_validation_when_wacc_not_above_terminal_growth():
    with pytest.raises(ValueError, match="WACC must be greater"):
        terminal_value(final_fcf=10.0, wacc=0.03, terminal_growth=0.03)


def test_fcf_margin_typed_as_a_percentage_is_rejected():
    with pytest.raises(ValueError, match="use 0.27 for 27%"):
        DCFInputs(100.0, 0.05, 27, 5, 0.09, 0.025, 0.0, 10.0)


def test_aapl_sample_matches_the_hand_calculation():
    # Growth equals WACC, so each forecast year is worth one current year of FCF today.
    inputs = DCFInputs(391e9, 0.08, 0.27, 5, 0.08, 0.025, -50e9, 15.263e9)
    expected_ev = 391e9 * 0.27 * (5 + 1.025 / 0.055)
    expected_price = (expected_ev + 50e9) / 15.263e9

    valuation = run_dcf(inputs)

    assert valuation.enterprise_value == pytest.approx(expected_ev)
    assert valuation.implied_share_price == pytest.approx(expected_price)
    assert implied_share_price(inputs) == pytest.approx(expected_price)
    assert round(expected_price, 2) == 166.76  # the README's example
