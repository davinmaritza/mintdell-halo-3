"""DT-01 sampai DT-10: menguji validatornya, bukan dataset asli."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import validate_dataset as vd  # noqa: E402


def row(**over):
    base = {
        "id": "code-001",
        "domain": "code",
        "messages": [
            {"role": "user", "content": "buat fungsi tambah"},
            {"role": "assistant", "content": "Tidak yakin, cek dokumentasi."},
        ],
        "source": "own",
        "license": "own",
        "verified": True,
    }
    base.update(over)
    return base


def code_row(verified=True):
    return row(
        verified=verified,
        messages=[
            {"role": "user", "content": "buat fungsi"},
            {"role": "assistant", "content": "```python\nprint(1)\n```"},
        ],
    )


def test_dt01_skema():
    assert vd.check_schema([row()]) == []
    broken = row()
    del broken["license"]
    assert vd.check_schema([broken])


def test_dt02_urutan_pesan():
    assert vd.check_message_order([row()]) == []
    bad = row(messages=[{"role": "assistant", "content": "x"}])
    assert vd.check_message_order([bad])


def test_dt03_rasio_domain():
    skewed = [row(domain="code")] * 7 + [row(domain="chat")] * 3
    assert vd.check_ratio(skewed)


def test_dt04_duplikat_prompt():
    assert vd.check_duplicates([row()]) == []
    assert vd.check_duplicates([row(), row(id="code-002")])


def test_dt05_lisensi():
    assert vd.check_licenses([row()]) == []
    assert vd.check_licenses([row(license="unknown")])


def test_dt06_kode_terverifikasi():
    assert vd.check_verified_code([code_row()]) == []
    assert vd.check_verified_code([code_row(verified=False)])


def test_dt07_rahasia():
    assert vd.check_secrets([row()]) == []
    assert vd.check_secrets([row(source="ghp_" + "a" * 36)])
    assert vd.check_secrets([row(source="hubungi budi@example.com")])


def test_dt08_kebocoran_eval():
    leak = " ".join(vd.prompt_of(row()).split()).lower()
    assert vd.check_eval_leakage([row()], {leak})
    assert vd.check_eval_leakage([row()], {"prompt lain"}) == []


def test_dt09_contoh_tidak_yakin():
    assert vd.check_uncertain_share([row(), row()]) == []
    certain = row(messages=[
        {"role": "user", "content": "x"},
        {"role": "assistant", "content": "Ini pasti benar."},
    ])
    assert vd.check_uncertain_share([certain])


def test_dt10_panjang():
    assert vd.check_length([row()], 24_000) == []
    assert vd.check_length([row(source="x" * 300)], 200)


def test_validate_menyatukan_semua(tmp_path):
    train = tmp_path / "train.jsonl"
    train.write_text(
        '{"id": "code-001"}\n', encoding="utf-8"
    )
    issues = vd.validate(train, tmp_path / "eval")
    checks = {issue.check for issue in issues}
    assert {"DT-01", "DT-02", "DT-05"} <= checks
