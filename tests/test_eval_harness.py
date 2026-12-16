"""EV-02 sampai EV-04: penilai format, determinisme, dan perbandingan adil."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import run_eval  # noqa: E402
from eval_harness import grade  # noqa: E402
from model_client import MOCK_ANSWER  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures"


def test_ev02_format_salah_terdeteksi():
    verdict = grade("ini jawaban tanpa blok apa pun", {"format_blocks": ["Rencana", "Kode"]})
    assert not verdict.passed
    assert len(verdict.reasons) == 2


def test_ev02_format_benar_lolos():
    checks = {"format_blocks": ["Ringkasan", "Rencana", "Kode"], "run_last_code": True}
    verdict = grade(MOCK_ANSWER, checks)
    assert verdict.passed, verdict.reasons


def test_ev02_kata_terlarang_terdeteksi():
    verdict = grade("maaf, saya tidak bisa membantu", {"must_not_include": ["tidak bisa"]})
    assert not verdict.passed


def test_ev03_dua_run_memberi_skor_sama():
    args = run_eval.parse_args(["--eval-dir", str(FIXTURE), "--mock"])
    first, _ = run_eval.run(args)
    second, _ = run_eval.run(args)
    assert [r["passed"] for r in first] == [r["passed"] for r in second]


def test_ev04_parameter_sama_untuk_dua_model(monkeypatch):
    seen: list[dict] = []

    def fake_chat(base_url, model, prompt, **kwargs):
        seen.append({"model": model, **kwargs})
        return MOCK_ANSWER

    monkeypatch.setattr(run_eval, "chat", fake_chat)
    for model in ("base-qwen", "halo-3"):
        args = run_eval.parse_args(["--eval-dir", str(FIXTURE), "--model", model])
        run_eval.run(args)

    base, tuned = seen[: len(seen) // 2], seen[len(seen) // 2 :]
    strip = [{k: v for k, v in row.items() if k != "model"} for row in seen]
    assert strip[: len(base)] == strip[len(base) :]
    assert {row["model"] for row in seen} == {"base-qwen", "halo-3"}
