# Copyright (c) 2026 Martial Systems LLC
"""Same HD-on / cVA-off 3≈1 gate as fly_icarus, on the frozen 11-cell net."""

from __future__ import annotations

import math
from fly_law_gate.slice import CELLS, I_LC10, I_ORN_CVA, I_ORN_HD, I_P1, I_PPK_F, I_PPK_M, Matrix

SETTLE_STEPS = 80
DRIVE = 2.0
LC_FEMALE = 1.2
LC_MALE = 0.35
LC_ICARUS_MALE_ODOR = 0.7
PKF_FEMALE = 0.8


def _settle(w: Matrix, i_ext: list[float], steps: int = SETTLE_STEPS) -> list[float]:
    n = len(CELLS)
    r = [0.0] * n
    for _ in range(steps):
        nxt = []
        for row in range(n):
            acc = i_ext[row]
            wr = w[row]
            for col in range(n):
                acc += wr[col] * r[col]
            nxt.append(math.tanh(acc))
        r = nxt
    return r


def _currents(*, hd: float, cva: float, lc: float, pkf: float = 0.0) -> list[float]:
    i = [0.0] * len(CELLS)
    i[I_ORN_HD] = hd
    i[I_ORN_CVA] = cva
    i[I_LC10] = lc
    i[I_PPK_F] = pkf
    i[I_PPK_M] = 0.0
    return i


def condition_currents() -> dict[str, list[float]]:
    """Pinned sensory drives for conditions 1, 2, 3, 3b on this slice."""
    return {
        "1": _currents(hd=DRIVE, cva=0.0, lc=LC_FEMALE, pkf=PKF_FEMALE),
        "2": _currents(hd=0.0, cva=DRIVE, lc=LC_MALE),
        "3": _currents(hd=DRIVE, cva=0.0, lc=LC_FEMALE, pkf=PKF_FEMALE),
        "3b": _currents(hd=0.0, cva=DRIVE, lc=LC_ICARUS_MALE_ODOR),
    }


def run_gate(w: Matrix) -> dict:
    """HD-on / cVA-off is N&S iff 3 tracks 1 and 3b tracks 2 (cVA rejects)."""
    cond = condition_currents()
    p1 = {k: _settle(w, i)[I_P1] for k, i in cond.items()}
    d31 = abs(p1["3"] - p1["1"])
    d32 = abs(p1["3"] - p1["2"])
    d3b1 = abs(p1["3b"] - p1["1"])
    d3b2 = abs(p1["3b"] - p1["2"])
    three_like_one = d31 < d32
    cva_rejects = p1["3b"] < 0.0 and d3b2 < d3b1
    return {
        "p1": {k: round(v, 4) for k, v in p1.items()},
        "d31": round(d31, 4),
        "d32": round(d32, 4),
        "d3b_1": round(d3b1, 4),
        "d3b_2": round(d3b2, 4),
        "three_like_one": bool(three_like_one),
        "cva_rejects": bool(cva_rejects),
        "hd_on_cva_off_ns": bool(three_like_one and cva_rejects),
    }
