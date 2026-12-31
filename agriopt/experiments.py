import sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .data import load, CSV
from .model import POLICIES, tables, solve, evaluate

OUT = CSV.parents[1] / "results"
YEARS = [2016, 2017, 2018]
BUDGETS = [0.65, 0.70, 0.80, 0.90, 1.00]
METHODS = {**{k: dict(allowed=v) for k, v in POLICIES.items()}, "Robust LP (max-min)": dict(robust=True), "Smoothed LP": dict(smooth=True)}

def cross_year(df, methods=METHODS):
    """Leave one year out: plan on two years, score on the third."""
    rows = []
    for test in YEARS:
        train = [y for y in YEARS if y != test]
        Y, W = tables(df, train)
        smoothed = tables(df, train, smooth=True)[0] if any(k.get("smooth") for k in methods.values()) else None
        for s in BUDGETS:
            for name, kw in methods.items():
                kw = dict(kw)
                Yk = smoothed if kw.pop("smooth", False) else Y
                lint, used = evaluate(df, test, solve(Yk, W, s, **kw)["lam"])
                rows.append((test, s, name, lint, used))
    return pd.DataFrame(rows, columns=["year", "budget", "method", "lint", "water_used"])

def in_sample(df):
    rows = []
    for y in YEARS:
        Y, W = tables(df, [y])
        for s in BUDGETS:
            for name, a in POLICIES.items():
                r = solve(Y, W, s, allowed=a)
                lint, used = evaluate(df, y, r["lam"])
                rows.append((y, s, name, lint, used, r["water_price"] * df[df.year == y].lint.mean()))
    return pd.DataFrame(rows, columns=["year", "budget", "method", "lint", "water_used", "price_per_full_budget"])

def bootstrap_draws(df, B, seed):
    """95% interval of cross-year gain over uniform deficit."""
    rng = np.random.default_rng(seed)
    groups = [g.index.to_numpy() for _, g in df.groupby(["year", "r1", "r2"])]
    pick = {k: METHODS[k] for k in ("Uniform deficit", "LP (stage-aware)", "Robust LP (max-min)", "Protect late stage", "Smoothed LP")}
    draws = []
    for _ in range(B):
        d = df.loc[np.concatenate([rng.choice(g, len(g)) for g in groups])]
        m = cross_year(d, pick).groupby(["budget", "method"]).lint.mean().unstack()
        draws.append(m.sub(m["Uniform deficit"], axis=0).drop(columns="Uniform deficit").stack())
    return pd.concat(draws, axis=1).T

def bootstrap(chunk):
    """Run one chunk (150 draws), then save it for later summarisation."""
    bootstrap_draws(load(), 150, 1000 + chunk).to_pickle(OUT / f"boot_{chunk}.pkl")

def summarise():
    q = pd.concat([pd.read_pickle(f) for f in sorted(OUT.glob("boot_*.pkl"))]).quantile([0.025, 0.5, 0.975]).T
    q.columns = ["low", "median", "high"]
    return q

def peak_capacity(df):
    Y, W = tables(df, YEARS)
    full2 = W.loc[(100, 100), "w2"]
    rows = []
    for f in (0.65, 0.8, 1.0, 1.2):
        r = solve(Y, W, 0.9, cap2=f * full2)
        rows.append((f, r["objective"] * df.lint.mean(), r["water"]))
    return pd.DataFrame(rows, columns=["stage2_capacity_vs_full", "lint_kg_ha", "water_used"])

def main():
    OUT.mkdir(exist_ok=True)
    df = load()
    cv, ins = cross_year(df), in_sample(df)
    mean = cv.groupby(["budget", "method"]).lint.mean().unstack()
    ci, cap = summarise(), peak_capacity(df)
    for name, t in [("cross_year", cv), ("in_sample", ins), ("peak_capacity", cap)]:
        t.to_csv(OUT / f"{name}.csv", index=False)
    mean.to_csv(OUT / "cross_year_mean.csv"); ci.to_csv(OUT / "bootstrap_gain.csv")
    ax = mean.plot(marker="o", figsize=(8, 5))
    ax.set(xlabel="Water budget (share of full in-season irrigation)", ylabel="Lint yield, held-out year (kg/ha)", title="Cross-year performance, mean of 3 folds")
    plt.tight_layout(); plt.savefig(OUT / "cross_year.png", dpi=150); plt.close()
    Y, W = tables(df, YEARS)
    pd.DataFrame({s: solve(Y, W, s)["lam"] for s in BUDGETS}).to_csv(OUT / "plans_all_years.csv")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == "bootstrap":
        bootstrap(int(sys.argv[2]))
    else:
        main()
