"""Week 4 - tests of the LCG (owner: A; generator written by C).
Period on small moduli, chi-square, Kolmogorov-Smirnov and runs-up-and-down
tests, compared with numpy's PCG64."""
import math

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats as st

from msim.reporting import Macros, savefig, save_json, write_table
from msim.rng import LCG, period

N = 10_000
SEEDS = [1, 12345, 987654321, 20262027, 42]


def chi2_uniform(u, k=20):
    obs, _ = np.histogram(u, bins=k, range=(0, 1))
    e = len(u) / k
    stat = float(((obs - e) ** 2 / e).sum())
    return stat, float(st.chi2.sf(stat, k - 1))


def ks_uniform(u):
    r = st.kstest(u, "uniform")
    return float(r.statistic), float(r.pvalue)


def runs_up_down(u):
    d = np.sign(np.diff(u))
    d = d[d != 0]
    R = 1 + int(np.sum(d[1:] != d[:-1]))
    n = len(u)
    mu, var = (2 * n - 1) / 3, (16 * n - 29) / 90
    z = (R - mu) / math.sqrt(var)
    return R, z, float(2 * st.norm.sf(abs(z)))


def main():
    m = Macros("w4_rng")
    # period on small moduli
    rows = []
    for a, c, mod, note in [(3, 0, 31, "multiplicative, $a$ primitive root"),
                            (2, 0, 31, "multiplicative, $a$ not primitive"),
                            (5, 3, 16, "mixed, Hull--Dobell satisfied"),
                            (4, 3, 16, "mixed, $a-1$ not mult. of 4"),
                            (16807, 0, 127, "Park--Miller $a$, $m=127$")]:
        rows.append([f"${a}$", f"${c}$", f"${mod}$", f"${period(a, c, mod)}$", note])
    write_table("w4_period", ["$a$", "$c$", "$m$", "Period", "Comment"], rows,
                "Period of small LCGs (full period is $m-1$ for multiplicative, $m$ for mixed).",
                "tab:period", colspec="rrrrl")

    res = {"lcg": [], "numpy": []}
    for s in SEEDS:
        for kind in ("lcg", "numpy"):
            u = LCG(seed=s).sample(N) if kind == "lcg" else np.random.default_rng(s).random(N)
            c2, pc = chi2_uniform(u)
            ks, pk = ks_uniform(u)
            R, z, pr = runs_up_down(u)
            res[kind].append({"seed": s, "chi2": c2, "p_chi2": pc, "ks": ks, "p_ks": pk,
                              "runs": R, "z": z, "p_runs": pr, "mean": float(u.mean()), "var": float(u.var())})
    rows = []
    for kind, label in (("lcg", "LCG 16807"), ("numpy", "PCG64")):
        for r in res[kind]:
            rows.append([label if r is res[kind][0] else "", str(r["seed"]), r["chi2"], r["p_chi2"],
                         r["ks"], r["p_ks"], r["z"], r["p_runs"]])
    write_table("w4_rng_tests", ["Generator", "Seed", "$\\chi^2_{19}$", "$p$", "$D$", "$p$",
                                 "$Z_{runs}$", "$p$"], rows,
                f"Uniformity and independence tests on $N={N:,}$ numbers ($\\alpha=0.05$; "
                "critical values $\\chi^2_{0.95,19}=30.14$, $D_{0.05}=0.0136$, $|Z|<1.96$).".replace(",", "\\,", 1),
                "tab:rngtests", colspec="llrrrrrr")
    passed = sum(r["p_chi2"] > 0.05 and r["p_ks"] > 0.05 and r["p_runs"] > 0.05 for r in res["lcg"])
    m.add("lcgPassed", passed, 0)
    m.add("lcgSeeds", len(SEEDS), 0)
    passed_np = sum(r["p_chi2"] > 0.05 and r["p_ks"] > 0.05 and r["p_runs"] > 0.05 for r in res["numpy"])
    m.add("npPassed", passed_np, 0)

    u = LCG(seed=12345).sample(N)
    fig, axes = plt.subplots(1, 3, figsize=(9, 2.8))
    axes[0].hist(u, bins=20, color="#4C72B0", alpha=0.8)
    axes[0].axhline(N / 20, color="red", lw=1)
    axes[0].set(title="LCG histogram (20 classes)", xlabel="u")
    axes[1].scatter(u[:-1][:3000], u[1:][:3000], s=1)
    axes[1].set(title=r"pairs $(U_i, U_{i+1})$", xlabel="$U_i$", ylabel="$U_{i+1}$")
    small = LCG(seed=1, a=3, m=31).sample(30)
    axes[2].scatter(small[:-1], small[1:], s=10, color="C3")
    axes[2].set(title="lattice of a small LCG (a=3, m=31)", xlabel="$U_i$", ylabel="$U_{i+1}$")
    savefig(fig, "w4_rng")
    # speed note: pure-Python LCG vs numpy
    import time
    t0 = time.perf_counter(); LCG(1).sample(200_000); t1 = time.perf_counter()
    np.random.default_rng(1).random(200_000); t2 = time.perf_counter()
    m.add("lcgSpeedRatio", (t1 - t0) / max(t2 - t1, 1e-9), 0)
    save_json("w4_rng", res)
    m.save()
    print("LCG passed", passed, "/", len(SEEDS), "numpy passed", passed_np)


if __name__ == "__main__":
    main()
