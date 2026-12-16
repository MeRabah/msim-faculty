"""Load the base configuration and apply scenario overrides."""
from __future__ import annotations

import copy
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"


def _deep_update(base: dict, upd: dict) -> dict:
    for key, val in upd.items():
        if isinstance(val, dict) and isinstance(base.get(key), dict):
            _deep_update(base[key], val)
        else:
            base[key] = val
    return base


def load_config(scenario: str | None = None, overrides: dict | None = None) -> dict:
    """Return the defaults, optionally updated by a scenario file and/or a dict."""
    with open(CONFIG_DIR / "defaults.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if scenario:
        with open(CONFIG_DIR / "scenarios" / f"{scenario}.yaml", encoding="utf-8") as f:
            scen = yaml.safe_load(f)
        _deep_update(cfg, copy.deepcopy(scen.get("overrides", {})))
        cfg["scenario_name"] = scen.get("name", scenario)
    else:
        cfg["scenario_name"] = "Base case"
    if overrides:
        _deep_update(cfg, copy.deepcopy(overrides))
    return cfg


def list_scenarios() -> list[str]:
    return sorted(p.stem for p in (CONFIG_DIR / "scenarios").glob("*.yaml"))
