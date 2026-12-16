"""Week 1 - data collection support (owner: A).

1. Creates empty measurement templates in data/measured/ (never overwrites).
2. Generates a SYNTHETIC placeholder sample in data/synthetic/ from the
   default table, so that the Week 2-3 analysis runs before the real
   measurements are typed in. The report flags every result computed on
   the placeholder."""
import numpy as np

from msim.config import load_config
from msim.data import MEASURED, SYNTHETIC, TEMPLATES, hhmmss, write_rows
from msim.reporting import Macros, write_table

SEED = 101


def make_templates():
    for name, header in TEMPLATES.items():
        p = MEASURED / f"{name}.csv"
        if not p.exists():
            write_rows(p, header, [])


def make_synthetic(cfg):
    rng = np.random.default_rng(SEED)
    # entrance timestamps 8:00-9:00, rate 3/min (default table)
    t, rows = 480.0, []
    while True:
        t += rng.exponential(1 / 3)
        if t >= 540:
            break
        rows.append(["2026-12-20", "synthetic", "main", hhmmss(t)])
    write_rows(SYNTHETIC / "entrance_timestamps.csv", TEMPLATES["entrance_timestamps"], rows)

    # 5-min counts 7:30-8:30 (rates 15 then 3)
    rows = []
    for k in range(12):
        start = 450 + 5 * k
        lam = 15 if start < 480 else 3
        rows.append(["2026-12-20", "synthetic", "main", hhmmss(start)[:5], int(rng.poisson(5 * lam))])
    write_rows(SYNTHETIC / "entrance_counts_5min.csv", TEMPLATES["entrance_counts_5min"], rows)

    # cafeteria: 3 counters, noon, 60 customers (FCFS, exponential services)
    c = cfg["cafeteria"]
    free = [720.0] * c["counters"]
    t, rows = 720.0, []
    for i in range(60):
        t += rng.exponential(1 / c["peak_rate"])
        k = int(np.argmin(free))
        s = max(t, free[k])
        e = s + rng.exponential(c["service_mean"])
        free[k] = e
        rows.append(["2026-12-20", "synthetic", i + 1, hhmmss(t), hhmmss(s), hhmmss(e)])
    write_rows(SYNTHETIC / "cafeteria_service.csv", TEMPLATES["cafeteria_service"], rows)

    # library every 15 min, 8:00-17:00
    rows = []
    for k in range(37):
        tt = 480 + 15 * k
        occ = int(min(80, rng.binomial(80, 0.55 + 0.35 * np.exp(-((tt - 660) / 120) ** 2))))
        rows.append(["2026-12-20", "synthetic", hhmmss(tt)[:5], occ, 80])
    write_rows(SYNTHETIC / "library_occupancy.csv", TEMPLATES["library_occupancy"], rows)

    rows = []
    for k in range(37):
        tt = 480 + 15 * k
        rows.append(["2026-12-20", "synthetic", 1, hhmmss(tt)[:5], int(rng.integers(10, 31)), 30])
    write_rows(SYNTHETIC / "lab_occupancy.csv", TEMPLATES["lab_occupancy"], rows)


def data_sources_table(cfg):
    rows = [
        ["Population", "1\\,200 students, 80 teachers", "default"],
        ["Rooms", "4 amphis (200), 12 classrooms (40), 3 labs (30 PCs), library (80)", "default"],
        ["Entrance $\\lambda(t)$", "15, 3, 4, 3, 5, 1 /min (6 periods)", "default; check vs. counts"],
        ["Stay duration", "$\\mathcal N(300, 90)$ min, $\\ge 60$", "default"],
        ["Movements", "5-state Markov chain, step 30 min", "default matrix"],
        ["Cafeteria", "3 counters, 2/min (11:30--13:30), 0.3/min, Exp(1.2)", "default; check vs. timing"],
        ["Printer", "1 server, 0.4/min, Exp(2), $K=10$", "default"],
        ["Free-access labs", "0.5/min, Exp(45) min", "default"],
        ["Lab timetable", "3 sessions per lab and per day", "assumed"],
        ["Rooms reserved / slot", "amphis 3,3,2,1,2,1; classrooms 10,11,9,6,8,4", "assumed"],
        ["Air quality", "$V=200$, $G=0.018$, 420 ppm, $Q\\in[100,1500]$", "default"],
        ["SPN rates", "see Table~\\ref{tab:spn}", "assumed"],
    ]
    write_table("w1_sources", ["Element", "Value used", "Source"], rows,
                "Input values and their source (measured / default table / assumed).",
                "tab:sources", colspec="p{3.2cm}p{7.3cm}p{3.6cm}")


if __name__ == "__main__":
    cfg = load_config()
    make_templates()
    make_synthetic(cfg)
    data_sources_table(cfg)
    m = Macros("w1_data")
    lam_total = sum(r * (b - a) for r, a, b in zip(cfg["entrance"]["rates"], cfg["entrance"]["breaks"],
                                                    cfg["entrance"]["breaks"][1:]))
    m.add("entranceTotal", lam_total)
    m.add("populationTotal", cfg["population"]["students"] + cfg["population"]["teachers"])
    m.save()
    print("templates in data/measured, placeholder data in data/synthetic")
