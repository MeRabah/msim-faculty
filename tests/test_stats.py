import numpy as np

from msim import stats
from msim.output_analysis import ci, required_replications, welch
from msim.oplaws import operational


def test_exponential_fit_accepted_on_exponential_data():
    x = np.random.default_rng(1).exponential(2.0, 500)
    res = {r["law"]: r for r in stats.fit_and_test(x)}
    assert abs(res["exponential"]["params"]["mean"] - 2.0) < 0.25
    assert res["exponential"]["accept_ks"]
    assert not res["uniform"]["accept_ks"]


def test_chi2_df():
    x = np.random.default_rng(2).normal(5, 1, 200)
    p, d = stats.fit("normal", x)
    r = stats.chi2_test(x, d, 2, k=10)
    assert r["df"] == 7 and sum(r["obs"]) == 200


def test_ci_covers_mean():
    rng = np.random.default_rng(3)
    c = ci([1, 2, 3, 4, 5])
    assert abs(c["mean"] - 3) < 1e-12 and c["lo"] < 3 < c["hi"]


def test_required_replications_grows_with_precision():
    x = np.random.default_rng(4).normal(10, 2, 20)
    assert required_replications(x, rel_precision=0.01) > required_replications(x, rel_precision=0.05)


def test_welch_length():
    Y = np.ones((5, 100))
    assert np.allclose(welch(Y, 5), 1.0) and len(welch(Y, 5)) == 95


def test_operational_laws_hold():
    # deterministic toy record: 3 customers on one server
    arr, start, dep = [0, 1, 2], [0, 2, 4], [2, 4, 6]
    r = operational(arr, start, dep, T=6)
    assert abs(r["U"] - 1.0) < 1e-9 and abs(r["U_law"] - r["U"]) < 1e-9
    assert abs(r["L_little"] - r["L_meas"]) < 0.05
