"""Reports built from a bundled input file by scripts/generate_report.py."""

from pathlib import Path

import pytest

from scripts import generate_report

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "sample_inputs"


@pytest.fixture
def build(monkeypatch, tmp_path):
    monkeypatch.setattr(generate_report, "ROOT", tmp_path)

    def build_report(ticker="aapl", **assumptions):
        output = tmp_path / "report.md"
        generate_report.build_report(SAMPLES / f"{ticker}.json", output, **assumptions)
        return output.read_text(encoding="utf-8")

    return build_report


def test_report_never_invents_a_growth_history(build):
    report = build(revenue_cagr=0.30)

    assert "28.0%" not in report  # was "Historical revenue growth": the assumption minus 2 points
    assert "historical revenue growth |" not in report


def test_report_labels_typed_in_history_as_assumed(build):
    report = build(historical_growth=0.06, historical_margin=0.27)

    assert "| Assumed historical revenue growth | 6.0% |" in report
    assert "| Assumed historical FCF margin | 27.0% |" in report


def test_case_study_history_comes_from_the_annual_statements(build):
    history = generate_report.load_history(SAMPLES / "aapl_history.csv")

    assert history["historical_growth"] == pytest.approx((391_035 / 260_174) ** (1 / 5) - 1)
    assert history["historical_margin"] == pytest.approx(0.26140, abs=5e-6)  # worked by hand
    report = build(**history)
    assert "| Revenue growth, fiscal 2019 to 2024 | 8.5% |" in report
    assert "| Average FCF margin, fiscal 2019 to 2024 | 26.1% |" in report


def test_report_allows_a_wacc_close_to_terminal_growth(build):
    assert "| Bull |" in build(wacc=0.04, terminal_growth=0.025)


def test_report_states_the_base_case_price(build):
    assert "implied share price of $166.76" in build()
