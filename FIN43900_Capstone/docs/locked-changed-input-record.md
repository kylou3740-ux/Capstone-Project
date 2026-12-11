# Locked Changed-Input Record — Cross Component Experiment

**Purpose:** Pre-register one additional cross-component experiment before changing the application input.

## Experiment setup (fixed before run)

- Component: Project 1 Apple DCF → capstone investment-review overlay
- Input to change: Apple stressed WACC
- Original value: 10.50%
- Changed value: 11.00%
- Keep constant: stressed revenue growth = 0.00%
- Keep constant: investment-review downside threshold = 15%
- Observe: stressed DCF/share, percentage change from baseline, and review status
- Prior reference (Test A): baseline DCF/share $139.64; stressed DCF/share $106.06 at 0.00% growth and 10.50% WACC; valuation change -24.05%; 15% threshold

## My Pre-Run Prediction

I predict that increasing WACC from 10.50% to 11.00% would cause a decrease in Apple's DCF valuation. This is because it increases the discount rate applied to projected future cash flows. I think that this decline would be larger in magnitude than 24.05%. Furthermore, I think that the 15% review trigger will remain active.


## Locked Evidence

- Prediction Written: 12/09/2026 at 5:34 PM
- Git commit hash containing this completed prediction: 558a879bf878d9fac07252a5efa3ef9e6c42531d
- Link to the committed file: https://github.com/kylou3740-ux/Capstone-Project/blob/main/docs/locked-changed-input-record.md

## Post-run record 

- Date/time run: 12/10/2026, 8:55 PM
- Actual stressed DCF/share: $100.13
- Actual valuation change: -28.30%
- Actual review status: REVIEW REQUIRED
- Prediction matched?: Yes, all three were matched

## Integrity note

Tests A–C in `cross-component-integration-record.md` were run before this record was prepared. They are retrospective observations, not locked predictions. CC-04 is the prospective experiment for which this record is intended.
