# Validation and AI-Use Record

**AI disclosure:** ChatGPT assisted with code assembly, debugging, testing support, and documentation. Purdue GenAI Studio was integrated for the robo-advisor client-letter component. I own the analysis, interpretation, testing decisions, and final recommendation. This project is for educational purposes and is not investment advice.

## 1. Reused work

- **Project 1:** Apple DCF/forecast engine copied from the submitted archive; original files are retained in `corporate_finance/`.
- **Project 2:** Original application, portfolio core, tests, and documentation are retained under `portfolio_management/source_project/`.

## 2. Known issues carried forward

- **Project 2:** Prior feedback identified a ticker/documentation mismatch (BIL/IEF/LQD/VT versus SGOV/IEF/AGG/ACWI), sample truncation from common-date dropping, a missing computed 60/40 benchmark, incomplete stress runs, in-sample optimizer evaluation, and an export-path issue. The current application uses SGOV/IEF/AGG/ACWI. A 60/40 benchmark comparison and a chronological holdout/sensitivity section have since been added and observed locally.

## 3. Validation plan and results

| Test | Evidence / expected result | Current status |
|---|---|---|
| Project 1 model tests | Run the carried-over `test_model.py` tests in the capstone environment and preserve the actual output. |
| Project 2 tests | Search for and run Project 2 automated tests in the capstone environment; review financial logic. The original Project 2 verification on Nov. 22, 2026 reported six tests passing. The Project 2 Streamlit app did run and display the benchmark and holdout results. |
| Robo known answer | 432 monthly observations, Jan. 1990–Dec. 2025; 60/40/0 CAGR approximately 8.88%, volatility 9.38%, maximum drawdown -28.40%, worst 12-month loss -24.41% (approximately -$24,415 on $100,000). | **Observed in the app:** 432 observations, CAGR displayed as 8.89%, volatility 9.38%, maximum drawdown -28.40%, worst 12-month loss -24.41%, and loss dollars approximately $24,415. The 8.89% versus 8.88% difference should be checked for rounding/calculation convention before calling it an exact match. |
| Week 13 20% loss probe | Largest stock allocation that passes a 20% maximum-loss limit: 50%. | **Observed in the app:** 50% largest stock allocation. Preserve the corresponding screenshot/output as evidence. |
| Week 13 15% loss probe | No stock/bond mix passes a 15% maximum-loss limit. | **Observed in the app:** no mix passed. Preserve the corresponding screenshot/output as evidence. |
| Week 14 known answer | $100,000, 25% limit, 60/40/0; -24.41%, approximately -$24,415; no unsupported-number flag. | **Observed in the app:** $100,000 initial investment, 25% loss limit, 60/40/0 manual allocation; worst 12-month loss -24.41% (approximately -$24,414.52); app reported the loss fits the limit and 60% as the largest tested passing stock allocation. The generated letter repeated these figures and the app displayed that numeric and consistency checks passed. Human review remains required. |
| AI numerical challenge | Preserve an AI-generated letter with a challenged numerical claim, the evidence used to check it, the correction, and the final validated output. | **Correction demonstrated in the app:** the initial letter contained a misleading allocation statement and formatting issues. The revised letter corrected the allocation distinction and rendered the result appropriately. |
| Cross-component integration | Change Apple DCF assumptions and receiving review threshold; verify that the review status responds. | **Three local UI tests observed.** See `cross-component-integration-record.md` and the screenshots. These are issuer-review overlay tests, not portfolio-return shocks. |
| Cross-component missing-input failure test | Withhold the stressed Apple valuation and verify that the receiving review layer blocks rather than generating a decision. | **Completed and observed.** Normal run: $139.64 baseline DCF/share to $106.06 stressed DCF/share (-24.05%) with a 15% threshold; `REVIEW REQUIRED`. Missing-input run: `INVESTMENT REVIEW BLOCKED`; no review status generated. The JSON record is `outputs/cross-component-failure-test.json`; the written test record is `docs/cross-component-failure-test.md`; retain the corresponding screenshots in `docs/evidence/`. This demonstrates missing-input handling. |
| CC-04 changed-input experiment | Pre-register the human AI-off prediction, timestamp, and pre-run Git commit; then run WACC 10.50% to 11.00% while holding revenue growth at 0.00% and threshold at 15%. | **Pre-run record committed and experiment evidence saved** according to the project workflow. |
| Portfolio 60/40 benchmark | Calculate benchmark return/risk using identical dates and return conventions as the portfolio comparison. | **Implemented and observed locally.** In the displayed in-sample comparison: annualized return 6.35%, volatility 10.90%, maximum drawdown -21.24%, reserve weight 0.00%. It used the same monthly return window and one-time transaction-cost convention as the other displayed portfolios. This is a historical comparison, not an out-of-sample result. |
| Holdout evaluation | Fit on an earlier window and evaluate on a later untouched window. | **Implemented and observed locally.** The 70/30 chronological split used 53 training monthly returns (2020-07-31 through 2024-11-30) and 24 holdout monthly returns (2024-12-31 through 2026-11-30). Risk sleeves were selected using training data only; constrained weights were frozen at 65% reserve / 35% global equities and evaluated on the later holdout. Results: equal weight 5.40% return / 4.24% volatility / -2.48% drawdown; inverse volatility 4.30% / 4.91% / -3.06%; 60/40 benchmark 8.90% / 7.73% / -4.39%; constrained momentum 7.14% / 4.12% / -1.95%. The constrained portfolio had lower volatility and drawdown than the benchmark but lower annualized return. |
| Project 2 sensitivity analysis | Rebuild allocations using alternate training windows and return-estimate assumptions; score on the same holdout. | **Implemented and observed.** Three-year training window produced feasible constrained portfolios for -2%, 0%, and +2% annual expected-return shifts, with holdout returns 12.72%, 9.00%, and 5.28%, respectively. |

## 4. Locked Changed-Input Record

See `locked-changed-input-record.md` for the prospective CC-04 experiment. The human-authored AI-off prediction was recorded before the experiment and committed to GitHub. The experiment changed WACC from 10.50% to 11.00%, holding revenue growth at 0.00% and the review threshold at 15%.

## 6. AI output challenge and correction

A robo-advisor client letter was generated using Purdue GenAI Studio (`gpt-oss:120b`). The initial output included a confusing or incorrect description of the largest passing stock allocation and had visible HTML line-break formatting. The output was challenged against the app's underlying results.

The corrected letter distinguished these results:
- With a 20% maximum-loss limit, the largest passing stock allocation was 50%.
- With a 15% maximum-loss limit, no tested stock/bond mix passed.
- The 60/40 allocation was the illustrative allocation used for the historical known-answer example; it was not the largest passing allocation under the 20% limit.

The revised app output was observed to present these distinctions correctly.

## 9. Cross-component integration evidence

Three local Streamlit UI tests were demonstrated:

- **Test A:** 0.00% revenue growth, 10.50% WACC, 15% downside threshold; DCF/share $139.64 → $106.06 (-24.05%); review required.
- **Test B:** Same DCF assumptions, 30% threshold; valuation change remained -24.05%; no overlay trigger.
- **Test C:** 5.00% revenue growth, 9.00% WACC, 15% threshold; DCF/share $139.64 → $161.24 (+15.46%); no downside trigger.

See `cross-component-integration-record.md`. These tests demonstrate an issuer-specific valuation result flowing into a receiving review rule. They do not establish portfolio exposure, change portfolio weights, or constitute a complete portfolio stress test.

The separate missing-input failure test showed the app withheld the stressed valuation input and blocked the investment review rather than generating a status from missing data. See `docs/cross-component-failure-test.md` and `outputs/cross-component-failure-test.json`. This test covers a missing input.

## 11. Project 2 benchmark, holdout, and sensitivity evidence

### In-sample benchmark comparison

The updated Project 2 application displayed the following results on its selected historical window:

| Portfolio | Annualized historical return | Annualized volatility | Maximum drawdown |
|---|---:|---:|---:|
| Equal weight baseline | 3.29% | 6.65% | -14.05% |
| Inverse-volatility baseline | 1.59% | 7.93% | -17.07% |
| Constrained momentum portfolio | 6.53% | 5.99% | -10.48% |
| 60/40 reference benchmark | 6.35% | 10.90% | -21.24% |

The benchmark was added to the same performance comparison and wealth chart. The displayed comparison applies the same one-time implementation-cost assumption to each portfolio. This is an in-sample comparison and does not establish future outperformance.

### Chronological holdout

The application used a chronological 70% / 30% split:
- Training: July 31, 2020 through November 30, 2024; 53 monthly returns.
- Holdout: December 31, 2024 through November 30, 2026; 24 monthly returns.

Risk sleeves were selected using training-period information only. The constrained portfolio's weights were frozen at 65% Treasury bills/reserve and 35% global equities (0% Treasury 10-year proxy; 0% investment-grade bonds) before holdout scoring.

| Portfolio | Holdout annualized return | Holdout volatility | Holdout maximum drawdown |
|---|---:|---:|---:|
| Equal weight baseline | 5.40% | 4.24% | -2.48% |
| Inverse-volatility baseline | 4.30% | 4.91% | -3.06% |
| 60/40 reference benchmark | 8.90% | 7.73% | -4.39% |
| Constrained momentum portfolio | 7.14% | 4.12% | -1.95% |

In this holdout, constrained momentum had lower volatility and a smaller maximum drawdown than the 60/40 benchmark, but lower annualized return. This single historical holdout is limited evidence and does not establish persistent alpha or future performance.

### Training-window and return-estimate sensitivity

The three-year training-window results were:

| Annual expected-return estimate shift | Holdout annualized return | Holdout volatility | Holdout maximum drawdown |
|---|---:|---:|---:|
| -2 percentage points | 12.72% | 11.16% | -5.79% |
| 0 percentage points | 9.00% | 6.47% | -3.23% |
| +2 percentage points | 5.28% | 1.78% | -0.67% |

The holdout and sensitivity results are supported by my application screenshots.