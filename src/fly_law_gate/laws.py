# Copyright (c) 2026 Martial Systems LLC
"""Published signs and the N&S claim as fail-closed law nodes."""

from __future__ import annotations

from typing import Any, Mapping

from fly_law_gate.graph import LawViolation
from fly_law_gate.slice import I_DA1, I_LC10, I_ORN_HD, I_P1, load_signs

_SIGNS: dict[str, Any] | None = None


def signs() -> dict[str, Any]:
    global _SIGNS
    if _SIGNS is None:
        _SIGNS = load_signs()
    return _SIGNS


def _p1_row(state: Mapping[str, Any]) -> list[float]:
    return list(state["candidate_W"][I_P1])


def law_no_unpublished_mal(state: Mapping[str, Any], node: str) -> None:
    """mAL GABA is not a channel on this frozen published-sign slice."""
    kind = state.get("rewrite_kind")
    da1 = float(_p1_row(state)[I_DA1])
    locked = float(signs()["locked_p1_signs"]["DA1"])
    if kind == "flip_mal_gaba" or (da1 != locked and da1 < -5.0):
        raise LawViolation(
            "no_unpublished_mal",
            node,
            "mAL GABA is not a published channel on this slice; refuse the write",
        )


def law_ns_gate(state: Mapping[str, Any], node: str) -> None:
    """HD-on / cVA-off must remain necessary and sufficient for 3≈1."""
    gate = state.get("gate") or {}
    if not gate.get("hd_on_cva_off_ns"):
        raise LawViolation(
            "ns_gate",
            node,
            "candidate W breaks HD-on / cVA-off N&S on the frozen 3≈1 gate",
        )


def _require_sign(state: Mapping[str, Any], node: str, name: str, index: int) -> None:
    got = float(_p1_row(state)[index])
    want = float(signs()["locked_p1_signs"][name])
    if got != want:
        raise LawViolation(
            f"published_{name.lower()}",
            node,
            f"W[P1, {name}] locked at {want}; candidate has {got}",
        )


def law_published_da1(state: Mapping[str, Any], node: str) -> None:
    _require_sign(state, node, "DA1", I_DA1)


def law_published_lc10a(state: Mapping[str, Any], node: str) -> None:
    _require_sign(state, node, "LC10a", I_LC10)


def law_published_hd(state: Mapping[str, Any], node: str) -> None:
    _require_sign(state, node, "ORN_HD", I_ORN_HD)


GATE_LAWS = (
    ("no_unpublished_mal", law_no_unpublished_mal),
    ("ns_gate", law_ns_gate),
    ("published_da1", law_published_da1),
    ("published_lc10a", law_published_lc10a),
    ("published_hd", law_published_hd),
)
