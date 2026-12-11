# Video 3 — Investment Committee Presentation (maximum 8:00)

Good evening. This presentation summarizes the investment and system-use decisions from my FIN 43900 capstone, the Integrated Financial Analysis System.

ChatGPT and Codex assisted with repository assembly, code drafting, and documentation. I reviewed the project and remain responsible for the financial analysis, interpretation, and final decisions. This is an educational project, not investment advice.

There are two separate decisions. First, what investment action should the committe take based on the Apple analysis? Second, how much should they rely on this current system in their decision? My recommendation is to defer an Apple investment action. I also feel that while this system is definitely useful to guide and support, the committee should avoid using it as a decision-making tool.

The corporate-finance component carries forward my Project 1 Apple forecast and discounted-cash-flow model. It projects operating performance and free cash flow to the firm, discounts those cash flows using the weighted average cost of capital, estimates terminal value, and bridges enterprise value to equity value per diluted share.

The screen also shows how much of enterprise value comes from the terminal value, the inherited market-price reference and date, and valuation sensitivity to key assumptions.

However, the application itself warns that the inherited Project 1 inputs are provisional. Certain things like the filing period may have changed.

The portfolio component is intended to evaluate allocations against an investment mandate, using portfolio return, volatility, drawdown, benchmark, and constraint evidence. The original Project 2 application and portfolio code are preserved separately in the repository.

The current root capstone screen does not run the Project 2 optimizer or pass an Apple valuation input into portfolio weights. It explicitly states that the Apple DCF is not converted directly into portfolio weights. That is appropriate in principle: a single-company valuation should not automatically determine a portfolio allocation without a justified risk-budget framework.

The robo-advisor uses a deterministic rule to produce a starter allocation. It considers emergency savings, when the money may be needed, the investment horizon, and the client's reaction to a market decline. Generative AI does not choose the portfolio weights.

For this example, I use a 35-year-old client with a 15-year investment horizon, a 10-year expected need for the money, an emergency fund, a 20% maximum acceptable 12-month loss, and a stated willingness to stay invested through a 20% decline. The initial investment is $100,000, and the manual override is off.

The application then compares the portfolio's worst historical rolling 12-month loss with the client's stated limit. The historical return series uses the Ken French Data Library and FRED. The bond return is an approximation derived from Treasury yields, not a published bond-index total-return series.

This is historical evidence, not a guarantee. The Week 14 AI feature is intended to translate the calculated client evidence into a plain-language letter. The allocation and historical risk metrics are calculated by ordinary Python code first. The AI component receives the saved evidence and drafts an explanation; it does not choose the weights or make the investment decision.

A preliminary numerical audit checks whether numbers in the letter appear in the evidence. It does not prove that every statement is accurate. 