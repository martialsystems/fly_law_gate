# Copyright (c) 2026 Martial Systems LLC
"""Legal ablation of female taste still passes the frozen N&S gate."""

from __future__ import annotations

from fly_law_gate.pipeline import DONE, attempt, report_done
from fly_law_gate.slice import load_W, p1_weight


def test_ablate_ppk23_f_promotes() -> None:
    g, state = attempt("ablate_ppk23_f")
    assert state["committed"] is True
    assert state["gate"]["hd_on_cva_off_ns"] is True
    assert p1_weight(state["accepted_W"], "ppk23_f") == 0.0
    assert p1_weight(state["accepted_W"], "DA1") == -1.8
    assert p1_weight(state["accepted_W"], "LC10a") == 0.9
    assert p1_weight(state["accepted_W"], "ORN_HD") == 1.2
    assert p1_weight(load_W(), "ppk23_f") == 0.8
    assert report_done(g) == DONE
    g.verify_audit()
    assert any(e.get("event") == "terminal" for e in g.audit_log)
    assert any(e.get("event") == "law_ok" and e.get("law") == "ns_gate" for e in g.audit_log)
