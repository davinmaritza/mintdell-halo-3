"""Menjalankan potongan kode Python untuk menilai jawaban model.

Batasnya jelas: ini proses terpisah dengan timeout, bukan sandbox keamanan.
Kode yang dijalankan berasal dari dataset sendiri dan set eval sendiri, bukan
dari pengguna luar. Jangan pakai modul ini untuk mengeksekusi kode orang lain
tanpa container.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

DEFAULT_TIMEOUT = 10.0


@dataclass(frozen=True)
class RunResult:
    ok: bool
    stdout: str
    stderr: str
    timed_out: bool = False

    def __bool__(self) -> bool:
        return self.ok


def run_python(source: str, timeout: float = DEFAULT_TIMEOUT) -> RunResult:
    """Jalankan source sebagai skrip terpisah, kembalikan hasilnya."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snippet.py"
        path.write_text(source, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(path)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tmp,
            )
        except subprocess.TimeoutExpired:
            return RunResult(False, "", f"timeout setelah {timeout:g} detik", timed_out=True)

    return RunResult(
        ok=proc.returncode == 0,
        stdout=proc.stdout,
        stderr=proc.stderr,
    )


if __name__ == "__main__":
    for snippet in ("print('ok')", "raise SystemExit(1)", "while True: pass"):
        timeout = 1.0 if "True" in snippet else DEFAULT_TIMEOUT
        result = run_python(snippet, timeout=timeout)
        print(f"{snippet[:24]!r:28} ok={result.ok} timeout={result.timed_out}")
