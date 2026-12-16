"""Run every script in order and rebuild all figures, tables and numbers.
Usage:  python scripts/run_all.py            (everything, ~3 min)
        python scripts/run_all.py w3 w4      (only scripts whose name starts with w3 or w4)"""
import runpy
import sys
import time
from pathlib import Path

ORDER = [
    "w1_data", "w2_input_analysis", "w2_lambda", "w2_markov",
    "w3_queues", "w3_oplaws", "w3_petri",
    "w4_rng", "w4_variates", "w4_co2", "w4_verification",
    "w5_replications", "w5_welch", "w5_validation", "w5_scenarios", "w5_sensitivity",
    "w6_dashboard",
]

if __name__ == "__main__":
    here = Path(__file__).parent
    only = sys.argv[1:]
    for name in ORDER:
        if only and not any(name.startswith(o) for o in only):
            continue
        t = time.time()
        print(f"==> {name}")
        runpy.run_path(str(here / f"{name}.py"), run_name="__main__")
        print(f"    done in {time.time() - t:.1f}s")
