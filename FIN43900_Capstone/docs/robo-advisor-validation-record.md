# Robo-Advisor Validation Record

**Project:** FIN 43900 Capstone  
**Purpose:** Record observed Week 13 and Week 14 robo-advisor validation runs.  
**AI disclosure:** Purdue GenAI Studio (`gpt-oss:120b`) generated the client-letter explanation. ChatGPT assisted with testing guidance and documentation. I reviewed the results and remain responsible for the analysis and conclusions. This project is educational and is not investment advice.

## 1. Historical portfolio known-answer run

**Inputs observed in the application**
- Initial investment: $100,000
- Allocation: 60% stocks / 40% bonds / 0% cash
- Historical sample: 432 monthly observations
- Date range: January 31, 1990 through December 31, 2025

**Application results**
- CAGR: 8.89%
- Annualized volatility: 9.38%
- Maximum drawdown: -28.40%
- Worst rolling 12-month return: -24.41%
- Dollar impact of worst 12-month return: approximately $24,415

The instructor reference discussed during validation was approximately 8.88% CAGR, 9.38% volatility, -28.40% maximum drawdown, and -24.41% worst 12-month return. The volatility, drawdown, and worst 12-month loss matched the reference values shown to the student. The application's displayed CAGR differed by 0.01 percentage point.

### CAGR methodology inspected

The implementation calculates portfolio monthly returns as a weighted sum of the selected asset returns, compounds monthly wealth using `(1 + r).cumprod()`, and calculates CAGR using the ending wealth raised to `12 / number_of_monthly_returns`, minus one.

The inspected code is:

```python
r = returns[list(weights)].mul(pd.Series(weights), axis=1).sum(axis=1)
wealth = (1 + r).cumprod()
cagr = float(wealth.iloc[-1] ** (12 / len(r)) - 1)
```

This is a monthly-compounding annualization approach. No code change was made based solely on the 0.01 percentage-point difference. The exact cause has not been independently established; possible items to reconcile include underlying data precision, return-series construction, date/period convention, and the instructor's rounding convention.

## 2. Week 13 loss-limit probes

### 20% maximum acceptable 12-month loss

**Observed inputs:** $100,000 initial investment; 20% maximum acceptable loss; other questionnaire settings held at the displayed default values.

**Observed results:**
- Historical worst 12-month loss: -24.41% (approximately -$24,415).
- The 60% stock / 40% bond / 0% cash recommendation exceeded the stated loss tolerance and displayed a red warning.
- Largest stock allocation on the 10-percentage-point grid within the stated loss limit: 50%.

**Conclusion:** The application identified that the displayed 60/40 allocation exceeded the 20% historical-loss tolerance and reported 50% as the largest passing stock allocation on its tested grid.

### 15% maximum acceptable 12-month loss

**Observed change:** The maximum acceptable loss was changed from 20% to 15%; the other questionnaire settings were held unchanged.

**Observed results:**
- Historical worst 12-month loss remained -24.41%.
- The application reported: `No stock/bond mix passes.`

**Conclusion:** The application produced the expected no-passing-allocation result for the 15% loss-limit probe.

## 3. Week 14 client-letter test

**Observed inputs:**
- Initial investment: $100,000
- Maximum acceptable 12-month loss: 25%
- Manual allocation: 60% stocks / 40% bonds / 0% cash

**Observed application results:**
- Historical worst 12-month loss: -24.41%.
- Dollar impact: approximately -$24,414.52.
- The application reported that the historical loss fit the stated 25% limit.
- The largest tested stock allocation within the loss limit was 60% on the application's 10-percentage-point grid with the current cash allocation held fixed.

**AI-generated letter review:**
- Reported the 60/40/0 allocation.
- Reported the -24.41% historical worst 12-month loss and approximately $24,414.52 dollar impact.
- Reported the 25% maximum acceptable loss and stated that the tested allocation fit the historical loss limit.
- Reported the 432-observation sample and performance statistics.
- Explained that historical results do not guarantee future results.
- Identified the bond series as an approximation based on Treasury yields rather than a published bond index.
- The application displayed: `AI-generated explanation passed the numeric and consistency checks. Human review is still required.`

**Conclusion:** The Week 14 calculation and generated letter were observed to communicate the key application evidence consistently. The automated audit is a safeguard, not proof that every sentence is correct; human review remains necessary.

## 4. Evidence retained

I saved screenshots and downloaded JSON evidence for the Week 13 and Week 14 runs.

## 5. Scope and limitations

These tests validate the observed historical calculations and loss-limit behavior for the tested inputs. They do not establish that future losses will remain within the client's stated tolerance, that the allocation is suitable for a real investor, or that all data and failure conditions have been tested. The bond return series is an approximation based on Treasury yields, not a published bond index.
