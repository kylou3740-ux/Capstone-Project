# From Separate Models to One Financial Decision: Building an Integrated Finance System

**AI disclosure:** ChatGPT assisted with initial code assembly and documentation. I own the financial analysis, interpretation, testing decisions, and final recommendations. This is an educational project, not investment advice.

## Why integration matters

A corporate valuation and an investment portfolio answer different questions. A discounted-cash-flow model estimates the value of a business under a set of operating and financing assumptions. A portfolio model asks how exposures behave together, whether an allocation fits a mandate, and what risks the investor must be able to tolerate. A client-facing robo-advisor adds another question: does a proposed allocation fit the client's stated liquidity needs and loss tolerance? Looking at these outputs separately can hide inconsistent dates, units, assumptions, or risk definitions.

For my FIN 43900 capstone, I am building an integrated financial analysis system around those three perspectives. The intended user is an investment committee reviewing a corporate-security view alongside portfolio and client-risk evidence. The goal is not to automate the committee's judgment. It is to make the evidence and the limits of each model easier to inspect.

## Reusing work instead of starting over

The corporate-finance component carries forward my Project 1 Apple model. Its forecast engine projects operating performance and free cash flow to the firm, then uses a discounted-cash-flow framework to estimate equity value per diluted share. The model also contains sensitivity analysis and validation checks. I am preserving that work, but its inputs cannot simply be assumed correct just because they appeared in an earlier project. Things like filing periods and market-price dates might have changed.

The investment-management component preserves my Project 2 Investment Committee Portfolio application and its portfolio calculation module. My professor's feedback identified some areas that need repair, including consistency between the securities named in the documents and those used by the application, the calculation of the actual 60/40 reference benchmark, and validation beyond the same sample used to fit the strategy.

I am implementing the student robo-advisor from Weeks 13 and 14. The Week 13 design uses a questionnaire and a coded allocation rule; it calculates historical performance and tests the client's maximum acceptable 12-month loss. The Week 14 extension uses generative AI to turn the application's saved evidence into a plain-language client letter.

## Where generative AI belongs

The AI feature is deliberately separated from the calculations. The application calculates allocations, returns, losses, and whether the historical loss check passes. The AI letter component receives a frozen JSON evidence object and is instructed to write a client explanation using only those application-produced facts. A numerical-claim audit then checks the letter for values that are not present in the evidence object. This guard is a screening control, not proof that every sentence is correct; human review remains necessary.
