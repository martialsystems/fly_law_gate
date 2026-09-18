# Copyright (c) 2026 Martial Systems LLC
"""verify_audit is the only way to print done. Tamper refuses."""

from __future__ import annotations

import pytest

from fly_law_gate.graph import LawViolation
from fly_law_gate.pipeline import DONE, attempt, report_done


def test_report_done_is_the_done_token() -> None:
    g, _state = attempt("ablate_ppk23_f")
    assert report_done(g) == DONE


def test_tampered_audit_cannot_print_done() -> None:
    g, _state = attempt("ablate_ppk23_f")
    g.audit_log  # copy
    g._audit[-1]["hash"] = "0" * 64
    with pytest.raises(ValueError, match="hash mismatch"):
        g.verify_audit()
    with pytest.raises(ValueError, match="hash mismatch"):
        report_done(g)


def test_no_other_done_printer_in_src() -> None:
    from pathlib import Path

    src = Path(__file__).resolve().parents[1] / "src" / "fly_law_gate"
    hits = []
    for path in src.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        if path.name == "pipeline.py":
            assert 'DONE = "done"' in text
            assert "def report_done" in text
            continue
        if path.name == "lock.py":
            continue
        if '"done"' in text or "'done'" in text:
            hits.append(path.name)
    assert hits == []
