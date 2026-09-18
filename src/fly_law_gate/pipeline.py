# Copyright (c) 2026 Martial Systems LLC
"""Propose a rewrite, run the frozen gate, commit only if every law holds."""

from __future__ import annotations

from typing import Any, Dict, Tuple

from fly_law_gate.gate import run_gate
from fly_law_gate.graph import Graph, LawViolation
from fly_law_gate.laws import GATE_LAWS
from fly_law_gate.rewrites import apply_rewrite
from fly_law_gate.slice import copy_W, load_W
from fly_law_gate.state import Channel, StateSchema, append_list, forbid_write, last_value

DONE = "done"


def build_graph() -> Graph:
    frozen = load_W()
    schema = StateSchema(
        [
            Channel("rewrite_kind", last_value, ""),
            Channel("frozen_W", forbid_write, frozen),
            Channel("candidate_W", last_value, None),
            Channel("gate", last_value, None),
            Channel("committed", last_value, False),
            Channel("accepted_W", last_value, None),
            Channel("events", append_list, None),
        ]
    )
    g = Graph(schema, entry="propose", terminal="END")

    def propose(state: Dict[str, Any]) -> Dict[str, Any]:
        kind = state.get("rewrite_kind") or ""
        if not kind:
            raise ValueError("rewrite_kind required")
        return {"events": [f"proposed:{kind}"]}

    def apply_candidate(state: Dict[str, Any]) -> Dict[str, Any]:
        frozen = state["frozen_W"]
        kind = state["rewrite_kind"]
        return {
            "candidate_W": apply_rewrite(frozen, kind),
            "events": [f"applied:{kind}"],
        }

    def run_gate_node(state: Dict[str, Any]) -> Dict[str, Any]:
        gate = run_gate(state["candidate_W"])
        return {"gate": gate, "events": ["gate"]}

    def commit(state: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "committed": True,
            "accepted_W": copy_W(state["candidate_W"]),
            "events": ["committed"],
        }

    g.add_node("propose", propose)
    g.add_node("apply", apply_candidate)
    g.add_node("run_gate", run_gate_node, laws=list(GATE_LAWS))
    g.add_node("commit", commit)
    g.add_edge("propose", "apply")
    g.add_edge("apply", "run_gate")
    g.add_edge("run_gate", "commit")
    g.add_edge("commit", "END")
    return g


def initial_state(kind: str) -> Dict[str, Any]:
    return {"rewrite_kind": kind}


def attempt(kind: str) -> Tuple[Graph, Dict[str, Any]]:
    """Run one rewrite. Raises LawViolation and refuses the write on illegal."""
    g = build_graph()
    try:
        state = g.run(initial_state(kind))
    except LawViolation:
        g.verify_audit()
        raise
    return g, state


def report_done(graph: Graph) -> str:
    """The only function that may return the done token."""
    graph.verify_audit()
    state = graph.last_state or {}
    if not state.get("committed"):
        raise LawViolation(
            "promote_requires_commit",
            "report_done",
            "write was refused; unpublished or gate-breaking rewrite cannot promote",
        )
    if not any(e.get("event") == "terminal" for e in graph.audit_log):
        raise LawViolation(
            "promote_requires_terminal",
            "report_done",
            "run did not reach terminal",
        )
    return DONE
