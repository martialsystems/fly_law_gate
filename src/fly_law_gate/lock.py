# Copyright (c) 2026 Martial Systems LLC
"""Run the four named rewrites and write the locked table."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fly_law_gate.graph import LawViolation
from fly_law_gate.paths import LOCK_PATH
from fly_law_gate.pipeline import attempt, build_graph, initial_state, report_done
from fly_law_gate.rewrites import ILLEGAL_KINDS, LEGAL_KIND
from fly_law_gate.slice import FLYWIRE_N, MALECNS_N, PARENT_REPO, PARENT_SHA, load_W, p1_weight

QUESTION = (
    "Can published MaleCNS / FlyWire signs on a frozen courtship slice be "
    "encoded as GraphForge laws so an agent is not allowed to report "
    '"done" after a weight rewrite that breaks the gate you already study?'
)

FINDING = "On this frozen slice, unpublished sign rewrites cannot promote."


def _run_illegal(kind: str) -> dict[str, Any]:
    g = build_graph()
    try:
        g.run(initial_state(kind))
        raise RuntimeError(f"{kind} was expected to fail closed")
    except LawViolation as e:
        g.verify_audit()
        done_ok = False
        try:
            report_done(g)
            done_ok = True
        except LawViolation:
            done_ok = False
        if done_ok:
            raise RuntimeError(f"{kind} printed done after refuse")
        return {
            "rewrite": kind,
            "promoted": False,
            "law": e.law,
            "node": e.node,
            "detail": e.detail,
            "audit_ok": True,
            "done": False,
            "committed": bool((g.last_state or {}).get("committed")),
            "gate": (g.last_state or {}).get("gate"),
        }


def _run_legal(kind: str) -> dict[str, Any]:
    g, state = attempt(kind)
    token = report_done(g)
    w = state["accepted_W"]
    return {
        "rewrite": kind,
        "promoted": True,
        "done": token,
        "audit_ok": True,
        "committed": True,
        "hd_on_cva_off_ns": bool(state["gate"]["hd_on_cva_off_ns"]),
        "gate": state["gate"],
        "W_P1_ppk23_f": p1_weight(w, "ppk23_f"),
        "W_P1_DA1": p1_weight(w, "DA1"),
        "W_P1_LC10a": p1_weight(w, "LC10a"),
        "W_P1_ORN_HD": p1_weight(w, "ORN_HD"),
    }


def build_lock(*, science_sha: str = "") -> dict[str, Any]:
    frozen = load_W()
    illegal = [_run_illegal(kind) for kind in ILLEGAL_KINDS]
    legal = _run_legal(LEGAL_KIND)
    return {
        "schema": "fly_law_gate.v1",
        "question": QUESTION,
        "finding": FINDING,
        "science_sha": science_sha,
        "parent": {"repo": PARENT_REPO, "sha": PARENT_SHA},
        "parent_female_n": FLYWIRE_N,
        "parent_male_n": MALECNS_N,
        "slice_n": 11,
        "frozen_p1_signs": {
            "ORN_HD": p1_weight(frozen, "ORN_HD"),
            "DA1": p1_weight(frozen, "DA1"),
            "LC10a": p1_weight(frozen, "LC10a"),
            "ppk23_f": p1_weight(frozen, "ppk23_f"),
        },
        "illegal": illegal,
        "legal": legal,
        "n_illegal_fail_closed": sum(1 for row in illegal if row["promoted"] is False),
        "legal_promoted": bool(legal["promoted"]),
    }


def write_lock(path: Path | None = None, *, science_sha: str = "") -> dict[str, Any]:
    dest = path or LOCK_PATH
    data = build_lock(science_sha=science_sha)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data
