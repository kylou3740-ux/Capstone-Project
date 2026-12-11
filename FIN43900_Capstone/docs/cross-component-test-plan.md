# Cross-Component Test Plan

## Implemented connection

The integrated root `app.py` calls the Project 1 Apple DCF model using stressed revenue-growth and WACC assumptions, calculates the change from baseline DCF/share, and passes that value to an investment-review threshold rule:

`review_triggered = valuation_change <= -review_threshold`

This is a real data handoff from the corporate-finance calculation to the investment decision layer. It is an issuer-specific review overlay, not a portfolio return shock or allocation rule.

Completed UI observations are recorded in `cross-component-integration-record.md`.

## Completed tests

1. 24.05% valuation decline with a 15% threshold → review required.
2. Same 24.05% decline with a 30% threshold → no overlay trigger.
3. 15.46% valuation increase with a 15% downside threshold → no overlay trigger.
