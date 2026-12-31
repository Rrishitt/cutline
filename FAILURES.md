# Failure log and open research questions

All results are synthetic. Reproduce with node study.js. Each case is a paired comparison to Seasonal unless otherwise stated.

| Case | Observation | Decision consequence |
| --- | --- | --- |
| Development, zero adjustment | 6,436 pieces vs 6,300 | The economic quantile does not enforce a volume target. |
| Development, −30 points | Contribution INR 57.32 lakh vs 58.04 lakh | Aggressive cuts create avoidable shortages. |
| Validation, −15 points | 6,140 pieces vs an illustrative development budget of 6,100 | A historical mean limit is not a binding constraint. |
| Lead time 4 weeks | +0.057 lakh with approximate 95% half-width 1.016 lakh | No reliable gain under this simulator. |
| Reorder premium 40% | −8.65 lakh, both goals in 4% | Price the flexibility contract before buying less upfront. |
| Demand boom | Both in 7% | Selling more can require manufacturing more. |
| Reactive comparator | Zero joint wins in 500 seasons | Benchmark choice changes the business conclusion. |

## Unresolved

1. Compare order and pricing components separately with identical review windows. The reactive comparator stops ordering earlier.
2. Estimate forecast interval coverage by style age. An assumed survival curve and residual demand can make confidence too high after a trend ends.
3. Replace unlimited supply with a shared weekly production budget, minimum batches and store transfers.
4. Measure the value of 32 versus 256 paths with independent forecast randomness. Separate forecast error from market risk.
5. Distinguish returns, reuse, disposal and emissions using audited operational data. Inventory is not a waste measure.
6. Test whether an explicit price experiment changes the assumed elasticity. Recover stockout timing from within-day records.
7. The INR 1,800 retirement hurdle rarely binds under normal conditions. Try demand −50%, rival discount 35% and log SD 70% at seed 41 to inspect discontinuations.

