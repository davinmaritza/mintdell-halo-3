"""Bangun train.jsonl dari data/raw/*.jsonl.

Kode di tiap contoh wajib lulus eksekusi (blok python terakhir dijalankan
di sandbox); yang gagal, bocor ke set eval, duplikat, atau memuat rahasia
dibuang dan dilaporkan. Id ditulis ulang berurutan per domain.

    python scripts/build_dataset.py
    python scripts/build_dataset.py --timeout 5
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from sandbox import run_python  # noqa: E402
from validate_dataset import SECRETS, eval_prompts_from, load_rows, prompt_of  # noqa: E402

PY_FENCE = re.compile(r"```(?:python|py)\s*\n(.*?)```", re.DOTALL)
ANY_FENCE = re.compile(r"```(?:python|py|sql|html|css|json)?\s*\n(.*?)```", re.DOTALL)
def norm(text: str) -> str:
    return " ".join(text.split()).lower()


def answer_of(row: dict) -> str:
    msgs = row.get("messages") or []
    return next((m["content"] for m in reversed(msgs) if m.get("role") == "assistant"), "")


def verify(row: dict, timeout: float) -> tuple[bool, str]:
    """(lolos, alasan). Blok python terakhir wajib jalan tanpa error."""
    answer = answer_of(row)
    blocks = PY_FENCE.findall(answer)
    if blocks:
        result = run_python(blocks[-1], timeout=timeout)
        if not result.ok:
            detail = "timeout" if result.timed_out else result.stderr.strip().splitlines()[-1:]
            return False, f"kode gagal: {detail}"
        return True, "python lolos"
    if ANY_FENCE.search(answer) and row.get("domain") in {"code", "analyst"}:
        return False, "ada fence tanpa blok python yang bisa diverifikasi"
    return True, "tanpa kode"
def build(rows, eval_prompts, timeout):
    kept, dropped = [], []
    seen: set[str] = set()
    counters: Counter = Counter()
    for row in rows:
        prompt_key = norm(prompt_of(row))
        reason = ""
        if not prompt_key:
            reason = "prompt kosong"
        elif prompt_key in seen:
            reason = "prompt duplikat"
        elif prompt_key in eval_prompts:
            reason = "bocor ke set eval"
        elif any(p.search(json.dumps(row)) for p in SECRETS.values()):
            reason = "memuat rahasia"
        if not reason:
            ok, why = verify(row, timeout)
            if not ok:
                reason = why
        if reason:
            dropped.append((row.get("domain", "?"), reason))
            continue
        seen.add(prompt_key)
        domain = row.get("domain", "code")
        counters[domain] += 1
        new = dict(row)
        new["id"] = f"{domain}-{counters[domain]:06d}"
        new["verified"] = True
        kept.append(new)
    return kept, dropped
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--out", default=str(ROOT / "data" / "processed" / "train.jsonl"))
    ap.add_argument("--eval-dir", default=str(ROOT / "data" / "eval"))
    ap.add_argument("--timeout", type=float, default=10.0, help="timeout sandbox per blok")
    args = ap.parse_args()

    raw_files = sorted(Path(args.raw).glob("*.jsonl"))
    if not raw_files:
        raise SystemExit(f"tidak ada berkas .jsonl di {args.raw}")
    rows = [r for f in raw_files for r in load_rows(f)]
    kept, dropped = build(rows, eval_prompts_from(Path(args.eval_dir)), args.timeout)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        for row in kept:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    per_domain = Counter(r["domain"] for r in kept)
    print(f"sumber {len(rows)} baris dari {len(raw_files)} berkas")
    print(f"lolos {len(kept)} -> {out}")
    print("per domain:", dict(sorted(per_domain.items())))
    print(f"dibuang {len(dropped)}:", dict(Counter(why for _, why in dropped)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
