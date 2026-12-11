# Cross-Component Integration Test Record

**Status:** I implemented three local Streamlit UI tests and reviewed the outputs.

## Implemented connection

The main application calls the Project 1 Apple DCF model with stressed assumptions, calculates the percentage change from baseline DCF/share, and passes that result to an investment-review rule:

`review_triggered = valuation_change <= -review_threshold`

This is an issuer-specific governance alert.

## Observed test results

| Test | Revenue growth | WACC | Review threshold | Baseline DCF/share | Stressed DCF/share | Valuation change | Observed status |
|---|---:|---:|---:|---:|---:|---:|---|
| A — downside, lower threshold | 0.0% | 10.50% | 15% | $139.64 | $106.06 | -24.05% | REVIEW REQUIRED |
| B — same downside, higher threshold | 0.0% | 10.50% | 30% | $139.64 | $106.06 | -24.05% | NO OVERLAY TRIGGER |
| C — favorable assumptions | 5.0% | 9.00% | 15% | $139.64 | $161.24 | +15.46% | NO OVERLAY TRIGGER |

## Interpretation

- Test A: the 24.05% decline exceeds the 15% downside threshold, so review is triggered.
- Test B: the valuation result is unchanged, but the 30% threshold is not breached, so no overlay trigger is shown.
- Test C: the valuation rises by 15.46%; the rule is downside-only, so no downside review is triggered.

These observations are consistent with the implemented rule. They show that the review outcome responds to the corporate-finance model output and the receiving decision threshold.

## Evidence and reproducibility

- Main application file: `app.py` in the project root.
- Corporate-finance source: `corporate_finance/model.py`.
- Screenshots: three sets of screenshots show each test
- App-generated JSON: each run writes `outputs/cross-component-stress.json`

## Limitations

1. The overlay is a threshold-based issuer review signal, not a portfolio return shock or portfolio-weight optimizer.
2. Baseline DCF assumptions and market reference are inherited from Project 1
3. The overlay does not verify whether the portfolio owns Apple directly or indirectly through an ETF.
4. A "NO OVERLAY TRIGGER" result is not portfolio approval and does not establish mandate compliance.
