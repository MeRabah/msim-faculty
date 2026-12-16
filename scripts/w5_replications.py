"""Week 5 - independent replications of the base day, 95% confidence
intervals, number of replications needed (owner: A)."""
import matplotlib.pyplot as plt
import numpy as np

from msim.config import load_config
from msim.experiments import replicate
from msim.output_analysis import required_replications
from msim.reporting import Macros, savefig, save_json, write_table

MEASURES = [
    ("peak_present", "Peak number of people present", 0, 0.02),
    ("t_peak", "Time of the peak (min since 0:00)", 0, None),
    ("seat_occ_mean", "Teaching-seat occupation (sessions)", 3, 0.02),
    ("lib_full_frac", "Fraction of the day the library is full", 3, 0.05),
    ("lib_rejects", "Students refused at the library", 0, 0.05),
    ("caf_wait_mean", "Cafeteria mean wait, whole day (min)", 3, 0.05),
    ("caf_wait_peak", "Cafeteria mean wait, 11:30--13:30 (min)", 3, 0.05),
    ("caf_pwait_peak", "Cafeteria P(wait), 11:30--13:30", 3, 0.05),
    ("caf_q_max", "Cafeteria max queue length", 1, 0.05),
    ("pr_reject_prob", "Printer rejection probability", 4, 0.10),
    ("pr_W", "Printer response time $W$ (min)", 3, 0.05),
    ("lab_util_mean", "Lab utilisation (mean over day)", 3, 0.02),
    ("lab_block_prob", "Free-access blocking probability", 4, None),
    ("lab_trunc_frac", "Free-access users cut by a session", 3, 0.05),
]


def main():
    cfg = load_config()
    n = cfg["sim"]["replications"]
    seed = cfg["sim"]["base_seed"]
    res = replicate(cfg, n, seed, keep_ts=True)
    m = Macros("w5_replications")
    rows = []
    need = {}
    for key, label, nd, prec in MEASURES:
        c = res["ci"][key]
        x = res["scalars"][key]
        nreq = required_replications(x, rel_precision=prec) if prec and np.std(x) > 0 else None
        need[key] = nreq
        rows.append([label, c["mean"], c["half"], f"[{c['lo']:.{nd}f}, {c['hi']:.{nd}f}]",
                     f"{int(prec * 100)}\\%" if prec else "--", str(nreq) if nreq else "--"])
        name = "".join(p.capitalize() for p in key.split("_"))
        m.add(f"base{name}", c["mean"], nd)
        m.add(f"base{name}Half", c["half"], nd)
    write_table("w5_ci", ["Measure", "Mean", "Half-width", "95\\% CI", "Target $\\pm$", "$n$ needed"],
                rows, f"Base case: {n} independent replications of one day (seeds {seed}..{seed + n - 1}).",
                "tab:ci", colspec="p{5.6cm}rrlrr")
    m.add("nReps", n, 0)
    m.add("consAll", "yes" if res["conservation_ok"] else "no")
    m.add("arrivalsMean", res["ci"]["arrivals"]["mean"], 0)
    m.add("arrivalsHalf", res["ci"]["arrivals"]["half"], 0)
    t = np.array(res["ts_t"])
    pk = res["ci"]["t_peak"]["mean"]
    m.add("tPeakClock", f"{int(pk // 60)}:{int(pk % 60):02d}")

    # hourly presence by location (mean over replications)
    rows = []
    for h in range(8, 18):
        sel = (t >= h * 60) & (t < (h + 1) * 60)
        vals = [np.mean(np.array(res["ts_mean"][k])[sel]) for k in ("present", "C", "L", "B", "F", "O")]
        rows.append([f"{h}:00--{h + 1}:00"] + vals)
    write_table("w5_hourly", ["Hour", "Present", "C", "L", "B", "F", "O"], rows,
                "Mean number of people per location, hour by hour (base case, mean of the replications).",
                "tab:hourly", nd=0)

    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    for k, lab in [("present", "present"), ("C", "classrooms"), ("L", "labs (students)"),
                   ("B", "library"), ("F", "cafeteria"), ("O", "outdoor")]:
        ax.plot(t / 60, res["ts_mean"][k], label=lab, lw=1.8 if k == "present" else 1.1)
        ax.fill_between(t / 60, res["ts_lo"][k], res["ts_hi"][k], alpha=0.15)
    ax.axhline(cfg["rooms"]["library_seats"], color="C3", ls=":", lw=1)
    ax.set(xlabel="hour", ylabel="people", title=f"People present by location (mean and 95% band, {n} days)")
    ax.legend(fontsize=7, ncol=3)
    savefig(fig, "w5_presence")
    # second stage: run the number of replications the pilot asked for
    n2 = int(min(1000, max(v for v in need.values() if v)))
    res2 = replicate(cfg, n2, seed + 10_000)
    rows = []
    for key, label, nd, prec in MEASURES:
        if not prec:
            continue
        c1, c2 = res["ci"][key], res2["ci"][key]
        rows.append([label, c1["mean"], c1["half"] / abs(c1["mean"]) * 100,
                     c2["mean"], c2["half"] / abs(c2["mean"]) * 100, f"{int(prec * 100)}"])
    write_table("w5_stage2", ["Measure", f"Mean ($n={n}$)", "Rel. half-width \\%",
                              f"Mean ($n={n2}$)", "Rel. half-width \\%", "Target \\%"], rows,
                f"Pilot ($n={n}$) vs. second stage with $n={n2}$ replications (new seeds).",
                "tab:stage2", colspec="p{5.2cm}rrrrr", nd=3)
    m.add("nStageTwo", n2, 0)
    m.add("cafWaitPeakStageTwo", res2["ci"]["caf_wait_peak"]["mean"], 3)
    m.add("cafWaitPeakStageTwoHalf", res2["ci"]["caf_wait_peak"]["half"], 3)
    m.add("prRejectStageTwo", res2["ci"]["pr_reject_prob"]["mean"], 4)
    m.add("prRejectStageTwoHalf", res2["ci"]["pr_reject_prob"]["half"], 4)
    save_json("w5_replications", {"stage2": {"n": n2, "ci": res2["ci"]},"ci": res["ci"], "needed": need, "ts_t": res["ts_t"],
                                  "ts_mean": res["ts_mean"], "ts_lo": res["ts_lo"], "ts_hi": res["ts_hi"],
                                  "scalars": res["scalars"]})
    m.save()
    for key, *_ in MEASURES:
        c = res["ci"][key]
        print(f"{key:22s} {c['mean']:10.4f} +- {c['half']:.4f}  n_req={need[key]}")


if __name__ == "__main__":
    main()
