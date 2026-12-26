# Reverse DCF Valuation Model

[![tests](https://github.com/mehul532/reverse-dcf-valuation-model/actions/workflows/tests.yml/badge.svg)](https://github.com/mehul532/reverse-dcf-valuation-model/actions/workflows/tests.yml)

Reverse DCF Valuation Model is an educational Python project for equity
research-style valuation analysis. It estimates what operating and valuation
assumptions are implied by a current market value.

This is not financial advice. The model does not predict stock prices, and it
should not be treated as an investment recommendation. Outputs depend heavily on
the selected assumptions.

![Reverse DCF dashboard with valuation, required revenue growth, sensitivity table, and scenario comparison](assets/dashboard.png)

Dashboard using the bundled sample AAPL inputs: 8% revenue CAGR, 27% FCF margin,
8% WACC, 2.5% terminal growth, and a five-year forecast. These sample inputs are
for demonstration and are not current market data.

## Example result

With those sample inputs, the base-case DCF gives $166.76 per share against an
observed $190.00. Holding margin, WACC, and terminal growth at their base
values, matching the $2.85T market enterprise value requires 11.2% annual
revenue growth over five years. Apple grew 8.5% a year from fiscal 2019 to fiscal
2024, and the sources are in
[`aapl_history.csv`](data/sample_inputs/aapl_history.csv). The full write-up, including the other solved assumptions and the
sensitivity table, is in
[`reports/aapl_reverse_dcf_report.md`](reports/aapl_reverse_dcf_report.md).

## Motivation

A normal discounted cash flow model asks:

> What is this company worth under my assumptions?

A reverse DCF asks:

> What assumptions are already priced into the current market value?

That framing is useful because valuation debates often come down to whether the
market-implied revenue growth, free cash flow margin, discount rate, or terminal
value assumptions look plausible relative to a company's history and competitive
position.

## Features

- Standard DCF engine with dataclass-based inputs, projections, and valuation outputs.
- Reverse DCF solvers for revenue CAGR, FCF margin, WACC, and terminal growth.
- Sensitivity tables for share price, required growth, and required margin.
- Bear/base/bull/market-implied scenario analysis.
- Historical comparison helpers for growth and margin context.
- Manual JSON/CSV input fallback for reproducible case studies.
- Matplotlib report figures and stock pitch-style markdown reports.
- Typer CLI and Streamlit dashboard.
- Beginner notebooks for basic DCF, reverse solving, and case study workflow.

## Methodology

The model projects revenue over an explicit forecast period, applies a constant
free cash flow margin, discounts projected FCF at WACC, and estimates terminal
value with the Gordon Growth method:

```text
Enterprise Value = PV(forecast FCF) + PV(terminal value)
Equity Value = Enterprise Value - Net Debt
Implied Share Price = Equity Value / Shares Outstanding
```

Net debt is debt minus cash and short-term investments. Negative net debt
represents net cash, which increases equity value in the bridge from enterprise
value to equity value.

Reverse DCF solvers use numerical root finding to identify the assumption that
makes modeled enterprise value approximately equal the selected market enterprise
value.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

Run a bundled case study:

```bash
python scripts/run_aapl_case_study.py
python scripts/run_msft_case_study.py
```

Generate a report from a manual input file:

```bash
python scripts/generate_report.py \
  --input data/sample_inputs/aapl.json \
  --output reports/sample_report.md
```

## CLI Usage

```bash
python -m reversedcf.cli --help
python -m reversedcf.cli run-case-study --ticker AAPL
python -m reversedcf.cli solve-growth \
  --target-enterprise-value 2850000000000 \
  --current-revenue 391000000000 \
  --fcf-margin 0.27
python -m reversedcf.cli generate-report
```

## Streamlit Dashboard

```bash
streamlit run app/streamlit_app.py
```

The dashboard lets users search by ticker or common company name, then attempts
to load available market and financial statement data from yfinance. Loaded
values prefill the sidebar, but every field remains editable because live
financial data can be incomplete, stale, or labeled inconsistently.

Users can enter or adjust revenue, market enterprise value, net debt, shares
outstanding, current share price, WACC, terminal growth, and FCF margin. The app
can solve for market-implied revenue CAGR, FCF margin, WACC, or terminal growth,
then show the DCF valuation, sensitivity table, and scenario comparison chart.
The solver matches the market enterprise value field. The share price only feeds
the upside and downside figures, so update both fields together.
After a company is loaded, the app also shows a compact data quality audit,
historical comparison when statement history is available, and a markdown report
download built from the current editable assumptions.

## Sample Outputs

Generated artifacts are written to `reports/`:

- `reports/aapl_reverse_dcf_report.md`
- `reports/msft_reverse_dcf_report.md`
- `reports/sample_report.md`
- `reports/figures/*_revenue_forecast.png`
- `reports/figures/*_fcf_forecast.png`
- `reports/figures/*_sensitivity_heatmap.png`
- `reports/figures/*_scenario_prices.png`

## Data Inputs

Manual input files live in `data/sample_inputs/`. Enter money in actual dollars
and shares as an actual count, as the bundled case studies do. The reports add
the M, B, and T suffixes themselves, so inputs in millions come out wrong.
Enter margins and rates as decimals, such as `0.27` for 27%.

Required fields:

- `ticker`
- `company_name`
- `current_share_price`
- `market_cap`
- `enterprise_value`
- `current_revenue`
- `fcf_margin`
- `net_debt`
- `shares_outstanding`

## Limitations

- The output is only as good as the assumptions.
- WACC and terminal value assumptions often drive a large share of DCF value: the terminal value is 79% of enterprise value in the AAPL sample and 80% in the MSFT one.
- Constant growth and constant margin assumptions simplify real company behavior. There is no separate tax or reinvestment line, so faster growth costs nothing in the model.
- Loaded free cash flow is operating cash flow minus capital expenditure, which is after interest and before the cost of stock compensation.
- Live financial data APIs can be incomplete or inconsistent; manual inputs are included for reproducibility.
- The model estimates assumptions implied by current valuation. It does not prove that a stock is undervalued or overvalued.

## References And Inspiration

- Discounted cash flow valuation and enterprise value frameworks used in equity research.
- Reverse DCF analysis popularized in public market valuation discussions.
- Standard corporate finance concepts: WACC, free cash flow, terminal value, and sensitivity analysis.
