"""Week 3 - operational laws on the observed cafeteria data (owner: A).
Utilisation law U = X S and Little's law L = X W, compared with M/M/c."""
import numpy as np

from msim.analytic.queues import mmc
from msim.config import load_config
from msim.data import load, to_minutes
from msim.oplaws import operational
from msim.reporting import Macros, save_json, write_table


def main():
    cfg = load_config()
    rows, src = load("cafeteria_service")
    arr = np.array([to_minutes(r["arrival_time"]) for r in rows])
    st = np.array([to_minutes(r["service_start"]) for r in rows])
    dep = np.array([to_minutes(r["service_end"]) for r in rows])
    T = float(dep.max() - arr.min())
    c = cfg["cafeteria"]["counters"]
    op = operational(arr, st, dep, T, servers=c)
    th = mmc(op["lambda"], 1 / op["S"], c)          # M/M/c with the observed rates
    th_def = mmc(cfg["cafeteria"]["peak_rate"], 1 / cfg["cafeteria"]["service_mean"], c)
    m = Macros("w3_oplaws")
    m.add("opSource", src)
    for k in ("A", "C", "T", "lambda", "X", "S", "U", "U_law", "W", "Wq", "L_meas", "L_little"):
        m.add("op" + "".join(p.capitalize() for p in k.replace("_", " ").split()), op[k], 3)
    rows_t = [
        ["Arrival rate $\\lambda$ (/min)", op["lambda"], th["lam"], th_def["lam"]],
        ["Throughput $X$ (/min)", op["X"], th["lam"], th_def["lam"]],
        ["Mean service $S$ (min)", op["S"], 1 / th["mu"], 1 / th_def["mu"]],
        ["Utilisation per counter $U$", op["U"], th["rho"], th_def["rho"]],
        ["$U = XS/c$ (utilisation law)", op["U_law"], th["rho"], th_def["rho"]],
        ["Mean wait $W_q$ (min)", op["Wq"], th["Wq"], th_def["Wq"]],
        ["Response time $W$ (min)", op["W"], th["W"], th_def["W"]],
        ["$L$ measured (time average)", op["L_meas"], th["L"], th_def["L"]],
        ["$L = XW$ (Little)", op["L_little"], th["L"], th_def["L"]],
    ]
    write_table("w3_oplaws", ["Measure", f"Observed ({src})", "M/M/3, observed rates",
                              "M/M/3, default rates"], rows_t,
                f"Operational laws on the cafeteria observation ({op['A']} customers, "
                f"$T={T:.1f}$ min) and comparison with the M/M/$c$ model.",
                "tab:oplaws", colspec="lrrr")
    save_json("w3_oplaws", {"source": src, "observed": op, "mmc_observed": th, "mmc_default": th_def})
    m.save()
    print(src, {k: round(v, 3) for k, v in op.items() if isinstance(v, float)})


if __name__ == "__main__":
    main()
