# FIN 43900 Capstone Decision Memo
## Integrated Financial Analysis System

**Prepared for:** Investment Committee  
**Project:** FIN 43900 — AI in Finance, Fall 2026   
**Apple issuer view:** **WATCH / DEFER**    
**Purpose:** Educational decision-support prototype; not investment advice.

**AI disclosure:** ChatGPT assisted with code assembly, debugging, testing support, and documentation; Purdue GenAI Studio (`gpt-oss:120b`) generated the robo-advisor client-letter draft. I reviewed the outputs and remain responsible for the analysis, interpretation, and final decisions. This project is educational and is not investment advice.

---

## 1. Executive decision

The project supports two distinct investment conclusions:

1. **Apple (AAPL): WATCH / DEFER.** The latest available model output estimates DCF value at $139.64 per diluted share, compared with a historical market-price reference of $326.57 dated September 10, 2026. The model's terminal value represents 72.2% of enterprise value, and several valuation inputs and peer definitions still require reconciliation. The current evidence does not justify initiating a position at that historical reference price.
2. **Portfolio strategy: PILOT / DEFER FULL ADOPTION.** The constrained momentum strategy merits continued evaluation, not unconditional adoption. The newly added chronological holdout showed a 7.14% annualized return, 4.12% volatility, and -1.95% maximum drawdown, compared with 8.90%, 7.73%, and -4.39% for the 60/40 reference benchmark. Thus, the constrained portfolio had lower volatility and a smaller drawdown but a lower annualized return in this holdout. This is one limited historical test, not evidence of persistent alpha.

The system's own disposition is therefore **REVISE / DEFER**. A successful application run or a passing subset of tests does not establish that every mandate condition, data assumption, or valuation input is verified.

## 2. Evidence supporting the Apple WATCH / DEFER view

The latest available Apple model figures in the project record are:

| Measure | Latest available value |
|---|---:|
| DCF value per diluted share | $139.64 |
| Historical market-price reference | $326.57 |
| Reference date | September 10, 2026 |
| WACC | 9.7615% |
| Terminal growth | 2.5000% |
| Present value of terminal value / enterprise value | 72.2% |
| Peer P/E cross-checks | $204.66 and $229.53 per share |

The DCF estimate is approximately 57.2% below the historical price reference. The peer P/E estimates are also below that reference, but are directional cross-checks only: peer dates, earnings periods, and multiple definitions have not been fully reconciled. The $326.57 reference is historical.

The DCF's high terminal-value contribution makes the result sensitive to WACC and terminal-growth assumptions. The model's cash/securities, debt, diluted-share, filing-period, and market-price-date inputs also require reconciliation to primary sources. For these reasons, the $139.64 result should be treated as a provisional model output.

## 3. Evidence supporting PILOT / DEFER FULL ADOPTION for the portfolio

### 3.1 In-sample comparison

The updated Project 2 application displayed the following in-sample comparison:

| Portfolio | Annualized historical return | Annualized volatility | Maximum drawdown |
|---|---:|---:|---:|
| Equal-weight baseline | 3.29% | 6.65% | -14.05% |
| Inverse-volatility baseline | 1.59% | 7.93% | -17.07% |
| Constrained momentum portfolio | 6.53% | 5.99% | -10.48% |
| 60/40 reference benchmark | 6.35% | 10.90% | -21.24% |

The constrained momentum portfolio had the highest displayed in-sample return and lower displayed volatility and drawdown than the 60/40 benchmark. However, the original concern about in-sample optimization remains important; the holdout is more decision-relevant than this fitted-period comparison.

### 3.2 Chronological holdout

The updated application split the available monthly returns chronologically:

- **Training period:** July 31, 2020 through November 30, 2024; 53 monthly returns.
- **Untouched holdout:** December 31, 2024 through November 30, 2026; 24 monthly returns.

The application selected the risk sleeves using training-period information only and froze the constrained portfolio weights before scoring the holdout. The frozen constrained allocation was 65% Treasury bills/reserve and 35% global equities, with 0% Treasury 10-year proxy and 0% investment-grade bonds.

| Portfolio | Holdout annualized return | Holdout volatility | Holdout maximum drawdown |
|---|---:|---:|---:|
| Equal-weight baseline | 5.40% | 4.24% | -2.48% |
| Inverse-volatility baseline | 4.30% | 4.91% | -3.06% |
| 60/40 reference benchmark | 8.90% | 7.73% | -4.39% |
| Constrained momentum portfolio | 7.14% | 4.12% | -1.95% |

The holdout does **not** show the constrained momentum portfolio beating the 60/40 benchmark on annualized return. It did show lower volatility and a smaller maximum drawdown over this particular 24-month period. A single split with 24 holdout observations is limited evidence and cannot establish future performance or persistent alpha.

### 3.3 Sensitivity evidence

The three-year training-window sensitivity test produced feasible constrained portfolios for annual expected-return estimate shifts of -2, 0, and +2 percentage points. Their holdout annualized returns were 12.72%, 9.00%, and 5.28%, respectively. The corresponding holdout volatility and maximum drawdown also varied materially.

## 4. Cross-component integration and failure handling

The corporate-finance component passes an Apple-specific stressed DCF value into an investment-review threshold. The demonstrated normal test used a $139.64 baseline DCF/share and a $106.06 stressed DCF/share, a 24.05% decline, with a 15% review threshold; the receiving layer displayed **REVIEW REQUIRED**.

A separate missing-input test deliberately withheld the stressed valuation. The receiving layer displayed **INVESTMENT REVIEW BLOCKED** and generated no review status. This is evidence that the tested missing-input condition is handled conservatively.

The integration is intentionally limited. It does not:
- convert Apple's DCF directly into portfolio weights;
- establish the portfolio's actual Apple look-through exposure;
- change ETF weights or forecast portfolio returns; or
- replace the portfolio's own mandate and risk checks.


## 5. Robo-advisor evidence

The robo-advisor's historical known-answer run displayed 432 monthly observations from January 1990 through December 2025. For the 60/40/0 example, the app displayed approximately 8.89% CAGR, 9.38% volatility, -28.40% maximum drawdown, and -24.41% worst 12-month loss (approximately $24,415 on a $100,000 initial investment).

The loss-grid probes displayed:
- at a 20% maximum-loss limit, 50% as the largest tested passing stock allocation;
- at a 15% maximum-loss limit, no tested stock/bond mix passed.

The Week 14 client-letter example used a $100,000 initial investment, a 25% maximum-loss limit, and a 60% stocks / 40% bonds / 0% cash manual allocation. The app displayed a -24.41% historical worst 12-month loss (approximately $24,414.52), reported that it fit the stated 25% limit, and generated a letter that passed the application's numerical and consistency checks. These are historical-sample results and do not guarantee future losses will remain within the stated limit.

The robo-advisor test command `python -m unittest discover -s tests -v` passed three tests: `test_loss_grid`, `test_metrics_known_constant`, and `test_weights_sum`.


## 6. What would change the decisions?

### Apple

Revisit WATCH / DEFER if a defensible valuation range supports a purchase price with an explicit margin-of-safety rule, or a material change in Apple's cash flows, risk profile, or market price may also warrant reassessment.

### Portfolio strategy

Revisit PILOT / DEFER FULL ADOPTION if additional out-of-sample or changed-window tests provide more robust evidence. A failure of a hard mandate constraint, material deterioration in holdout performance, or unstable allocations under reasonable assumptions should delay or stop the pilot.

## 7. Final conclusion

The current prototype is useful as an decision-support tool: it connects an Apple valuation stress to an investment-review rule, demonstrates missing-input blocking, evaluates a robo-advisor loss constraint, and adds a 60/40 benchmark and chronological portfolio holdout. It should not be used as a final decision-maker.

The Apple view remains WATCH / DEFER; the portfolio strategy remains PILOT / DEFER FULL ADOPTION.
