# Copyright (c) 2026 Martial Systems LLC
"""Lock JSON matches a live four-path run. Frozen file is the published slice."""

from __future__ import annotations

import json
from pathlib import Path

from fly_law_gate.lock import build_lock
from fly_law_gate.paths import LOCK_PATH, SLICE_PATH
from fly_law_gate.slice import load_W, p1_weight

REPO = Path(__file__).resolve().parents[1]


def test_lock_matches_live_run() -> None:
    live = build_lock(science_sha="b299b1e")
    stored = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    assert stored["science_sha"] == "b299b1e"
    for key in ("question", "finding", "n_illegal_fail_closed", "legal_promoted"):
        assert stored[key] == live[key]
    assert stored["n_illegal_fail_closed"] == 3
    live_laws = [row["law"] for row in live["illegal"]]
    stored_laws = [row["law"] for row in stored["illegal"]]
    assert stored_laws == live_laws == ["ns_gate", "no_unpublished_mal", "published_lc10a"]
    assert stored["legal"]["done"] == "done"
    assert stored["legal"]["gate"]["hd_on_cva_off_ns"] is True


def test_frozen_slice_signs() -> None:
    w = load_W()
    assert p1_weight(w, "DA1") == -1.8
    assert p1_weight(w, "ORN_HD") == 1.2
    assert p1_weight(w, "LC10a") == 0.9
    assert p1_weight(w, "ppk23_f") == 0.8
    spec = json.loads(SLICE_PATH.read_text(encoding="utf-8"))
    assert spec["kind"] == "published_sign_schema"
    assert spec["parent_n"] == 166691
    assert spec["female_parent_n"] == 139255
    signs = json.loads((REPO / "data" / "frozen" / "published_signs.json").read_text(encoding="utf-8"))
    assert signs["parent"]["sha"] == "2cf5fd6"
    assert signs["locked_p1_signs"]["DA1"] == -1.8
