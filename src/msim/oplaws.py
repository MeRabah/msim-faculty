"""Operational laws (Week 3, Chapter 5), applied to observation records.

An observation record of one service is a list of customers with
(arrival, service_start, departure) times over an observation period T."""
from __future__ import annotations

import numpy as np


def operational(arr, start, dep, T: float, servers: int = 1) -> dict:
    arr, start, dep = (np.asarray(v, dtype=float) for v in (arr, start, dep))
    A = arr.size                       # arrivals
    Cn = int(np.sum(dep <= arr.min() + T)) if A else 0  # completions
    t0 = arr.min()
    done = dep <= t0 + T
    B = float(np.sum(np.minimum(dep[done], t0 + T) - start[done]))  # busy time (all servers)
    lam = A / T
    X = Cn / T                          # throughput
    S = B / max(Cn, 1)                  # mean service time per completion
    U = B / (servers * T)               # utilisation per server
    W = float(np.mean(dep[done] - arr[done]))
    Wq = float(np.mean(start[done] - arr[done]))
    # time-average number in system from the records (direct measurement)
    grid = np.linspace(t0, t0 + T, 2001)
    N = np.array([np.sum((arr <= g) & (dep > g)) for g in grid])
    L_meas = float(N.mean())
    return {"A": A, "C": Cn, "T": T, "lambda": lam, "X": X, "S": S, "B": B,
            "U": U, "U_law": X * S / servers,     # utilisation law U = X S
            "W": W, "Wq": Wq, "L_meas": L_meas, "L_little": X * W}  # Little's law
