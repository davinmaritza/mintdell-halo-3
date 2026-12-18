"""PF-05 di VM: skor suite Code per quantize (Q4_K_M/Q3_K_M vs fp16).

Satu model per invokasi, progres per tugas dicetak + records disimpan
inkremental ke <out>.partial.json supaya bisa dipantau/dipulihkan.
Config generation sengaja sama dengan eval fp16 run-002 di Kaggle
(temp 0.2, top_p 0.9 + repetition_penalty 1.05 dari Modelfile,
max_new_tokens 1024, seed 3407) agar sebanding.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from eval_harness import grade, summarize  # noqa: E402
from model_client import chat  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True)
    ap.add_argument("--eval-file", default="/root/pf05/eval/eval_code.jsonl")
    ap.add_argument("--base-url", default="http://127.0.0.1:11434/v1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    tasks = [json.loads(l) for l in Path(args.eval_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.limit:
        tasks = tasks[: args.limit]

    records: list[dict] = []
    t_start = time.time()
    for i, task in enumerate(tasks, 1):
        t0 = time.time()
        try:
            answer = chat(args.base_url, args.model, task["prompt"],
                          temperature=0.2, max_tokens=1024, seed=3407, timeout=900.0)
            verdict = grade(answer, task.get("checks"), timeout=10.0)
            rec = {"id": task["id"], "domain": task.get("domain", "code"),
                   "passed": verdict.passed, "manual": verdict.manual,
                   "reasons": verdict.reasons, "answer_chars": len(answer)}
        except Exception as exc:  # dicatat sebagai gagal, bukan berhenti diam-diam
            rec = {"id": task["id"], "domain": task.get("domain", "code"),
                   "passed": False, "manual": False, "reasons": [f"chat gagal: {exc}"],
                   "answer_chars": 0}
        records.append(rec)
        Path(args.out + ".partial.json").write_text(
            json.dumps({"model": args.model, "records": records}, indent=2, ensure_ascii=False),
            encoding="utf-8")
        print(f"[{i}/{len(tasks)}] {rec['id']} {'PASS' if rec['passed'] else 'FAIL'} "
              f"{time.time() - t0:.1f}s elapsed={time.time() - t_start:.0f}s "
              f"lulus={sum(r['passed'] for r in records)}", flush=True)

    payload = {"config": {"model": args.model, "base_url": args.base_url,
                          "temperature": 0.2, "seed": 3407, "max_tokens": 1024,
                          "eval_file": args.eval_file, "limit": args.limit or None},
               "per_domain": summarize(records), "records": records,
               "elapsed_s": round(time.time() - t_start, 1)}
    Path(args.out).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload["per_domain"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
