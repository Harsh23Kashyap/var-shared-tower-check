import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import common  # noqa: E402
import run_extension  # noqa: E402


def test_block_ids_calendar_aligned():
    ids = common.block_ids(62, 45)
    assert ids[0] == 0 and ids[5] == 0 and ids[6] == 1
    assert len(np.unique(ids)) == 11


def test_bootstrap_constant_signal():
    v = np.full(40, 0.5)
    m, lo, hi, nb = common.cluster_bootstrap_mean(v, np.arange(40) // 4, 200, 1)
    assert m == lo == hi == pytest.approx(0.5) and nb == 10


def test_identity_closes_on_dev_slice():
    res = run_extension.analyse(rates=(5,), n_boot=50, seed=1)
    assert abs(res["per_rate"]["5"]["identity_residual"]) < 1e-9


def test_runner_refuses_without_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    with pytest.raises(SystemExit, match="no seal"):
        run_extension.check_seal()


def test_runner_refuses_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    monkeypatch.setattr(run_extension, "check_seal", lambda: None)
    (tmp_path / "results" / "extension").mkdir(parents=True)
    (tmp_path / "results" / "extension" / "primary.json").write_text("{}")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.main()
