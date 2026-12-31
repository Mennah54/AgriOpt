"""Activity-analysis LP: lambda_k = share of the field managed with tested treatment k."""
import numpy as np
import pandas as pd
from scipy.optimize import linprog

POLICIES = {
    "LP (stage-aware)": lambda a, b: True,
    "Uniform deficit": lambda a, b: a == b,
    "Protect late stage": lambda a, b: (a, b) in {(60,60),(60,80),(60,100),(80,100),(100,100)},
    "Protect early stage": lambda a, b: (a, b) in {(60,60),(80,60),(100,60),(100,80),(100,100)},
}

def tables(df, years, smooth=False):
    """Per treatment: yield index (year mean = 1) per year, and water as a share of full (100-100)."""
    g = df.groupby(["year", "r1", "r2"])[["lint", "w1", "w2"]].mean()
    Y = pd.concat({y: g.loc[y].lint / df[df.year == y].lint.mean() for y in years}, axis=1)
    full = {y: g.loc[(y, 100, 100)].w1 + g.loc[(y, 100, 100)].w2 for y in years}
    W = sum(g.loc[y][["w1", "w2"]] / full[y] for y in years) / len(years)
    if smooth:
        a, b = W.w1.to_numpy(), W.w2.to_numpy()
        X = np.c_[np.ones(len(a)), a, b, a * a, b * b, a * b]
        coef = np.linalg.lstsq(X, Y.mean(axis=1).to_numpy(), rcond=None)[0]
        Y = pd.DataFrame({"fitted": X @ coef}, index=W.index)
    return Y, W

def solve(Y, W, budget, cap1=None, cap2=None, allowed=None, robust=False):
    """Stage 1: max yield (mean, or worst training year). Stage 2: min water keeping it."""
    n = len(W)
    w = W.sum(axis=1).to_numpy()
    rows, rhs = [w], [budget]
    for col, cap in (("w1", cap1), ("w2", cap2)):
        if cap is not None:
            rows.append(W[col].to_numpy()); rhs.append(cap)
    keep = [allowed is None or bool(allowed(*k)) for k in W.index]
    bounds = [(0, 1 if k else 0) for k in keep]
    Aeq, beq = np.ones((1, n)), [1]
    A, b = np.array(rows), np.array(rhs, float)
    if robust:
        A = np.vstack([np.c_[A, np.zeros(len(A))], np.c_[-Y.to_numpy().T, np.ones(Y.shape[1])]])
        b = np.r_[b, np.zeros(Y.shape[1])]
        Aeq, bounds = np.c_[Aeq, 0], bounds + [(None, None)]
        obj = np.r_[np.zeros(n), -1]
    else:
        obj = -Y.mean(axis=1).to_numpy()
    r = linprog(obj, A_ub=A, b_ub=b, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
    if not r.success:
        raise RuntimeError("No feasible plan for this water budget: " + r.message)
    s = linprog(np.r_[w, 0] if robust else w, A_ub=np.vstack([A, obj]), b_ub=np.r_[b, r.fun + 1e-9],
                A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
    if not s.success:
        raise RuntimeError("Water-saving stage failed: " + s.message)
    lam = np.where(s.x[:n] < 1e-7, 0, s.x[:n])
    return dict(lam=pd.Series(lam, index=W.index), objective=-r.fun, water=float(lam @ w),
                water_price=float(-r.ineqlin.marginals[0]))

def evaluate(df, year, lam):
    """Lint (kg/ha) and water share that the plan gets in one observed year."""
    g = df[df.year == year].groupby(["r1", "r2"])[["lint", "w1", "w2"]].mean()
    full = g.loc[(100, 100)].w1 + g.loc[(100, 100)].w2
    return float(lam @ g.lint), float(lam @ (g.w1 + g.w2) / full)
