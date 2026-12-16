"""Validasi dataset JSONL: DT-01 sampai DT-10 dari docs/TDD_PLAN.md.

    python scripts/validate_dataset.py data/processed/train.jsonl --eval data/eval

Keluar dengan kode 1 kalau ada pelanggaran.
"""

from __future__ import annotations

import collections
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TARGET_RATIO = {"code": 0.35, "chat": 0.20, "analyst": 0.15, "design": 0.15, "science": 0.15}
RATIO_TOLERANCE = 0.03
REQUIRED = {"id", "domain", "messages", "source", "license", "verified"}
PERMISSIVE = {"own", "apache-2.0", "mit", "cc-by-4.0", "cc0-1.0", "bsd-3-clause", "bsd-2-clause"}
UNCERTAIN = ("tidak yakin", "tidak tahu", "tidak ada", "cek dokumentasi", "not sure")
SECRETS = {
    "aws key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "hf token": re.compile(r"hf_[A-Za-z0-9]{30,}"),
    "github token": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    "google api key": re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]{2,}"),
}


@dataclass(frozen=True)
class Issue:
    check: str
    detail: str

    def __str__(self) -> str:
        return f"{self.check}: {self.detail}"


def load_rows(path: Path) -> list[dict]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{line_no}: JSON rusak: {exc}") from exc
    return rows


def prompt_of(row: dict) -> str:
    messages = row.get("messages") or []
    return next((m["content"] for m in messages if m.get("role") == "user"), "")


def answer_of(row: dict) -> str:
    messages = row.get("messages") or []
    return next((m["content"] for m in reversed(messages) if m.get("role") == "assistant"), "")


def check_schema(rows: list[dict]) -> list[Issue]:
    issues = []
    for row in rows:
        missing = REQUIRED - row.keys()
        if missing:
            issues.append(Issue("DT-01", f"{row.get('id', '?')} kurang {sorted(missing)}"))
    return issues


def check_message_order(rows: list[dict]) -> list[Issue]:
    issues = []
    for row in rows:
        messages = row.get("messages") or []
        roles = [m.get("role") for m in messages]
        if not messages or roles[-1] != "assistant" or "user" not in roles:
            issues.append(Issue("DT-02", f"{row.get('id', '?')} urutan pesan salah"))
    return issues


def check_ratio(rows: list[dict]) -> list[Issue]:
    counts = collections.Counter(row.get("domain") for row in rows)
    total = len(rows) or 1
    issues = []
    for domain, target in TARGET_RATIO.items():
        share = counts[domain] / total
        if abs(share - target) > RATIO_TOLERANCE:
            issues.append(Issue("DT-03", f"{domain} {share:.3f}, target {target:.2f}"))
    return issues


def check_duplicates(rows: list[dict]) -> list[Issue]:
    seen = collections.Counter(" ".join(prompt_of(r).split()).lower() for r in rows)
    return [Issue("DT-04", f"prompt kembar {n}x: {p[:60]}") for p, n in seen.items() if n > 1]


def check_licenses(rows: list[dict]) -> list[Issue]:
    return [
        Issue("DT-05", f"{row.get('id', '?')} lisensi {row.get('license')!r}")
        for row in rows
        if str(row.get("license", "")).lower() not in PERMISSIVE
    ]


def check_verified_code(rows: list[dict]) -> list[Issue]:
    return [
        Issue("DT-06", f"{row.get('id', '?')} kode belum diverifikasi")
        for row in rows
        if row.get("domain") in {"code", "analyst"}
        and "```" in answer_of(row)
        and row.get("verified") is not True
    ]


def check_secrets(rows: list[dict]) -> list[Issue]:
    issues = []
    for row in rows:
        blob = json.dumps(row, ensure_ascii=False)
        issues += [
            Issue("DT-07", f"{row.get('id', '?')} memuat {name}")
            for name, pattern in SECRETS.items()
            if pattern.search(blob)
        ]
    return issues


def check_eval_leakage(rows: list[dict], eval_prompts: set[str]) -> list[Issue]:
    return [
        Issue("DT-08", f"bocor ke eval: {row.get('id', '?')}")
        for row in rows
        if " ".join(prompt_of(row).split()).lower() in eval_prompts
    ]


def check_uncertain_share(rows: list[dict]) -> list[Issue]:
    by_domain: dict[str, list[dict]] = collections.defaultdict(list)
    for row in rows:
        by_domain[row.get("domain")].append(row)
    issues = []
    for domain, items in by_domain.items():
        hits = sum(1 for r in items if any(m in answer_of(r).lower() for m in UNCERTAIN))
        if hits / len(items) < 0.05:
            issues.append(Issue("DT-09", f"{domain} {hits}/{len(items)} contoh tidak yakin"))
    return issues


def check_length(rows: list[dict], max_chars: int) -> list[Issue]:
    return [
        Issue("DT-10", f"{row.get('id', '?')} {len(json.dumps(row))} karakter, batas {max_chars}")
        for row in rows
        if len(json.dumps(row)) > max_chars
    ]


def eval_prompts_from(folder: Path) -> set[str]:
    prompts: set[str] = set()
    if folder.is_dir():
        for path in folder.glob("*.jsonl"):
            for row in load_rows(path):
                prompts.add(" ".join(row.get("prompt", "").split()).lower())
    return prompts


def validate(path: Path, eval_dir: Path, max_chars: int = 24_000) -> list[Issue]:
    rows = load_rows(path)
    issues = (
        check_schema(rows)
        + check_message_order(rows)
        + check_ratio(rows)
        + check_duplicates(rows)
        + check_licenses(rows)
        + check_verified_code(rows)
        + check_secrets(rows)
        + check_eval_leakage(rows, eval_prompts_from(eval_dir))
        + check_uncertain_share(rows)
        + check_length(rows, max_chars)
    )
    return issues


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        raise SystemExit("pemakaian: validate_dataset.py <train.jsonl> [--eval DIR] [--max-chars N]")

    path = Path(argv[0])
    eval_dir = Path(argv[argv.index("--eval") + 1]) if "--eval" in argv else Path("data/eval")
    max_chars = int(argv[argv.index("--max-chars") + 1]) if "--max-chars" in argv else 24_000

    issues = validate(path, eval_dir, max_chars)
    rows = load_rows(path)
    print(f"{len(rows)} baris, {len(issues)} pelanggaran")
    for issue in issues[:50]:
        print(f"  {issue}")
    if len(issues) > 50:
        print(f"  ... {len(issues) - 50} lainnya")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
