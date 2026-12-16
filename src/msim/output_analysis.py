"""Output analysis (Week 5, Chapter 6): confidence intervals over independent
replications, number of replications, Welch's warm-up method."""
from __future__ import annotations

import math

import numpy as np
from scipy import stats as st


def ci(samples, level: float = 0.95) -> dict:
    """t-based CI for the mean of independent replications."""
    x = np.asarray(samples, dtype=float)
    x = x[np.isfinite(x)]
    n = x.size
    m = float(x.mean())
    if n < 2:
        return {"n": n, "mean": m, "sd": float("nan"), "half": float("nan"),
                "lo": float("nan"), "hi": float("nan")}
    s = float(x.std(ddof=1))
    t = float(st.t.ppf(0.5 + level / 2, n - 1))
    h = t * s / math.sqrt(n)
    return {"n": n, "mean": m, "sd": s, "half": h, "lo": m - h, "hi": m + h}


def required_replications(samples, rel_precision: float = None, abs_precision: float = None,
                          level: float = 0.95) -> int:
    """Smallest n with t_{n-1} s / sqrt(n) <= epsilon (iterated, with the
    pilot standard deviation s)."""
    x = np.asarray(samples, dtype=float)
    s, m = x.std(ddof=1), x.mean()
    eps = abs_precision if abs_precision is not None else rel_precision * abs(m)
    if s == 0:
        return 2
    n = 2
    while True:
        t = st.t.ppf(0.5 + level / 2, n - 1)
        if t * s / math.sqrt(n) <= eps:
            return n
        n += 1
        if n > 100_000:
            return n


def paired_diff_ci(a, b, level: float = 0.95) -> dict:
    """CI of E[b - a] with common random numbers (paired replications)."""
    d = np.asarray(b, dtype=float) - np.asarray(a, dtype=float)
    return ci(d, level)


def welch(Y: np.ndarray, w: int) -> np.ndarray:
    """Welch's moving average. Y: (replications x m) observations.
    Average over replications, then smooth with a centred window of size w
    (shrinking at the start as in Law & Kelton)."""
    ybar = np.asarray(Y, dtype=float).mean(axis=0)
    m = ybar.size
    out = np.empty(m - w)
    for i in range(m - w):
        if i < w:
            out[i] = ybar[: 2 * i + 1].mean()
        else:
            out[i] = ybar[i - w: i + w + 1].mean()
    return out


def warmup_from_welch(curve: np.ndarray, tol: float = 0.10) -> int:
    """First index where the smoothed curve enters the band +/- tol (relative)
    around its second-half mean. Welch's method is graphical; this rule only
    makes the visual choice reproducible. A safety margin is added by the caller."""
    ref = curve[len(curve) // 2:].mean()
    inside = np.abs(curve - ref) <= tol * abs(ref)
    return int(np.argmax(inside)) if inside.any() else len(curve)
