"""Semi-simulated winter farm. All crop values are illustrative."""
import itertools
import numpy as np
import pandas as pd
from scipy.optimize import linprog

RATES = (0.6, 0.8, 1.0)
PLANS = np.array(list(itertools.product(RATES, RATES)))
CROPS = pd.DataFrame(
    [["Wheat", 4, 4500, 7.0, 300, 0.35, 0.65], ["Fava beans", 2, 4000, 3.5, 700, 0.30, 0.80],
     ["Winter tomato", 1.5, 5500, 40.0, 180, 0.60, 0.90], ["Sugar beet", 2.5, 6500, 55.0, 60, 0.45, 0.35]],
    columns=["crop", "area_ha", "full_water_m3_ha", "full_yield_t_ha", "value_per_t", "early_sens", "late_sens"])

def yields(c):
    """Relative yield per crop and plan: linear response, floored at zero."""
    s = c[["early_sens", "late_sens"]].to_numpy(float)
    return np.clip(1 - s @ (1 - PLANS).T, 0, None)

def plan(c, water, policy="LP", cap_late=None):
    """Return crop-by-plan area shares. Both stages receive half full water."""
    n, k = len(c), len(PLANS)
    size = (c.area_ha * c.full_water_m3_ha).to_numpy(float)
    value = (c.area_ha * c.full_yield_t_ha * c.value_per_t).to_numpy(float)
    W = np.outer(size, PLANS.mean(axis=1))
    A, b = [W.ravel()], [water]
    if cap_late is not None:
        A.append(np.outer(size, PLANS[:, 1] / 2).ravel()); b.append(cap_late)
    ok = PLANS[:, 0] == PLANS[:, 1] if policy == "Uniform" else np.ones(k, bool)
    bounds = [(0, 1 if o else 0) for _ in range(n) for o in ok]
    Aeq = np.kron(np.eye(n), np.ones(k))
    if policy == "Uniform":
        same = np.zeros(((n - 1) * k, n * k))
        for i in range(1, n):
            same[(i - 1) * k:i * k, :k] = np.eye(k)
            same[(i - 1) * k:i * k, i * k:(i + 1) * k] = -np.eye(k)
        Aeq = np.vstack([Aeq, same])
    r = linprog(-(value[:, None] * yields(c)).ravel(), A_ub=A, b_ub=b, A_eq=Aeq,
                b_eq=np.r_[np.ones(n), np.zeros(len(Aeq) - n)], bounds=bounds, method="highs")
    if not r.success:
        raise RuntimeError("No feasible plan: add water or raise the late-stage limit.")
    return r.x.reshape(n, k)

def score(c, lam, water_unused=None):
    value = (c.area_ha * c.full_yield_t_ha * c.value_per_t).to_numpy(float)
    return float((value[:, None] * yields(c) * lam).sum())

def trust(c, share, seasons, noise, trials=150, seed=7):
    """Learn from noisy seasons and score on a new season; outputs expected and realized gains."""
    rng = np.random.default_rng(seed)
    water = share * float((c.area_ha * c.full_water_m3_ha).sum())
    def season():
        d = c.copy()
        for col in ("early_sens", "late_sens"):
            d[col] = c[col] * rng.lognormal(-noise**2 / 2, noise, len(c))
            d[col] = d[col].clip(upper=1.2)
        return d
    uni = plan(c, water, "Uniform")
    out = []
    for _ in range(trials):
        obs = [season() for _ in range(seasons)]
        seen = c.copy()
        for col in ("early_sens", "late_sens"):
            seen[col] = sum(o[col] for o in obs) / seasons
        lam, new = plan(seen, water), season()
        out.append((score(seen, lam) / score(seen, uni) - 1, score(new, lam) / score(new, uni) - 1))
    e, a = np.array(out).T
    return 100 * e.mean(), 100 * a.mean(), 100 * float((a > 1e-9).mean())
