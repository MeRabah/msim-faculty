"""Week 4 - checks of the variate generators (owner: A; generators by C)."""
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats as st

from msim.reporting import Macros, savefig, save_json, write_table
from msim.rng import LCG
from msim.variates import BoxMuller, discrete, exponential

N = 20_000


def main():
    m = Macros("w4_variates")
    g = LCG(seed=2027)
    x_exp = np.array([exponential(g, 1.2) for _ in range(N)])
    bm = BoxMuller(LCG(seed=2028))
    x_norm = np.array([bm.normal(300, 90) for _ in range(N)])
    probs = [0.60, 0.10, 0.10, 0.10, 0.10]          # first row of P
    g3 = LCG(seed=2029)
    x_disc = np.array([discrete(g3, probs) for _ in range(N)])

    ks_e = st.kstest(x_exp, st.expon(scale=1.2).cdf)
    ks_n = st.kstest(x_norm, st.norm(300, 90).cdf)
    obs = np.bincount(x_disc, minlength=5)
    c2 = st.chisquare(obs, np.array(probs) * N)

    fig, axes = plt.subplots(1, 3, figsize=(9, 2.8))
    grid = np.linspace(0, 8, 200)
    axes[0].hist(x_exp, bins=60, range=(0, 8), density=True, alpha=0.6)
    axes[0].plot(grid, st.expon(scale=1.2).pdf(grid), "r")
    axes[0].set(title="Exponential (mean 1.2), inverse transform")
    grid = np.linspace(0, 600, 200)
    axes[1].hist(x_norm, bins=60, density=True, alpha=0.6)
    axes[1].plot(grid, st.norm(300, 90).pdf(grid), "r")
    axes[1].set(title="Normal(300, 90), Box--Muller")
    axes[2].bar(np.arange(5) - 0.2, obs / N, width=0.4, label="generated")
    axes[2].bar(np.arange(5) + 0.2, probs, width=0.4, label="target")
    axes[2].set_xticks(range(5), ["C", "L", "B", "F", "O"])
    axes[2].set(title="Discrete (row C of P), inverse transform")
    axes[2].legend(fontsize=7)
    savefig(fig, "w4_variates")
    rows = [["Exponential", "inverse transform", float(x_exp.mean()), 1.2, float(x_exp.var()), 1.44,
             f"KS $p={ks_e.pvalue:.3f}$"],
            ["Normal", "Box--Muller", float(x_norm.mean()), 300.0, float(x_norm.var()), 8100.0,
             f"KS $p={ks_n.pvalue:.3f}$"],
            ["Discrete", "inverse transform", float(x_disc.mean()), float(np.dot(range(5), probs)),
             float(x_disc.var()), float(np.dot(np.arange(5) ** 2, probs) - np.dot(range(5), probs) ** 2),
             f"$\\chi^2$ $p={c2.pvalue:.3f}$"]]
    write_table("w4_variates", ["Law", "Method", "Mean", "Theory", "Variance", "Theory", "Test"], rows,
                f"Variates generated from the LCG ($N={N:,}$ each).".replace(",", "\\,"), "tab:variates",
                colspec="llrrrrl", nd=3)
    # one test at alpha = 0.05 rejects a correct generator 5% of the time:
    # repeat on 20 independent seeds and count the rejections
    rej = 0
    for sd in range(20):
        gg = LCG(seed=1000 + sd)
        xx = [exponential(gg, 1.2) for _ in range(5000)]
        rej += st.kstest(xx, st.expon(scale=1.2).cdf).pvalue < 0.05
    m.add("expRejections", rej, 0)
    m.add("ksExpP", ks_e.pvalue, 3)
    m.add("ksNormP", ks_n.pvalue, 3)
    m.add("chiDiscP", c2.pvalue, 3)
    save_json("w4_variates", {"ks_exp": [ks_e.statistic, ks_e.pvalue], "ks_norm": [ks_n.statistic, ks_n.pvalue],
                              "chi2_disc": [c2.statistic, c2.pvalue]})
    m.save()
    print("p:", ks_e.pvalue, ks_n.pvalue, c2.pvalue)


if __name__ == "__main__":
    main()
