from dataclasses import replace

import pytest

from reversedcf.dcf import DCFInputs, enterprise_value
from reversedcf.reverse import (
    solve_required_fcf_margin,
    solve_required_terminal_growth,
    solve_required_wacc,
    solve_required_revenue_cagr,
)


def test_solver_recovers_known_revenue_cagr():
    base_inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.05,
        fcf_margin=0.20,
        forecast_years=5,
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=0.0,
        shares_outstanding=10.0,
    )
    target_inputs = replace(base_inputs, revenue_cagr=0.12)
    target_ev = enterprise_value(target_inputs)

    solved = solve_required_revenue_cagr(target_ev, base_inputs)

    assert solved == pytest.approx(0.12, abs=1e-8)


def test_solver_recovers_known_fcf_margin():
    base_inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.08,
        fcf_margin=0.15,
        forecast_years=5,
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=0.0,
        shares_outstanding=10.0,
    )
    target_inputs = replace(base_inputs, fcf_margin=0.27)
    target_ev = enterprise_value(target_inputs)

    solved = solve_required_fcf_margin(target_ev, base_inputs)

    assert solved == pytest.approx(0.27, abs=1e-8)


def test_solver_recovers_known_wacc():
    base_inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.08,
        fcf_margin=0.20,
        forecast_years=5,
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=0.0,
        shares_outstanding=10.0,
    )
    target_inputs = replace(base_inputs, wacc=0.11)
    target_ev = enterprise_value(target_inputs)

    solved = solve_required_wacc(target_ev, base_inputs)

    assert solved == pytest.approx(0.11, abs=1e-8)


def test_solver_recovers_known_terminal_growth():
    base_inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.08,
        fcf_margin=0.20,
        forecast_years=5,
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=0.0,
        shares_outstanding=10.0,
    )
    target_inputs = replace(base_inputs, terminal_growth=0.035)
    target_ev = enterprise_value(target_inputs)

    solved = solve_required_terminal_growth(target_ev, base_inputs)

    assert solved == pytest.approx(0.035, abs=1e-8)


SAMPLE_INPUTS = DCFInputs(
    current_revenue=100.0,
    revenue_cagr=0.08,
    fcf_margin=0.20,
    forecast_years=5,
    wacc=0.09,
    terminal_growth=0.025,
    net_debt=0.0,
    shares_outstanding=10.0,
)


@pytest.mark.parametrize("terminal_growth", [0.03, 0.04, 0.05])
def test_wacc_solver_handles_terminal_growth_at_or_above_its_lower_bound(terminal_growth):
    base_inputs = replace(SAMPLE_INPUTS, terminal_growth=terminal_growth)
    target_ev = enterprise_value(replace(base_inputs, wacc=0.075))

    assert solve_required_wacc(target_ev, base_inputs) == pytest.approx(0.075, abs=1e-8)


@pytest.mark.parametrize("wacc", [0.05, 0.04])
def test_terminal_growth_solver_handles_wacc_at_or_below_its_upper_bound(wacc):
    base_inputs = replace(SAMPLE_INPUTS, wacc=wacc)
    target_ev = enterprise_value(replace(base_inputs, terminal_growth=0.015))

    solved = solve_required_terminal_growth(target_ev, base_inputs)

    assert solved == pytest.approx(0.015, abs=1e-8)
