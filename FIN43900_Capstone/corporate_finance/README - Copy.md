# Apple Inc. (AAPL) — FIN 43900 Project 1 Model

## Decision context
- Intended user: buy-side investment committee with no current position.
- Target: Apple Inc. (NASDAQ: AAPL), common equity.
- Current thesis: **WATCH / DEFER** pending stronger evidence on sustainable growth, cash-flow conversion, and Greater China demand.
- Market reference: $326.57 close on September 10, 2026 (carried forward from prior coursework; verify source and date before submission).
- Currency / units: USD; model amounts are USD millions except per-share data.
- Horizon: five explicit forecast years, FY2026E–FY2030E.

## Run locally (Windows)
1. Install Python 3.11 or later.
2. Open PowerShell in this folder.
3. Create an environment (recommended): `py -m venv .venv`
4. Activate it: `.venv\\Scripts\\Activate.ps1`
5. Install dependencies: `py -m pip install -r requirements.txt`
6. Run the app: `py -m streamlit run app.py`
7. To run the model and print a compact result without the interface: `py model.py` (or use the Python console to call `model.run_report()`).

## Files
- `model.py` — forecast engine, FCFF DCF, sensitivity, reverse DCF, checks.
- `app.py` — local Streamlit driver panel, forecast tables, valuation and validation.
- `requirements.txt` — minimal dependencies.
- `output/visible_output.json` — validated output snapshot for review without running the code.
- `output/forecast.csv` — five-year forecast export.
- `output/sensitivity.csv` — WACC / terminal-growth grid.
- `docs/assumption-challenge.md` — driver basis, challenge questions and evidence needed.
- `docs/validation-and-ai-use.md` — validation record draft and mandatory human-authored changed-input record placeholder.

## Model architecture
1. FY2025 opening balances anchor the pro forma.
2. Revenue growth and Services mix drive revenue and blended gross margin.
3. The income statement calculates EBIT, interest, tax and net income.
4. Inventory and other working-capital proxy, PP&E, debt, equity and cash roll forward to the balance sheet.
5. The cash-flow statement links net income, D&A, working capital, capex, debt repayment and buybacks to ending cash.
6. FCFF is calculated from NOPAT + D&A − capex − change in working capital.
7. DCF discounts the five forecast FCFFs at WACC and adds a Gordon-growth terminal value. Enterprise value is bridged to equity using cash and marketable securities less debt, then divided by diluted shares.

## Controls
The interface exposes bounded revenue growth, Services mix step, segment margins, SG&A ratio, capex, WACC and terminal growth. The accounting engine and checks are not editable. The reset button restores base assumptions. WACC must exceed terminal growth.

## Important limitations to resolve before final submission
- Opening balance sheet categories are aggregated from prior coursework and must be tied to Apple FY2025 Form 10-K, with page/note references.
- The DCF cash/debt bridge uses cash plus marketable securities of $132.420bn, debt of $98.657bn and 15,004.697m diluted shares from the prior DCF reconstruction. Reconcile the as-of date and share basis before final use.
- The market price and comparable-company P/E references are carried forward from prior work and require independent source/date/definition checks.
- 
### Comparable-company valuation methodology

The EV/EBITDA cross-check applies Microsoft and Alphabet peer multiples to Apple's trailing-twelve-month (TTM) EBITDA, rather than Apple's forecast FY2026 EBITDA. Apple's TTM EBITDA is calculated from reported financial statements for the twelve months ending June 27, 2026.

Apple's cash and marketable securities, debt, and diluted share-count inputs use the latest financial information available for the valuation analysis, with the diluted share count treated as a proxy rather than an exact point-in-time count.

The Microsoft and Alphabet EV/EBITDA multiples remain provisional until their valuation dates, trailing EBITDA definitions, and enterprise-value adjustments are verified. The P/E cross-check is separate and still requires verification of the peer-multiple dates and Apple's EPS period.

- Other assets are adjusted by a working-capital proxy; this is a simplification, not a fully disaggregated Apple balance-sheet forecast.
- Buybacks, debt repayment and operating assumptions are analyst judgments, not guidance. They can materially affect cash and equity.
- No one-time-item normalization schedule has been fully populated yet; document any FY2025 normalization or explain why no adjustment is made, with evidence.
- The current output is an analysis aid, not investment advice.

## Reproducibility and tests
Run `py -m unittest discover -s tests -v` to run the model tests. The generated output snapshot is a starting point; rerun after every material code or assumption change and compare the output with the source model.

## Market-data references carried into the model
- Microsoft EV/EBITDA history, September 10, 2026: https://www.financecharts.com/compare/TSLA%2CMSFT/value/ev-to-ebitda (search result displayed 18.96×).
- Alphabet EV/EBITDA history, September 10, 2026: https://www.financecharts.com/compare/TSLA%2CGOOG%2CMETA/value/ev-to-ebitda (search result displayed 22.09×).
- These are third-party ratio references, not raw audited statements. Reconfirm the exact page, definition, period and date when preparing the final source map.
