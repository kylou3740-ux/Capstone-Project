# Video 2 — Technical Overview and System Architecture

ChatGPT and Codex assisted with repository assembly, code drafting, and documentation. I reviewed the work and remain responsible for the analysis, testing, interpretation, and final decisions. This is an educational project, not investment advice.

The project asks whether a workflow combining corporate valuation, portfolio analysis, and a client risk assessment can support an investment committee decision. The system is organized into separate analytical components, with a Streamlit interface for the corporate valuation and client risk workflow.

The root `app.py` is the entry point for the integrated prototype. It adds the corporate finance, portfolio management, and robo-advisor folders to the Python path, imports the Apple model and robo-advisor functions, and imports the AI letter generator.

The Streamlit interface has three tabs: corporate valuation, portfolio integration, and robo-advisor with an AI-generated client letter. The repository also keeps the original Project 2 source in a separate folder, and includes a small automated test suite for the robo-advisor calculations.

The README documents how to create a virtual environment, install requirements, and launch the application. It also explains that the robo-advisor needs internet access to retrieve historical data.

The corporate finance component carries forward the Apple model from Project 1. The model defines a five-year forecast from 2026 through 2030. Its base assumptions include revenue growth, product and Services margins, capital spending, tax rate, WACC, terminal growth, diluted shares, cash, debt, and a dated market-price reference.

The `build_model` function copies the base assumptions, applies any overrides, and checks that key inputs remain within defined bounds. It also rejects a WACC that is not greater than terminal growth.

The forecast then builds the operating statements, working capital, balance sheet, and cash flow. Free cash flow to the firm is calculated from NOPAT, depreciation, capital spending, and changes in net working capital. Cash is rolled forward from cash flow rather than inserted as a balancing plug. The model records balance-sheet and cash-flow tie checks for each forecast year.

The DCF discounts the forecast FCFF, calculates a terminal value using the Gordon growth formula, and bridges enterprise value to equity value using cash and debt before dividing by diluted shares. A sensitivity function tests combinations of WACC and terminal growth. The checks function tests balance-sheet reconciliation, cash-flow ties, positive FCFF, and basic DCF relationships.

The model also contains P/E and EV-to-EBITDA cross-checks and a reverse DCF diagnostic. These are supporting valuation views, not proof that the assumptions are correct.

The application itself warns that inherited Project 1 inputs are provisional.

The portfolio module contains reusable functions for annualized return and volatility, maximum drawdown, momentum, constrained minimum-volatility optimization, portfolio performance, and coded mandate checks.

The momentum function deliberately ends its measurement one month before the latest month-end, avoiding use of the most recent month in the signal. The optimizer searches a discrete grid of portfolio weights and keeps allocations that meet both the expected-return hurdle and reserve minimum, then selects the feasible portfolio with the lowest estimated volatility.

The performance function combines asset returns using portfolio weights and applies the assumed one-way transaction cost to the first period only. The mandate check verifies that weights sum to 100 percent, are long-only, and satisfy the coded reserve floor.

The separate Project 2 application downloads adjusted prices for four ETF proxies: SGOV, IEF, AGG, and ACWI. It creates month-end prices and returns, estimates expected returns and covariance from a selected historical window, and calculates a point-in-time momentum signal. It then compares equal-weight and inverse-volatility baselines with a constrained momentum portfolio when a feasible solution exists.

This Project 2 app is a separate application under `portfolio_management/`. 

The robo-advisor uses deterministic rules to produce a starter stock, bond, and cash allocation. The allocation rule prioritizes liquidity and emergency-fund constraints, then considers the client's time horizon and reaction to a market decline. The code explicitly states that AI does not choose the portfolio weights.

For historical risk evidence, the module downloads market-factor data from the Ken French Data Library and ten-year Treasury yields from FRED. It constructs a bond-return approximation from Treasury yields. This is a limitation: the bond series is not a published bond-index total-return series.

The metrics function calculates the portfolio's compound annual growth rate, annualized volatility, maximum drawdown, and worst rolling 12-month loss, including the dollar impact on the stated initial investment. The `largest_stock_share` function tests stock allocations in ten-percentage-point increments and returns the largest one that passes the specified historical loss limit, or none if no tested mix passes.”

In the main application, the client questionnaire feeds the deterministic allocation rule. The historical data is then used to calculate the loss evidence and compare the worst historical 12-month loss with the client's stated limit. The application saves a JSON evidence object that can be downloaded and supplied to the letter generator.

The generative AI component is downstream of the calculations. It receives the evidence JSON and is instructed to write an educational client letter using only that evidence. It does not calculate the allocation or make the investment decision.

The adapter reads its endpoint, key, and model from environment variables, sends the prompt to the configured endpoint, and saves the returned letter. A basic numerical audit extracts numeric tokens from the letter and checks whether they appear in the evidence object.

The root test suite contains three tests. They check a known constant-return metric calculation, that the deterministic allocation weights sum to one, and that the loss-grid function returns no passing allocation when every tested mix violates a very tight loss limit.

All three starter tests passed. 
