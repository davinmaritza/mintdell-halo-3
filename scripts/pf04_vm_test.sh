#!/usr/bin/env bash
# PF-04 di VM Halo-3: Q3_K_M konteks 2048 dibatasi RAM 8 GiB, swap 0.
# Jalankan sebagai root di VM. Prasyarat: /root/halo3-run002-q3_k_m.gguf ada.
set -u

GGUF="${1:-/root/halo3-run002-q3_k_m.gguf}"
OUT="${2:-/root/pf04-result.json}"
PORT=11534
MODELS=/root/pf04-models
CG=/sys/fs/cgroup/pf04
LIMIT_BYTES=8589934592

[ -f "$GGUF" ] || { echo "GGUF tidak ditemukan: $GGUF" >&2; exit 2; }
[ -d /sys/fs/cgroup ] && [ -w /sys/fs/cgroup/cgroup.procs ] || { echo "cgroup v2 tidak bisa ditulis" >&2; exit 2; }

mkdir -p "$MODELS" "$CG"
echo "$LIMIT_BYTES" > "$CG/memory.max"
echo 0 > "$CG/memory.swap.max"

cleanup() {
  [ -n "${SERVER_PID:-}" ] && kill -- "-$SERVER_PID" 2>/dev/null
  sleep 2
  kill -9 -- "-$SERVER_PID" 2>/dev/null
  return 0
}
trap cleanup EXIT

export OLLAMA_HOST="127.0.0.1:$PORT"
export OLLAMA_MODELS="$MODELS"
setsid ollama serve > /tmp/pf04-ollama.log 2>&1 &
SERVER_PID=$!
echo "$SERVER_PID" > "$CG/cgroup.procs"

for i in $(seq 1 30); do
  curl -fs "http://127.0.0.1:$PORT/api/tags" >/dev/null 2>&1 && break
  sleep 1
done

cat > /tmp/pf04-Modelfile <<EOF
FROM $GGUF

PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.05
PARAMETER num_ctx 2048

SYSTEM """Kamu Halo 3. Untuk tugas build, rencanakan dulu, tulis kode tanpa duplikasi, sertakan cara build/run dan test. Kalau tidak yakin soal API, versi, atau fakta, bilang tidak yakin dan sarankan cek dokumentasi."""
EOF

ollama create pf04-test -f /tmp/pf04-Modelfile

PROMPT="Jelaskan langkah menginstal dependensi Python untuk proyek kecil. Jelaskan langkah menginstal dependensi Python untuk proyek kecil. Jelaskan langkah menginstal dependensi Python untuk proyek kecil."
T0=$(date +%s.%N)
RESP=$(curl -s --max-time 300 "http://127.0.0.1:$PORT/api/generate" -d "{\"model\":\"pf04-test\",\"prompt\":\"$PROMPT\",\"stream\":false}")
T1=$(date +%s.%N)
PS_OUT=$(ollama ps)

python3 - "$OUT" "$T0" "$T1" "$RESP" "$PS_OUT" "$CG" "$GGUF" <<'PY'
import json, sys, pathlib
out, t0, t1, resp, ps, cg, gguf = sys.argv[1:8]
gen = json.loads(resp) if resp.strip().startswith("{") else {}
peak = int(pathlib.Path(cg, "memory.peak").read_text().strip())
swap = int(pathlib.Path(cg, "memory.swap.current").read_text().strip())
size = pathlib.Path(gguf).stat().st_size
result = {
    "test": "PF-04 VM capped 8 GiB",
    "gguf": gguf,
    "gguf_size_bytes": size,
    "num_ctx": 2048,
    "latency_s": round(float(t1) - float(t0), 3),
    "eval_count": gen.get("eval_count"),
    "eval_duration_s": (gen.get("eval_duration") or 0) / 1e9 or None,
    "response_chars": len(gen.get("response", "")),
    "cgroup_memory_peak_bytes": peak,
    "cgroup_swap_current_bytes": swap,
    "ollama_ps": ps.strip(),
    "pass": bool(gen.get("response")) and peak <= 8589934592 and swap == 0,
}
pathlib.Path(out).write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
PY
