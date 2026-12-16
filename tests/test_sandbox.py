"""EV-01: sandbox menilai kode benar, kode salah, dan kode yang menggantung."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from sandbox import run_python  # noqa: E402


def test_kode_benar_lulus():
    result = run_python("print(2 + 2)")
    assert result.ok
    assert result.stdout.strip() == "4"


def test_kode_salah_gagal():
    result = run_python("raise ValueError('rusak')")
    assert not result.ok
    assert "ValueError" in result.stderr


def test_kode_menggantung_kena_timeout():
    result = run_python("while True:\n    pass", timeout=1.0)
    assert not result.ok
    assert result.timed_out
