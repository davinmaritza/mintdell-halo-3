"""HumanEval + MBPP pada satu model: generate, ekstrak kode, jalankan test.

Dipakai notebook Kaggle/Colab bersama fungsi ask() dari notebook baseline.
Tiap solusi dinilai dengan menjalankan kode + test di sandbox (timeout 10 dtk);
hasil pass@1 per benchmark dicetak dan disimpan sebagai JSON oleh notebook.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sandbox import run_python  # noqa: E402

FENCE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL)


def extract_code(text: str) -> str:
    blocks = FENCE.findall(text)
    return blocks[-1].strip() if blocks else text.strip()


def check_solution(code: str, tests: str, entry_point: str | None = None) -> bool:
    source = code + "\n" + tests
    if entry_point:
        source += f"\ncheck({entry_point})\n"
    return run_python(source, timeout=10.0).ok
def load_humaneval() -> list[dict]:
    from datasets import load_dataset

    errors = []
    for name in ("openai/openai_humaneval", "openai_humaneval"):
        try:
            return list(load_dataset(name, split="test"))
        except Exception as exc:  # nama legacy bisa tidak valid di datasets baru
            errors.append(f"{name}: {exc!r}")
    raise RuntimeError("HumanEval tidak bisa dimuat: " + "; ".join(errors))


def load_mbpp() -> list[dict]:
    from datasets import load_dataset

    seen: dict[int, dict] = {}
    for split in ("train", "test", "validation", "prompt"):
        for row in load_dataset("google-research-datasets/mbpp", split=split):
            seen[row["task_id"]] = row
    return [seen[k] for k in sorted(seen)]


def run_humaneval(ask_fn, limit: int | None = None) -> dict:
    tasks = load_humaneval()[:limit]
    results = []
    for i, task in enumerate(tasks, 1):
        prompt = (
            "Complete the following Python function. Reply with code only "
            f"in a python block.\n\n{task['prompt']}"
        )
        code = extract_code(ask_fn(prompt))
        ok = check_solution(code, task["test"], task["entry_point"])
        results.append({"task_id": task["task_id"], "passed": ok})
        if i % 20 == 0:
            print(f"humaneval {i}/{len(tasks)} lulus {sum(r['passed'] for r in results)}", flush=True)
    passed = sum(r["passed"] for r in results)
    return {"total": len(results), "passed": passed, "score": round(passed / max(len(results), 1), 4), "results": results}
def run_mbpp(ask_fn, limit: int | None = None) -> dict:
    tasks = load_mbpp()[:limit]
    results = []
    for i, task in enumerate(tasks, 1):
        tests = "\n".join(task["test_list"])
        prompt = (
            "Write Python code to solve this task. Reply with code only "
            f"in a python block.\nTask: {task['text']}\nIt must pass these tests:\n{tests}"
        )
        code = extract_code(ask_fn(prompt))
        ok = check_solution(code, tests)
        results.append({"task_id": task["task_id"], "passed": ok})
        if i % 50 == 0:
            print(f"mbpp {i}/{len(tasks)} lulus {sum(r['passed'] for r in results)}", flush=True)
    passed = sum(r["passed"] for r in results)
    return {"total": len(results), "passed": passed, "score": round(passed / max(len(results), 1), 4), "results": results}
def run_all(ask_fn, limit: int | None = None) -> dict:
    """Jalankan HumanEval lalu MBPP; kembalikan dict hasil keduanya."""
    ask512 = lambda p: ask_fn(p, max_new_tokens=512) if ask_fn.__code__.co_argcount > 1 else ask_fn(p)
    humaneval = run_humaneval(ask512, limit=limit)
    print(f"HumanEval pass@1: {humaneval['passed']}/{humaneval['total']} = {humaneval['score']}", flush=True)
    mbpp = run_mbpp(ask512, limit=limit)
    print(f"MBPP pass@1: {mbpp['passed']}/{mbpp['total']} = {mbpp['score']}", flush=True)
    return {"humaneval": humaneval, "mbpp": mbpp}