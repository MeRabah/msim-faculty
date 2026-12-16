from msim.config import list_scenarios, load_config


def test_defaults_load():
    cfg = load_config()
    assert cfg["day"]["start"] == 450 and cfg["day"]["end"] == 1080
    assert len(cfg["day"]["sessions"]) == 6


def test_scenarios_apply():
    assert "base" in list_scenarios()
    cfg = load_config("plus20")
    assert cfg["entrance"]["scale"] == 1.2
    assert cfg["cafeteria"]["counters"] == 3  # untouched keys stay
