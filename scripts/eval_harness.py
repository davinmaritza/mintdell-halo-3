"""Penilai jawaban model: cek format, kata kunci, dan menjalankan kode."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from sandbox import run_python

CODE_FENCE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL)


def last_python_block(text: str) -> str | None:
    blocks = CODE_FENCE.findall(text)
    return blocks[-1] if blocks else None


def heading_present(text: str, name: str) -> bool:
    pattern = rf"^#{{1,3}}\s*{re.escape(name)}"
    return re.search(pattern, text, re.MULTILINE | re.IGNORECASE) is not None


@dataclass
class Verdict:
    passed: bool
    reasons: list[str] = field(default_factory=list)
    manual: bool = False


def grade(answer: str, checks: dict | None, timeout: float = 10.0) -> Verdict:
    """Nilai satu jawaban. `checks` kosong berarti tugas dinilai manual."""
    if not checks:
        return Verdict(False, ["dinilai manual"], manual=True)

    reasons: list[str] = []

    for name in checks.get("format_blocks", []):
        if not heading_present(answer, name):
            reasons.append(f"blok '{name}' tidak ada")

    lowered = answer.lower()
    for needle in checks.get("must_include", []):
        if needle.lower() not in lowered:
            reasons.append(f"tidak memuat '{needle}'")
    for needle in checks.get("must_not_include", []):
        if needle.lower() in lowered:
            reasons.append(f"memuat larangan '{needle}'")

    if checks.get("run_last_code"):
        code = last_python_block(answer)
        if code is None:
            reasons.append("tidak ada blok kode python")
        else:
            result = run_python(code, timeout=timeout)
            if not result.ok:
                detail = "timeout" if result.timed_out else result.stderr.strip().splitlines()[-1:]
                reasons.append(f"kode gagal: {detail}")

    return Verdict(not reasons, reasons)


def summarize(records: list[dict]) -> dict:
    """Hitung skor per domain; tugas manual dilaporkan terpisah."""
    per_domain: dict[str, dict[str, int]] = {}
    for rec in records:
        bucket = per_domain.setdefault(rec["domain"], {"auto": 0, "passed": 0, "manual": 0})
        if rec["manual"]:
            bucket["manual"] += 1
            continue
        bucket["auto"] += 1
        bucket["passed"] += int(rec["passed"])

    for bucket in per_domain.values():
        bucket["score"] = round(bucket["passed"] / bucket["auto"], 3) if bucket["auto"] else None
    return per_domain
