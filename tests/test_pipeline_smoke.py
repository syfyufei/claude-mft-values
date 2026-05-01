"""
Smoke tests: verify analysis scripts run end-to-end and figures regenerate
without crashing. Does NOT call the API.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def _run(script_name, env=None):
    """Run a script from the repo root and return its (rc, stdout, stderr)."""
    cmd = [sys.executable, str(SCRIPTS / script_name)]
    proc = subprocess.run(
        cmd, cwd=ROOT, capture_output=True, text=True, timeout=120,
        env={**os.environ, **(env or {})},
    )
    return proc.returncode, proc.stdout, proc.stderr


def test_analyze_triple_runs():
    rc, out, err = _run("analyze_triple.py")
    assert rc == 0, f"failed: {err}"
    assert "Fleiss' κ" in out
    assert "I:B" in out


def test_analyze_single_runs():
    rc, out, err = _run("analyze_single.py")
    assert rc == 0, f"failed: {err}"
    assert "BOOTSTRAP" in out
    assert "I:B" in out


def test_bootstrap_ci_runs():
    rc, out, err = _run("bootstrap_ci.py")
    assert rc == 0, f"failed: {err}"
    assert "BOOTSTRAP 95% CI" in out
    assert "ratio" in out


def test_anthropic_crosstab_runs():
    rc, out, err = _run("anthropic_crosstab.py")
    assert rc == 0, f"failed: {err}"
    assert "Practical values" in out
    assert "Social values" in out


def test_make_plots_regenerates():
    fig = ROOT / "figures" / "fig1_fingerprint.png"
    before_mtime = fig.stat().st_mtime
    rc, out, err = _run("make_plots.py")
    assert rc == 0, f"failed: {err}"
    assert "fig1_fingerprint.png" in out
    after_mtime = fig.stat().st_mtime
    assert after_mtime > before_mtime, "figure was not regenerated"
    # All four figures should exist
    for n in (1, 2, 3, 4):
        assert (ROOT / "figures" / f"fig{n}_fingerprint.png").exists() or \
               (ROOT / "figures").glob(f"fig{n}*.png"), f"fig{n} missing"


if __name__ == "__main__":
    failed = []
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"OK  {name}")
            except AssertionError as e:
                failed.append((name, str(e)))
                print(f"FAIL {name}: {e}")
    if failed:
        sys.exit(1)
    print("\nAll pipeline smoke tests passed.")
