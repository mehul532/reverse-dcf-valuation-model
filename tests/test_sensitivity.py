from dataclasses import replace

import pandas as pd
import pytest

from reversedcf.dcf import DCFInputs, enterprise_value, implied_share_price
from reversedcf.sensitivity import (
    sensitivity_table_required_growth,
    sensitivity_table_required_margin,
    sensitivity_table_share_price,
)


def test_sensitivity_table_shape_and_labels():
    inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.05,
        fcf_margin=0.20,
        forecast_years=5,
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=10.0,
        shares_outstanding=10.0,
    )

    table = sensitivity_table_share_price(
        inputs,
        wacc_values=[0.08, 0.09],
        terminal_growth_values=[0.02, 0.03, 0.04],
    )

    assert table.shape == (2, 3)
    assert list(table.index) == ["8.0%", "9.0%"]
    assert list(table.columns) == ["2.0%", "3.0%", "4.0%"]


def test_sensitivity_table_marks_invalid_terminal_growth_as_nan():
    inputs = DCFInputs(
        current_revenue=100.0,
        revenue_cagr=0.05,
        fcf_margin=0.20,
        forecast_years=5,
        wacc=0.09,
        terminal_growth=0.025,
        net_debt=10.0,
        shares_outstanding=10.0,
    )

    table = sensitivity_table_share_price(
        inputs,
        wacc_values=[0.04],
        terminal_growth_values=[0.03, 0.04],
    )

    assert table.loc["4.0%", "3.0%"] > 0
    assert pd.isna(table.loc["4.0%", "4.0%"])


BASE_INPUTS = DCFInputs(
    current_revenue=100.0,
    revenue_cagr=0.05,
    fcf_margin=0.20,
    forecast_years=5,
    wacc=0.09,
    terminal_growth=0.025,
    net_debt=10.0,
    shares_outstanding=10.0,
)


def test_required_tables_leave_impossible_cells_empty():
    growth = sensitivity_table_required_growth(400.0, BASE_INPUTS, [0.02, 0.09], [0.20])
    margin = sensitivity_table_required_margin(400.0, BASE_INPUTS, [0.02, 0.09], [0.05])

    assert pd.isna(growth.iloc[0, 0]) and pd.isna(margin.iloc[0, 0])
    for solved in ({"revenue_cagr": growth.iloc[1, 0]}, {"fcf_margin": margin.iloc[1, 0]}):
        assert enterprise_value(replace(BASE_INPUTS, **solved)) == pytest.approx(400.0)


def test_inputs_that_round_to_the_same_label_keep_their_own_values():
    table = sensitivity_table_share_price(BASE_INPUTS, [0.0900, 0.0904], [0.025])

    expected = [implied_share_price(replace(BASE_INPUTS, wacc=wacc)) for wacc in (0.0900, 0.0904)]
    assert table.iloc[:, 0].tolist() == pytest.approx(expected)
