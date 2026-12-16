"""Week 5 - warm-up period of the noon cafeteria with Welch's method (owner: A).
Steady-state study: constant lambda = 2/min, 3 counters, system starts empty."""
import matplotlib.pyplot as plt
import numpy as np

from msim.config import load_config
from msim.output_analysis import warmup_from_welch, welch
from msim.reporting import Macros, savefig, save_json
from msim.sim.queues import mmc_sim

R, T, BATCH = 50, 600.0, 2.0     # replications, run length (min), batch (min)


def main():
    cfg = load_config()
    c = cfg["cafeteria"]
    Y = np.array([mmc_sim(c["peak_rate"], c["service_mean"], c["counters"], T, seed=500 + r,
                          batch=BATCH)["batch_wait"] for r in range(R)])
    m = Macros("w5_welch")
    curves = {w: welch(Y, w) for w in (5, 15, 30)}
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3))
    x = np.arange(Y.shape[1]) * BATCH
    axes[0].plot(x, Y.mean(axis=0), lw=0.6, color="gray", label="mean over replications")
    for w, cur in curves.items():
        axes[0].plot(np.arange(len(cur)) * BATCH, cur, label=f"Welch w = {w}")
    from msim.analytic.queues import mmc
    wq = mmc(c["peak_rate"], 1 / c["service_mean"], c["counters"])["Wq"]
    axes[0].axhline(wq, color="red", ls="--", lw=1, label=f"M/M/3 $W_q$ = {wq:.2f}")
    axes[0].set(xlabel="arrival time (min after opening)", ylabel="mean wait (min)",
                title=f"Welch's method, {R} replications")
    axes[0].legend(fontsize=6.5)
    cur = curves[15]
    k = warmup_from_welch(cur, tol=0.10)
    warm = float(2 * np.ceil(k * BATCH / 10) * 10)      # doubled and rounded: safety margin
    axes[1].plot(np.arange(120) * BATCH, cur[:120], color="C1")
    axes[1].axvline(warm, color="k", ls=":", label=f"warm-up = {warm:.0f} min")
    axes[1].axhline(wq, color="red", ls="--", lw=1)
    axes[1].set(xlabel="min", title="zoom on the first 4 hours (w = 15)")
    axes[1].legend(fontsize=7)
    savefig(fig, "w5_welch")
    m.add("welchReps", R, 0)
    m.add("welchT", T, 0)
    m.add("welchBatch", BATCH, 0)
    m.add("welchRaw", k * BATCH, 0)
    m.add("warmup", warm, 0)
    save_json("w5_welch", {"warmup": warm, "raw_index": k, "batch": BATCH})
    m.save()
    print("warm-up", warm, "raw", k * BATCH)


if __name__ == "__main__":
    main()
