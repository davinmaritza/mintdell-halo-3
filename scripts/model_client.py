"""Klien model: endpoint chat completions berformat OpenAI, plus mode mock."""

from __future__ import annotations

import json
import urllib.request

MOCK_ANSWER = (
    "## Ringkasan dan asumsi\nmock\n\n## Rencana\n1. mock\n\n"
    "## Kode\n```python\nprint(1)\n```\n\n## Build dan run\nmock\n\n## Test\nmock"
)


def chat(base_url: str, model: str, prompt: str, *, system: str = "",
         temperature: float = 0.2, max_tokens: int = 2048, seed: int = 3407,
         timeout: float = 300.0, mock: bool = False) -> str:
    if mock:
        return MOCK_ANSWER

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "seed": seed,
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]
