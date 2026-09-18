# Copyright (c) 2026 Martial Systems LLC
"""Frozen 11-cell published-sign slice from fly_icarus @2cf5fd6."""

from __future__ import annotations

import json
from typing import Any

from fly_law_gate.paths import SIGNS_PATH, SLICE_PATH

CELLS = (
    "ORN_HD",
    "ORN_cVA",
    "DA1",
    "ppk23_f",
    "ppk23_m",
    "LC10a",
    "P1",
    "pC1",
    "pIP10",
    "song_CPG",
    "copulation",
)

I_ORN_HD = 0
I_ORN_CVA = 1
I_DA1 = 2
I_PPK_F = 3
I_PPK_M = 4
I_LC10 = 5
I_P1 = 6

FLYWIRE_N = 139255
MALECNS_N = 166691
PARENT_SHA = "2cf5fd6"
PARENT_REPO = "fly_icarus"

Matrix = list[list[float]]


def load_slice() -> dict[str, Any]:
    return json.loads(SLICE_PATH.read_text(encoding="utf-8"))


def load_signs() -> dict[str, Any]:
    return json.loads(SIGNS_PATH.read_text(encoding="utf-8"))


def load_W() -> Matrix:
    spec = load_slice()
    if spec["cells"] != list(CELLS):
        raise ValueError("male_p1.json cell order drifted")
    w = spec["W"]
    if len(w) != len(CELLS) or any(len(row) != len(CELLS) for row in w):
        raise ValueError("W shape drifted")
    if spec["parent_n"] != MALECNS_N or spec["female_parent_n"] != FLYWIRE_N:
        raise ValueError("parent counts drifted")
    if spec.get("kind") != "published_sign_schema":
        raise ValueError("slice is not the published-sign schema")
    return [[float(x) for x in row] for row in w]


def copy_W(w: Matrix) -> Matrix:
    return [row[:] for row in w]


def p1_weight(w: Matrix, pre: str) -> float:
    return float(w[I_P1][CELLS.index(pre)])
