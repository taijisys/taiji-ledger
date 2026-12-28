import os, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}

def test_four_keys():
    r = subprocess.run(
        [sys.executable, str(ROOT / "taiji_ledger.py")],
        capture_output=True, text=True, encoding="utf-8", env=ENV)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    for k in ("5a4c3f5ef4bd5993", "c335c712a43dee6e",
              "e5a32f311a74bedc", "8bef99fb0aa53a0f"):
        assert k in out, f"钥匙缺失:{k}"
