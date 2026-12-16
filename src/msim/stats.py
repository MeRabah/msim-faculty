"""Input data analysis: descriptive statistics, fitting and goodness-of-fit
tests (Week 2, Chapters 1 and 6)."""
from __future__ import annotations

import numpy as np
from scipy import stats as st


def describe(x) -> dict:
    x = np.asarray(x, dtype=float)
    return {"n": int(x.size), "mean": float(x.mean()), "var": float(x.var(ddof=1)),
            "sd": float(x.std(ddof=1)), "cv": float(x.std(ddof=1) / x.mean()),
            "min": float(x.min()), "max": float(x.max()), "median": float(np.median(x))}


# --------------------------------------------------------- MLE fits
def fit(law: str, x) -> tuple[dict, object]:
    """Return (params, frozen scipy distribution)."""
    x = np.asarray(x, dtype=float)
    if law == "exponential":
        mean = x.mean()
        return {"mean": mean}, st.expon(scale=mean)
    if law == "normal":
        mu, sd = x.mean(), x.std(ddof=1)
        return {"mu": mu, "sd": sd}, st.norm(mu, sd)
    if law == "uniform":
        a, b = x.min(), x.max()
        return {"a": a, "b": b}, st.uniform(a, b - a)
    if law == "lognormal":
        s, loc, scale = st.lognorm.fit(x, floc=0)
        return {"sigma": s, "mu": float(np.log(scale))}, st.lognorm(s, 0, scale)
    raise ValueError(law)


N_PARAMS = {"exponential": 1, "normal": 2, "uniform": 2, "lognormal": 2}


def chi2_test(x, dist, n_params: int, k: int | None = None) -> dict:
    """Chi-square GOF with k equiprobable classes (expected n/k >= 5).
    df = k - 1 - (number of estimated parameters)."""
    x = np.asarray(x, dtype=float)
    n = x.size
    k = k or max(5, min(20, n // 5))
    edges = dist.ppf(np.linspace(0, 1, k + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    obs, _ = np.histogram(x, bins=edges)
    exp = np.full(k, n / k)
    stat = float(np.sum((obs - exp) ** 2 / exp))
    df = k - 1 - n_params
    p = float(st.chi2.sf(stat, df))
    crit = float(st.chi2.ppf(0.95, df))
    return {"stat": stat, "df": df, "p": p, "crit": crit, "k": k, "obs": obs.tolist()}


def ks_test(x, dist) -> dict:
    """Kolmogorov-Smirnov with parameters estimated from the same data.
    Note: the classical critical values are then conservative (Lilliefors)."""
    r = st.kstest(np.asarray(x, dtype=float), dist.cdf)
    n = len(x)
    return {"stat": float(r.statistic), "p": float(r.pvalue), "crit": 1.36 / np.sqrt(n)}


def fit_and_test(x, laws=("exponential", "normal", "uniform"), alpha: float = 0.05) -> list[dict]:
    out = []
    for law in laws:
        params, dist = fit(law, x)
        c = chi2_test(x, dist, N_PARAMS[law])
        k = ks_test(x, dist)
        out.append({"law": law, "params": params, "chi2": c, "ks": k,
                    "accept_chi2": c["p"] > alpha, "accept_ks": k["p"] > alpha})
    return out


def counts_to_rate(counts, interval_min: float) -> dict:
    """From counts per interval (e.g. 5 min) to a rate estimate with a 95% CI
    (Poisson: Var(N) = E(N)); also index of dispersion (=1 for Poisson)."""
    c = np.asarray(counts, dtype=float)
    lam = c.mean() / interval_min
    se = np.sqrt(c.sum()) / (c.size * interval_min)
    disp = float(c.var(ddof=1) / c.mean()) if c.mean() > 0 else float("nan")
    return {"rate": float(lam), "ci": [float(lam - 1.96 * se), float(lam + 1.96 * se)],
            "dispersion": disp}
