"""Replication runner (Week 5). Seeds are fixed: replication r of every
scenario uses seed base_seed + r (common random numbers between scenarios)."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .output_analysis import ci
from .sim.faculty import run_day

SCALARS = ["arrivals", "peak_present", "t_peak", "lib_rejects", "lib_full_frac", "seat_occ_mean",
           "seat_occ_max", "caf_wait_mean", "caf_wait_peak", "caf_pwait_peak", "caf_wait_p95_peak",
           "caf_q_max", "pr_reject_prob", "pr_W", "pr_wait_mean", "lab_block_prob",
           "lab_block_session_prob", "lab_trunc_frac", "lab_util_mean", "lab_util_max",
           "sessions_moved", "sessions_cancelled"]


def _one(args):
    cfg, seed, rng = args
    r = run_day(cfg, seed=seed, rng=rng)
    return r


def replicate(cfg: dict, n: int, base_seed: int, rng: str = "numpy", keep_ts: bool = False,
              workers: int = 2) -> dict:
    jobs = [(cfg, base_seed + r, rng) for r in range(n)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        runs = list(ex.map(_one, jobs))
    out = {"n": n, "scalars": {k: [float(r[k]) for r in runs] for k in SCALARS},
           "conservation_ok": all(r["conservation_ok"] for r in runs)}
    out["ci"] = {k: ci(v) for k, v in out["scalars"].items()}
    if keep_ts:
        keys = [k for k in runs[0]["ts"] if k != "t"]
        L = min(len(r["ts"]["t"]) for r in runs)
        out["ts_t"] = runs[0]["ts"]["t"][:L]
        out["ts_mean"] = {k: np.mean([r["ts"][k][:L] for r in runs], axis=0).tolist() for k in keys}
        out["ts_lo"] = {k: np.percentile([r["ts"][k][:L] for r in runs], 2.5, axis=0).tolist() for k in keys}
        out["ts_hi"] = {k: np.percentile([r["ts"][k][:L] for r in runs], 97.5, axis=0).tolist() for k in keys}
    return out
