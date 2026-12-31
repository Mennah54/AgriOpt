# 🌱 AgriOpt

## Evidence-Aware Irrigation & Farm Planning Under Water Scarcity

> **Can an irrigation plan learned from previous seasons improve yield in a season it has never seen?** AgriOpt explores this question with linear programming, measured cotton field-trial data, leave-one-season-out evaluation, and interactive planning tools.

<p align="center">
<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/Optimization-Linear%20Programming-2E7D32?style=for-the-badge" alt="Linear Programming">
<img src="https://img.shields.io/badge/App-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
<img src="https://img.shields.io/badge/Validation-Leave--One--Season--Out-6A5ACD?style=for-the-badge" alt="Cross-season validation">
</p>

<p align="center"><a href="REPORT.md">Detailed Research Report</a> · <a href="#quick-start">Run the App</a> · <a href="#research-methodology">Methodology</a> · <a href="#key-research-finding">Main Finding</a></p>

---

## The research question

Water scarcity turns irrigation into an allocation problem: **how should a limited water budget be distributed across crop growth stages, and can an allocation learned from historical field trials generalize to a new season?**

AgriOpt investigates this question through a two-stage activity-analysis Linear Program (LP), evaluated on measured cotton field-trial data from Maricopa, Arizona (2016–2018). It also includes two interactive extensions — an illustrative multi-crop winter-farm planner and a simulation-based trust laboratory — to explore planning behavior under editable assumptions.

> **Central finding:** a stage-aware LP can appear beneficial when trained and evaluated on the same seasons, but that advantage does not persist reliably in the held-out-season evaluation. This is a research result, not a claim of universal optimization superiority.

## Project components

| Component | Purpose | Evidence status |
|---|---|---|
| Cotton field study | Optimizes irrigation allocation between two growth stages using field-trial observations | Measured plot-level data |
| Winter farm planner | Allocates water across four editable crop scenarios and two growth stages | Illustrative assumptions |
| Trust Lab | Simulates noisy observed seasons and evaluates a plan on a new simulated season | Synthetic / simulation-based |
| Cross-season experiments | Compares policies on seasons excluded from model fitting | Out-of-season evaluation |
| Bootstrap analysis | Quantifies plot-resampling uncertainty for cross-year gains | Plot resampling within year × treatment |

## Key research finding

The research report summarizes the stage-aware LP gain over uniform deficit irrigation. Values are differences in lint yield (kg/ha); held-out results are means across the three leave-one-season-out folds.

| Water budget | Same-season evaluation | Held-out-season evaluation | Held-out 95% interval |
|---:|---:|---:|---:|
| 65% | +30 | −25 | [−44, +30] |
| 70% | +85 | −87 | [−146, +108] |
| 80% | +100 | −177 | [−274, +15] |
| 90% | +110 | −172 | [−247, +59] |
| 100% | +108 | −180 | [−233, +139] |

**Interpretation.** The in-sample advantage disappears in the held-out-season test. Every reported held-out interval includes zero, so these experiments do not establish a reliable advantage over uniform deficit irrigation. Robust (max-min) and smoothed variants can reduce losses relative to plain LP in some settings, but do not demonstrate a reliable gain either. The smoothed variant is exploratory because it was introduced after the first results were observed.

![Cross-year performance of irrigation policies](results/cross_year.png)

*Mean held-out lint yield across the three leave-one-season-out folds.*

## Interactive implementation

### Cotton field — measured trial data
Explore irrigation decisions using the Maricopa cotton dataset. Adjust field area, training seasons, available water, late-stage delivery cap, and economic assumptions. Compare a stage-aware LP plan with a uniform-deficit baseline, inspect stage-level allocations, and run what-if scenarios.

### Multi-crop winter farm — illustrative scenario
Explore water allocation across wheat, fava beans, winter tomato, and sugar beet. Crop areas, yields, water requirements, prices, and sensitivity coefficients are illustrative and editable; this module is **not measured field evidence**.

### Trust Lab — simulation
Vary water budget, season-to-season variability, and number of observed seasons. The planner learns from noisy simulated seasons and is evaluated on a newly simulated season. Results are simulation outputs, not field-trial findings.

### Application screenshots
The repository includes the research performance figure, but not verified screenshots of the running Streamlit interface. Add real screenshots captured from the app to `assets/`:
- `assets/app-overview.png`
- `assets/cotton-dashboard.png`
- `assets/multi-crop-farm.png`
- `assets/trust-lab.png`

See [`assets/README.md`](assets/README.md). Use authentic app screenshots, not mockups or stock images.

---

## Research methodology

### Dataset and experimental design

The cotton study uses USDA-ARS irrigation trial data from Maricopa, Arizona, across **2016, 2017, and 2018**. The design contains four irrigation rates (60%, 80%, 100%, and 120%) at each of two growth stages: (1) first square to peak bloom; (2) peak bloom to 90% open boll.

The design contains 3 seasons × 4 × 4 treatment combinations × 4 replicates = **192 plots**. The response is measured fibre (lint) yield. Stage irrigation depths are reconstructed from the published experimental design. The data loader checks plot counts, treatment replication, irrigation totals, and yield validity.

The project report cites:

Thorp, K. R., Thompson, A. L., & Bronson, K. F. (2020). *Irrigation rate and timing effects on cotton yield and fiber quality*. **Agricultural Water Management, 234**, 106146. https://doi.org/10.1016/j.agwat.2020.106146

### Decision variables and optimization

Let λₖ denote the fraction of the field assigned to tested irrigation strategy k. A strategy represents one tested combination of early- and late-stage irrigation rates. The first optimization stage maximizes the training-period yield index subject to the water budget and optional stage-specific limits:

\[
\begin{aligned}
\max_{\lambda}\quad & \sum_k \lambda_k Y_k \\
\text{s.t.}\quad & \sum_k \lambda_k = 1,\\
& \sum_k \lambda_k W_k \le B,\\
& \sum_k \lambda_k W_{2k} \le P_2 \quad \text{(optional)},\\
& \lambda_k \ge 0.
\end{aligned}
\]

A second stage minimizes water use while retaining the first-stage optimum (within numerical tolerance). This is a lexicographic objective: **yield first, then water saving**. The implementation assumes areas assigned to different strategies do not interact and does not extrapolate beyond the tested treatment strategies in the main LP.

### Policies compared
- **LP (stage-aware):** can mix all tested stage-rate combinations.
- **Uniform deficit:** restricts irrigation to equal rates at both stages.
- **Protect late stage:** restricts feasible strategies to a late-stage-protective path.
- **Protect early stage:** restricts feasible strategies to an early-stage-protective path.
- **Robust LP (max-min):** maximizes the worst training-season yield.
- **Smoothed LP:** uses an exploratory quadratic response surface fitted to training data.

### Evaluation protocol

The primary generalization experiment uses **leave-one-season-out evaluation**: hold out one season; fit planning inputs using the other two; optimize under water budgets of 65%, 70%, 80%, 90%, and 100%; evaluate the plan using the held-out season's observed treatment outcomes; repeat until each season has served as the test season.

Bootstrap intervals are calculated by resampling plots within season × treatment groups. These intervals characterize plot-resampling uncertainty; they do not capture the full uncertainty of sampling a new season.

For detailed experimental definitions, numerical outputs, interpretation, limitations, and next steps, see **[REPORT.md](REPORT.md)**.

## Repository structure

```text
AgriOpt/
├── app.py                    # Streamlit application entry point
├── agriopt/                  # Optimization models and experiments
├── views/                    # Streamlit pages: home, cotton, farm, trust
├── data/plots.csv            # Cotton analysis table (192 plots)
├── results/                  # Experimental outputs and research figure
├── tests/                    # Automated tests
├── assets/                   # Location for authentic app screenshots
├── REPORT.md                 # Detailed research report
├── requirements.txt
└── .github/workflows/        # Continuous integration
```

## Quick start

**Requirements:** Python 3.10+, pip, Windows/macOS/Linux.

```bash
git clone https://github.com/Mennah54/AgriOpt.git
cd AgriOpt
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and run the app:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app normally opens at `http://localhost:8501`.

### Run tests

```bash
pytest -q
```

### Reproduce the main experiments

```bash
python -m agriopt.experiments
```

The pipeline writes cross-year, in-sample, peak-capacity, mean-performance, bootstrap-summary, and all-years plan outputs under `results/`. The bootstrap summary expects chunk files generated by the bootstrap workflow; inspect `agriopt/experiments.py` and `REPORT.md` before starting a full reproduction.

## Data provenance and responsible interpretation

- Cotton: measured plot-level data included in `data/plots.csv` and the cited Maricopa trial design.
- Winter-farm crop table: **illustrative scenario values** embedded in `agriopt/farm.py`.
- Trust Lab: controlled simulation, not an empirical field evaluation.
- User-edited dashboard values: hypothetical scenario inputs.
- Cross-year evaluation is the key test of seasonal generalization; in-sample performance alone is not evidence of out-of-season reliability.

## Limitations

The cotton analysis covers one site, one variety per trial, and three seasons. The bootstrap resamples plots within season × treatment and does not model block structure or the uncertainty of drawing another season. Held-out water use can differ slightly from the nominal budget. The project does not include crop prices or pumping costs in the main research LP, nor a daily soil-water balance. The exploratory smoothed model is not a confirmatory result. A systematic literature review has not been conducted, and the project does not claim methodological novelty.

## Planned research extensions
1. Condition the response on weather information available before the late irrigation stage (for example, AZMET observations).
2. Evaluate on the 2022–2023 irrigation-rate trials, accounting for their different experimental design.
3. Conduct a systematic literature review and position the work against prior irrigation-allocation and robust optimization studies.
4. Extend validation to additional sites, varieties, and seasons before making operational recommendations.

## Citation

If you use this repository academically or technically, cite the underlying field-trial publication and identify the AgriOpt repository version used. Do not treat illustrative winter-farm or Trust Lab outputs as empirical field measurements.

## License

No license is currently specified. Unless a license is added, standard copyright applies and reuse permissions are not automatically granted.
