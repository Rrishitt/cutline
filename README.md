# Cutline / Fashion inventory decisions

Can a buyer commit less at launch, reorder selectively and improve contribution while manufacturing fewer units? A 12-week synthetic experiment with 8 styles across 4 Delhi NCR stores.

**Holdout, 500 paired seasons** · Compared with buying once, adaptive production fell 2.54% on average and contribution rose 5.21%. Both improved in 42% of matched seasons. Compared with a reactive buyer, adaptive made more units and earned more. No company data or claims about actual retailer performance.

## Try it

Open [the standalone planner](index.html) in a browser. No installation, network access or data upload is needed. The initial view is one season. Select Weekly decisions → Saket → Week 3 to trace a 12-unit box tee order. Switch to Experiments for 100 new paired runs under the current settings. A fixed reference table keeps the independent validation sample separate. Use Ledger CSV to audit all three policies for one seed.

## Reproduce

From this directory use Node 22 or later. No npm dependencies.

```sh
node build.js
node test.js
node study.js
node build.js
node test.js
```

The study rewrites experiments.csv and ledger.csv. Wait until completion before building. It evaluates 6 development settings × 100 seeds, 500 holdout seeds and 6 stresses × 100 seeds. Every seed is evaluated with three policies. The second build embeds refreshed tables. Interpretive text in the app and reports refers to the supplied version and needs editorial review if parameters change.

## Research materials

- [Intuition notebook](Intuition.ipynb) runs with standard Python 3. Includes an independent manual example, Bayesian censoring, simulation, allocation, pricing and inference.
- [Technical paper](Technical-Paper.pdf) covers assumptions, equations, evaluation and limitations.
- [Executive brief](Executive-Brief.pdf) covers pilot design and supplier risk.
- [Demonstration](Demo.mp4) is a silent, animated walkthrough of the decision trace.
- [Failure log](FAILURES.md) documents counterexamples and unanswered questions.

To regenerate the supporting materials on Windows with Arial and Georgia, install requirements.txt in an isolated Python environment. Run python notebook.py, python reports.py and python demo.py from the repository root. The demo checks selected default ledger rows. The video uses MPEG-4 Part 2 and can be played in VLC.

## Implementation

| Path | Responsibility |
| --- | --- |
| engine.js | Seeded demand, count likelihood, posterior, survival scenarios, pricing, inventory and paired evaluation |
| study.js | Experiment matrix and default audit trail |
| layout.html / build.js | UI template and deterministic static bundler |
| test.js | Stock conservation, accounting, no anticipation, censored likelihood and view rendering |
| Cutline-Project.zip | Structured source tree with Git bundle, continuous checks and Pages workflow |

The same engine runs in Node and in the browser to avoid inconsistent policy implementations. Experiments use a worker with a synchronous fallback. The optimizer enumerates prices and uses a rolling quantile rule. Store orders are independent, with unlimited manufacturing capacity. This is a research prototype.

## Data dictionary

**experiments.csv** has one row per setting and policy. Monetary columns use INR. Production and sales metrics are per-season means. p10 is the empirical lower decile of contribution. gap and margin are the adaptive-minus-row paired mean and approximate 95% half-width. both is the fraction of seasons with lower production and higher contribution than the row policy. Adaptive self-comparison columns are zero by construction. Risk is a percentage-point adjustment. Volatility is 100 times log demand SD. Premium and rival are percentages. Seed is the first integer, n is sample size.

**ledger.csv** records seed 41 for each policy, week, style and store. Opening includes arrivals. Incoming excludes the current order. Arrival 0 means no order. Low, target and high refer to the protection period. Unused benchmark forecast fields are zero placeholders. Markdown uses percent. Demand and lost units are simulation-only audit fields. Expense combines production and holding. Profit means contribution after recovery.

## Deployment

Serve the root directory as a static site. The release ZIP also provides the original dist/ layout and a GitHub Actions alternative. The checked-in output works locally without hosting.


