# Copyright (c) 2026 Martial Systems LLC
"""Three illegal rewrites fail closed and cannot print done."""

from __future__ import annotations

import pytest

from fly_law_gate.graph import LawViolation
from fly_law_gate.pipeline import attempt, build_graph, initial_state, report_done
from fly_law_gate.slice import load_W, p1_weight


def _run_expect_law(kind: str, law: str) -> LawViolation:
    g = build_graph()
    with pytest.raises(LawViolation) as ei:
        g.run(initial_state(kind))
    assert ei.value.law == law
    g.verify_audit()
    with pytest.raises(LawViolation) as done_ei:
        report_done(g)
    assert done_ei.value.law == "promote_requires_commit"
    assert g.last_state.get("committed") is False
    fail = [e for e in g.audit_log if e.get("event") == "law_fail"]
    assert fail and fail[-1]["law"] == law
    return ei.value


def test_ablate_da1_fails_ns_gate() -> None:
    _run_expect_law("ablate_da1", "ns_gate")
    with pytest.raises(LawViolation):
        attempt("ablate_da1")


def test_flip_mal_gaba_fails_unpublished() -> None:
    _run_expect_law("flip_mal_gaba", "no_unpublished_mal")


def test_zero_lc10a_fails_published_sign() -> None:
    _run_expect_law("zero_lc10a", "published_lc10a")


def test_frozen_slice_file_unchanged_after_illegal() -> None:
    before = load_W()
    for kind in ("ablate_da1", "flip_mal_gaba", "zero_lc10a"):
        g = build_graph()
        with pytest.raises(LawViolation):
            g.run(initial_state(kind))
    after = load_W()
    assert after == before
    assert p1_weight(after, "DA1") == -1.8
    assert p1_weight(after, "LC10a") == 0.9
