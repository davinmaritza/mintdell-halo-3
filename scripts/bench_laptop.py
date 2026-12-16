"""Benchmark laptop PF-01..PF-06 (docs/TDD_PLAN.md §7).

Jalankan melawan endpoint OpenAI-compatible yang menyajikan GGUF
(Ollama/vLLM/llama-server), contoh:
  python scripts/bench_laptop.py --model-file mintdell-halo-3-Q4_K_M.gguf \
      --base-url http://localhost:11434/v1 --model halo-3

Tanpa endpoint, --mock memverifikasi struktur laporan saja (angka mock
ditandai eksplisit, jangan dipakai untuk gate RL-5).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_client import chat  # noqa: E402

PROMPT_500 = ("Jelaskan langkah menginstal dependensi Python untuk proyek kecil. " * 12).strip()


def machine_info() -> dict:
    info = {
        "cpu": platform.processor() or platform.machine(),
        "cpu_count": os.cpu_count(),
        "os": f"{platform.system()} {platform.release()}",
        "ram_total_gb": None,
    }
    try:
        import psutil  # type: ignore

        info["ram_total_gb"] = round(psutil.virtual_memory().total / 1e9, 2)
    except ImportError:
        if platform.system() == "Windows":
            try:
                import ctypes

                class _MS(ctypes.Structure):
                    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

                ms = _MS()
                ms.dwLength = ctypes.sizeof(_MS)
                if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms)):
                    info["ram_total_gb"] = round(ms.ullTotalPhys / 1e9, 2)
            except Exception:
                pass
    return info


def peak_rss_gb() -> float | None:
    try:
        import psutil  # type: ignore

        return round(psutil.Process().memory_info().rss / 1e9, 3)
    except ImportError:
        return None


def approx_tokens(text: str) -> int:
    # Estimasi kasar saja untuk token/detik non-streaming; lapangan ini
    # diberi nama jelas supaya tidak dikira hitungan tokenizer sungguhan.
    return max(1, len(text) // 4)


def bench_one(base_url: str, model: str, prompt: str, mock: bool) -> dict:
    t0 = time.perf_counter()
    answer = chat(base_url, model, prompt, mock=mock, timeout=600.0)
    dt = time.perf_counter() - t0
    toks = approx_tokens(answer)
    return {
        "latency_s": round(dt, 3),
        "approx_tokens": toks,
        "approx_tok_per_s": round(toks / dt, 2) if dt > 0 else None,
        "answer_chars": len(answer),
        "peak_rss_gb_self": peak_rss_gb(),
        "mock": mock,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model-file", default="", help="path berkas GGUF yang diukur ukurannya")
    ap.add_argument("--base-url", default="http://localhost:11434/v1")
    ap.add_argument("--model", default="halo-3")
    ap.add_argument("--mock", action="store_true", help="tanpa endpoint; hanya uji struktur laporan")
    ap.add_argument("--stability-minutes", type=float, default=0.0,
                    help="PF-06: durasi loop percakapan dalam menit (0 = lewati)")
    ap.add_argument("--scores", default="",
                    help="PF-05: file JSON {fp16: skor, Q4_K_M: skor, Q3_K_M: skor} suite Code")
    ap.add_argument("--out", default="", help="tulis laporan JSON ke path ini (default stdout)")
    args = ap.parse_args()

    report: dict = {"machine": machine_info(), "mock": args.mock, "results": {}}
    if args.model_file:
        p = Path(args.model_file)
        report["model_file"] = {
            "path": str(p),
            "exists": p.is_file(),
            "size_gb": round(p.stat().st_size / 1e9, 3) if p.is_file() else None,
        }

    gen = bench_one(args.base_url, args.model, PROMPT_500, args.mock)
    report["results"]["PF-02_generate"] = gen
    report["results"]["PF-01_ttft"] = {
        "note": "endpoint non-streaming: TTFT sungguhan tidak terukur, latency penuh tercatat di PF-02",
        "latency_s": gen["latency_s"],
        "pass": None,  # PF-01 di TDD_PLAN adalah RAM puncak; diukur terpisah di PF-06/self-rss
    }
    report["results"]["PF-02"] = {
        "tok_per_s_approx": gen["approx_tok_per_s"],
        "threshold": 4.0,
        "pass": None if args.mock else (gen["approx_tok_per_s"] or 0) >= 4.0,
    }

    if args.scores:
        scores = json.loads(Path(args.scores).read_text(encoding="utf-8"))
        base = scores.get("fp16")
        report["results"]["PF-05"] = {
            "scores": scores,
            "drop_vs_fp16": {k: (round(base - v, 4) if base is not None and isinstance(v, (int, float)) else None)
                             for k, v in scores.items() if k != "fp16"},
            "pass": None,  # TDD_PLAN: penurunan cukup tercatat
        }

    if args.stability_minutes > 0:
        deadline = time.perf_counter() + args.stability_minutes * 60
        iters, crashes = 0, 0
        rss_samples = []
        while time.perf_counter() < deadline:
            try:
                bench_one(args.base_url, args.model, "Jawab singkat: berapa 6 dikali 7?", args.mock)
                iters += 1
                rss = peak_rss_gb()
                if rss is not None:
                    rss_samples.append(rss)
            except Exception as exc:  # PF-06 mencatat crash, bukan menyembunyikan
                crashes += 1
                print(f"iterasi gagal: {exc}", file=sys.stderr)
        report["results"]["PF-06"] = {
            "minutes": args.stability_minutes,
            "iterations": iters,
            "crashes": crashes,
            "rss_first_gb": rss_samples[0] if rss_samples else None,
            "rss_last_gb": rss_samples[-1] if rss_samples else None,
            "pass": crashes == 0 and iters > 0,
        }

    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print(f"laporan ditulis ke {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
