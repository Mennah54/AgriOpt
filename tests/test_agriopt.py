import pandas as pd
import pytest
from agriopt.data import check
from agriopt.model import POLICIES, solve

def test_data_design_and_replicates():
    df = pd.read_csv("data/plots.csv")
    assert len(check(df)) == 192

def test_invalid_plot_count_is_rejected():
    df = pd.read_csv("data/plots.csv").iloc[:-1]
    with pytest.raises(ValueError):
        check(df)

def test_linear_program_respects_budget():
    df = pd.read_csv("data/plots.csv")
    g = df.groupby(["year", "r1", "r2"])[["lint", "w1", "w2"]].mean()
    y = g.loc[2016].lint / df[df.year == 2016].lint.mean()
    full = g.loc[(2016, 100, 100)].w1 + g.loc[(2016, 100, 100)].w2
    w = g.loc[2016][["w1", "w2"]] / full
    result = solve(y.to_frame("y"), w, 0.8, allowed=POLICIES["LP (stage-aware)"])
    assert result["water"] <= 0.8 + 1e-7
    assert result["lam"].sum() == pytest.approx(1.0)
