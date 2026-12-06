#!/usr/bin/env python3
"""Integrity and chronological validator for the Zizhi Tongjian 294-volume index dataset."""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
JSON_PATH = DATA_DIR / "zizhi_tongjian_294_index.json"
CSV_PATH = DATA_DIR / "zizhi_tongjian_294_index.csv"
GROUPS_CSV_PATH = DATA_DIR / "chronicle_groups_16.csv"

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
GANZHI = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
URL_RE = re.compile(r"^https://liwengtang\.com/tongjian/[0-9]{3}/$")


def ce_to_ganzhi(ce: int) -> str:
    astro = ce if ce > 0 else ce + 1
    return GANZHI[(astro - 4) % 60]


def main() -> int:
    errors: list[str] = []

    if not JSON_PATH.is_file() or not CSV_PATH.is_file() or not GROUPS_CSV_PATH.is_file():
        print("FAIL: Missing required JSON/CSV data files.", file=sys.stderr)
        return 1

    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    volumes = payload.get("volumes") or []
    groups = payload.get("chronicle_groups") or []

    if len(volumes) != 294:
        errors.append(f"Expected 294 volumes in JSON, got {len(volumes)}")
    if len(groups) != 16:
        errors.append(f"Expected 16 chronicle groups in JSON, got {len(groups)}")

    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    if len(csv_rows) != len(volumes):
        errors.append(f"JSON/CSV row count mismatch: JSON={len(volumes)} vs CSV={len(csv_rows)}")

    with GROUPS_CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        group_rows = list(csv.DictReader(f))
    if len(group_rows) != len(groups):
        errors.append(f"Groups JSON/CSV count mismatch: JSON={len(groups)} vs CSV={len(group_rows)}")

    prev_end = -9999
    for idx, vol in enumerate(volumes, 1):
        vno = vol.get("volume_no")
        code = vol.get("volume_code")
        if vno != idx:
            errors.append(f"Non-contiguous volume_no at index {idx}: got {vno}")
        if code != f"{idx:03d}":
            errors.append(f"Vol {idx}: bad volume_code {code!r}")

        url = vol.get("liwengtang_url", "")
        if not URL_RE.match(url) or not url.endswith(f"/{code}/"):
            errors.append(f"Vol {idx}: invalid liwengtang_url {url!r}")

        s_ce = vol.get("start_year_ce")
        e_ce = vol.get("end_year_ce")
        if not isinstance(s_ce, int) or not isinstance(e_ce, int) or s_ce == 0 or e_ce == 0:
            errors.append(f"Vol {idx}: invalid CE years ({s_ce}, {e_ce})")
        else:
            if e_ce < s_ce:
                errors.append(f"Vol {idx}: end_year_ce ({e_ce}) < start_year_ce ({s_ce})")
            if s_ce < prev_end - 1:
                errors.append(f"Vol {idx}: chronological regression ({s_ce} < prev_end {prev_end})")
            if vol.get("start_ganzhi") != ce_to_ganzhi(s_ce):
                errors.append(f"Vol {idx}: start_ganzhi mismatch {vol.get('start_ganzhi')} != {ce_to_ganzhi(s_ce)}")
            if vol.get("end_ganzhi") != ce_to_ganzhi(e_ce):
                errors.append(f"Vol {idx}: end_ganzhi mismatch {vol.get('end_ganzhi')} != {ce_to_ganzhi(e_ce)}")
            prev_end = e_ce

        if not vol.get("emperors"):
            errors.append(f"Vol {idx}: missing emperors list")

        # Strict JSON <-> CSV parity check on key columns
        if idx <= len(csv_rows):
            crow = csv_rows[idx - 1]
            for field in (
                "volume_code", "section_trad", "section_simp",
                "start_ganzhi", "end_ganzhi", "liwengtang_url",
            ):
                if str(vol.get(field)) != crow.get(field):
                    errors.append(f"Vol {idx}: JSON/CSV mismatch on {field}: {vol.get(field)!r} vs {crow.get(field)!r}")
            if str(s_ce) != crow.get("start_year_ce") or str(e_ce) != crow.get("end_year_ce"):
                errors.append(f"Vol {idx}: JSON/CSV CE year mismatch")

        # Ensure metadata-only boundary (no long commentary text accidentally embedded)
        serialized = json.dumps(vol, ensure_ascii=False)
        if len(serialized) > 1600:
            errors.append(f"Vol {idx}: entry unexpectedly large ({len(serialized)} chars); check metadata-only boundary")

    if volumes:
        if volumes[0]["start_year_ce"] != -403:
            errors.append(f"Vol 1 must begin in -403 (403 BCE), got {volumes[0]['start_year_ce']}")
        if volumes[-1]["end_year_ce"] != 959:
            errors.append(f"Vol 294 must end in 959 (959 CE), got {volumes[-1]['end_year_ce']}")

    total_group_vols = sum(int(g["volume_count"]) for g in groups)
    if total_group_vols != 294:
        errors.append(f"Sum of chronicle_groups volume_count = {total_group_vols} != 294")

    print("=" * 64)
    print(f"zizhi-tongjian-index Validation Report")
    print(f"Volumes: {len(volumes)} | Chronicle Groups: {len(groups)} | Span: {volumes[0]['start_year_display']} – {volumes[-1]['end_year_display']}")
    print(f"CSV Rows: {len(csv_rows)} | Group CSV Rows: {len(group_rows)} | Errors: {len(errors)}")
    print("=" * 64)
    for err in errors:
        print(f"  [FAIL] {err}")
    if not errors:
        print("PASS: All 294 volumes, CE/Ganzhi chronologies, URLs, and JSON/CSV files verified with 0 errors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
