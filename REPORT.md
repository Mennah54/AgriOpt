# Can a stage-aware linear program improve deficit irrigation of cotton? A cross-season test

## Research question

When in-season water is limited, how should it be split between two cotton growth stages, and does a plan learned from past seasons still pay off in a new season?

## Data and experimental design

USDA-ARS experiments at Maricopa, Arizona, 2016–2018: four irrigation rates (60–120%) in each of two stages (first square to peak bloom; peak bloom to 90% open boll), with four replicates per treatment combination and 192 plots overall. Yield is measured fibre (lint) yield.

Design and stage depths are reported in Thorp, Thompson & Bronson (2020), *Agricultural Water Management*, 234:106146. https://doi.org/10.1016/j.agwat.2020.106146

## Optimization model

Decision variable: λₖ, the share of the field managed with tested treatment strategy k.

- Stage 1: maximize Σₖ λₖYₖ, subject to Σₖλₖ = 1, ΣₖλₖWₖ ≤ B, optional ΣₖλₖW₂ₖ ≤ P₂, and λₖ ≥ 0.
- Stage 2: minimize ΣₖλₖWₖ while retaining the Stage 1 yield optimum (within numerical tolerance).

Yₖ is the training mean yield divided by that season's mean; water is expressed as a share of the 100–100 strategy. No response outside tested strategies is assumed. Mixing assumes areas do not interact. The smoothed variant first fits a quadratic surface in the two stage depths.

## Evaluation

Leave-one-season-out evaluation: train the plan on two seasons and score it on the third. Water budgets are 65%, 70%, 80%, 90%, and 100%.

Policies include stage-aware LP, uniform deficit, protect-late, protect-early, robust LP (max-min), and smoothed LP. Bootstrap intervals use 600 resamples of plots within season × treatment groups.

## Results

Gain of stage-aware LP over uniform deficit irrigation (lint, kg/ha):

| Water budget | Same seasons used to plan and score | Held-out season | 95% interval, held-out |
|---|---:|---:|---:|
| 65% | +30 | -25 | -44 to +30 |
| 70% | +85 | -87 | -146 to +108 |
| 80% | +100 | -177 | -274 to +15 |
| 90% | +110 | -172 | -247 to +59 |
| 100% | +108 | -180 | -233 to +139 |

Differences are rounded means. Held-out means are over three folds.

- The apparent gain in sample disappears on a new season.
- Robust (max-min) and smoothed LP usually lose less than plain LP, but neither shows a reliable gain; every reported interval includes zero.
- Smoothed LP was added after seeing the first results, so it is exploratory.
- The value of water differs strongly between seasons (see the in-sample results).
- At a 90% budget, limiting late-stage water to 65% of full lowers fitted yield from 1765 to 1671 kg/ha.

## Interpretation

With three seasons, stage-specific allocation learned by LP is not supported over uniform deficit irrigation. A likely reason is that the stage response changes between seasons; Thorp et al. report significant season × stage-water interactions. This explanation is plausible but is not tested by the current analysis.

## Limitations

One site, one variety per trial, and three seasons. The bootstrap reflects plot noise, not the uncertainty of drawing a new season, and ignores block structure. Held-out water use can differ slightly from the nominal budget. The main cotton LP does not include prices, pumping costs, or a daily soil-water balance. No novelty is claimed: a systematic literature review has not been done.

The winter-farm module uses illustrative crop values and is not measured field evidence. The Trust Lab is a controlled simulation, not an empirical evaluation.

## Next steps

1. Condition the response on weather known before the late stage (AZMET).
2. Test on the 2022–2023 rate trials, accounting for their different experimental design.
3. Review the literature systematically.
4. Extend validation to additional sites, varieties, and seasons before making operational recommendations.
