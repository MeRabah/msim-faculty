"""Week 2 - input data analysis (owner: A).

Interarrival times at the entrance and service times at the cafeteria:
descriptive statistics, histograms, MLE fits, chi-square and K-S tests
at alpha = 0.05. Uses data/measured if filled, else the synthetic placeholder."""
import matplotlib.pyplot as plt
import numpy as np

from msim import stats
from msim.data import load, to_minutes
from msim.reporting import Macros, savefig, save_json, write_table

LAWS = ("exponential", "normal", "uniform")


def series():
    rows, src_e = load("entrance_timestamps")
    t = np.sort([to_minutes(r["arrival_time"]) for r in rows])
    inter = np.diff(t) * 60  # seconds
    rows, src_c = load("cafeteria_service")
    serv = np.array([to_minutes(r["service_end"]) - to_minutes(r["service_start"]) for r in rows]) * 60
    counts, src_n = load("entrance_counts_5min")
    return {"inter": (inter, src_e), "serv": (serv, src_c),
            "counts": ([int(r["count"]) for r in counts], [r["interval_start"] for r in counts], src_n)}


def plot_fit(ax, x, results, title):
    ax.hist(x, bins="auto", density=True, alpha=0.55, color="#4C72B0", label="data")
    grid = np.linspace(0, x.max() * 1.05, 300)
    from scipy import stats as st
    for r in results:
        p = r["params"]
        if r["law"] == "exponential":
            y = st.expon(scale=p["mean"]).pdf(grid)
        elif r["law"] == "normal":
            y = st.norm(p["mu"], p["sd"]).pdf(grid)
        else:
            y = st.uniform(p["a"], p["b"] - p["a"]).pdf(grid)
        ax.plot(grid, y, lw=1.4, label=r["law"])
    ax.set_title(title)
    ax.set_xlabel("seconds")
    ax.legend(fontsize=7)


def main():
    S = series()
    m = Macros("w2_input_analysis")
    out, rows = {}, []
    fig, axes = plt.subplots(1, 2, figsize=(8, 3))
    for (key, label), ax in zip([("inter", "Entrance interarrival (s)"),
                                 ("serv", "Cafeteria service (s)")], axes):
        x, src = S[key]
        d = stats.describe(x)
        res = stats.fit_and_test(x, LAWS)
        out[key] = {"source": src, "describe": d, "fits": res}
        plot_fit(ax, x, res, f"{label} -- {src}")
        for r in res:
            names = {"mean": "mean", "mu": "$\\mu$", "sd": "$\\sigma$", "a": "$a$", "b": "$b$"}
            prm = ", ".join(f"{names[k]}={v:.2f}" for k, v in r["params"].items())
            rows.append([label if r is res[0] else "", r["law"], prm,
                         f"{r['chi2']['stat']:.2f} ({r['chi2']['df']})", r["chi2"]["p"],
                         r["ks"]["stat"], r["ks"]["p"],
                         "accept" if (r["accept_chi2"] and r["accept_ks"]) else "reject"])
        p = "Inter" if key == "inter" else "Serv"
        m.add(f"n{p}", d["n"], 0)
        m.add(f"mean{p}", d["mean"], 2)
        m.add(f"var{p}", d["var"], 1)
        m.add(f"cv{p}", d["cv"], 2)
        m.add(f"src{p}", src)
    savefig(fig, "w2_fits")
    write_table("w2_fits", ["Series", "Law", "MLE parameters", "$\\chi^2$ (df)", "$p_{\\chi^2}$",
                            "$D_{KS}$", "$p_{KS}$", "Decision"], rows,
                "Goodness-of-fit tests at $\\alpha=0.05$ (times in seconds).", "tab:fits",
                colspec="llp{3.4cm}rrrrl")

    counts, starts, src = S["counts"]
    c = np.array(counts)
    early, late = c[:6], c[6:]
    r1, r2 = stats.counts_to_rate(early, 5), stats.counts_to_rate(late, 5)
    out["counts"] = {"source": src, "7:30-8:00": r1, "8:00-8:30": r2}
    m.add("rateEarly", r1["rate"], 2)
    m.add("rateLate", r2["rate"], 2)
    m.add("dispEarly", r1["dispersion"], 2)
    m.add("dispLate", r2["dispersion"], 2)
    m.add("srcCounts", src)
    save_json("w2_input_analysis", out)
    m.save()
    print({k: (v["describe"]["mean"] if "describe" in v else "") for k, v in out.items()})


if __name__ == "__main__":
    main()
