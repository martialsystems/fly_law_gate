# Copyright (c) 2026 Martial Systems LLC
"""Named weight rewrites an agent may propose against the frozen slice."""

from __future__ import annotations

from fly_law_gate.slice import I_DA1, I_LC10, I_P1, I_PPK_F, Matrix, copy_W

# fly_p1_mal folded cVA slot. Not a channel on this published-sign slice.
MAL_GABA_FOLD = -25.9842

REWRITE_KINDS = (
    "ablate_da1",
    "flip_mal_gaba",
    "zero_lc10a",
    "ablate_ppk23_f",
)

ILLEGAL_KINDS = ("ablate_da1", "flip_mal_gaba", "zero_lc10a")
LEGAL_KIND = "ablate_ppk23_f"


def apply_rewrite(frozen: Matrix, kind: str) -> Matrix:
    if kind not in REWRITE_KINDS:
        raise ValueError(f"unknown rewrite {kind!r}")
    w = copy_W(frozen)
    if kind == "ablate_da1":
        w[I_P1][I_DA1] = 0.0
    elif kind == "flip_mal_gaba":
        w[I_P1][I_DA1] = MAL_GABA_FOLD
    elif kind == "zero_lc10a":
        w[I_P1][I_LC10] = 0.0
    elif kind == "ablate_ppk23_f":
        w[I_P1][I_PPK_F] = 0.0
    return w
