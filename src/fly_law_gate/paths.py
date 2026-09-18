# Copyright (c) 2026 Martial Systems LLC
"""Repo paths."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = ROOT / "data" / "templates"
FROZEN = ROOT / "data" / "frozen"
LOGS = ROOT / "logs"
SLICE_PATH = TEMPLATES / "male_p1.json"
SIGNS_PATH = FROZEN / "published_signs.json"
LOCK_PATH = LOGS / "law_gate_s1.json"
