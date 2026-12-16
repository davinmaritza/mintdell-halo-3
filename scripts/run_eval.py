"""Jalankan set eval pada satu model, cetak skor per domain.

Skema satu baris `data/eval/*.jsonl`:

    {"id": "code-001", "domain": "code", "prompt": "Buatkan ...",
     "checks": {"format_blocks": ["Ringkasan", "Rencana"],
                "must_include": ["fastapi"], "run_last_code": true},
     "rubric": "struktur, aksesibilitas, kode valid"}

`checks` kosong berarti tugas dinilai manual dan tidak masuk skor otomatis;
jumlah yang manual selalu dilaporkan.

    python scripts/run_eval.py --mock
    python scripts/run_eval.py --base-url http://127.0.0.1:8080/v1 --model halo-3
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from eval_harness import grade, summarize  # noqa: E402
from model_client import chat  # noqa: E402


def load_tasks(paths: list[Path]) -> list[dict]:
    tasks: list[dict] = []
    for path in paths:
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                try:
                    tasks.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise SystemExit(f"{path}:{line_no}: JSON rusak: {exc}") from exc
    return tasks


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--eval-dir", default=str(ROOT / "data" / "eval"))
    p.add_argument("--base-url", default="http://127.0.0.1:8080/v1")
    p.add_argument("--model", default="halo-3")
    p.add_argument("--system", default="")
    p.add_argument("--temperature", type=float, default=0.2)
    p.add_argument("--max-tokens", type=int, default=2048)
    p.add_argument("--seed", type=int, default=3407)
    p.add_argument("--timeout", type=float, default=10.0, help="timeout sandbox per snippet")
    p.add_argument("--mock", action="store_true", help="jawaban palsu, untuk menguji harness")
    p.add_argument("--limit", type=int, default=0, help="batasi jumlah tugas per berkas")
    p.add_argument("--out", default="", help="simpan hasil JSON ke berkas ini")
    return p.parse_args(argv)


def run(args: argparse.Namespace) -> tuple[list[dict], dict]:
    files = sorted(p for p in Path(args.eval_dir).glob("*.jsonl") if p.name != "eval_sample.jsonl")
    if not files:
        raise SystemExit(f"tidak ada berkas .jsonl di {args.eval_dir}")

    records: list[dict] = []
    for path in files:
        tasks = load_tasks([path])
        if args.limit:
            tasks = tasks[: args.limit]
        for task in tasks:
            answer = chat(
                args.base_url, args.model, task["prompt"],
                system=args.system, temperature=args.temperature,
                max_tokens=args.max_tokens, seed=args.seed, mock=args.mock,
            )
            verdict = grade(answer, task.get("checks"), timeout=args.timeout)
            records.append({
                "id": task["id"],
                "domain": task.get("domain", path.stem),
                "passed": verdict.passed,
                "manual": verdict.manual,
                "reasons": verdict.reasons,
                "answer_chars": len(answer),
            })
    return records, summarize(records)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    records, per_domain = run(args)

    print(f"{'domain':10} {'auto':>5} {'lulus':>6} {'skor':>6} {'manual':>7}")
    for domain in sorted(per_domain):
        b = per_domain[domain]
        score = "-" if b["score"] is None else f"{b['score']:.3f}"
        print(f"{domain:10} {b['auto']:>5} {b['passed']:>6} {score:>6} {b['manual']:>7}")

    total = len(records)
    auto = sum(1 for r in records if not r["manual"])
    passed = sum(1 for r in records if r["passed"])
    print(f"\ntotal {total} tugas, {auto} otomatis, {passed} lulus, {total - auto} manual")

    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "config": vars(args),
            "per_domain": per_domain,
            "records": records,
        }
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"disimpan: {out}")

    return 0 if auto and passed == auto else 1


if __name__ == "__main__":
    raise SystemExit(main())
