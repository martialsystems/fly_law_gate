# Copyright (c) 2026 Martial Systems LLC
from __future__ import annotations

import json
from pathlib import Path

from fly_law_gate.claims import scan_text
from fly_law_gate.lock import FINDING, QUESTION

REPO = Path(__file__).resolve().parents[1]
LOCK = REPO / "logs" / "law_gate_s1.json"
FOOTER = "[Fly research index](https://gist.github.com/martialsystems/12835f747d6360781f3cc7f91f243178)"
GIST_ID = "12835f747d6360781f3cc7f91f243178"


def test_readme_question_first() -> None:
    text = (REPO / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# fly_law_gate\n")
    body = text.split("\n", 1)[1].lstrip()
    assert body.startswith(QUESTION)
    rest = body[len(QUESTION) :].lstrip()
    assert rest.startswith("Yes.")
    assert FINDING in text
    assert "@20c0d86" in text
    assert "139,255" in text
    assert "166,691" in text
    assert "What it is not" not in text
    assert "—" not in text
    assert scan_text(text) == []
    assert ".venv/bin/python -m pytest" in text
    assert "AGENTS.md" in text
    assert FOOTER in text
    assert GIST_ID in text
    assert "@2cf5fd6" in text
    assert "fly_icarus" in text
    assert "fly_p1_sign" in text
    desc = (REPO / "description.txt").read_text(encoding="utf-8")
    assert QUESTION in desc
    assert FINDING in desc
    assert "—" not in desc
    assert scan_text(desc) == []


def test_lock_numbers_in_readme() -> None:
    assert LOCK.is_file(), "run lock before claim-done"
    data = json.loads(LOCK.read_text(encoding="utf-8"))
    text = (REPO / "README.md").read_text(encoding="utf-8")
    assert data["question"] == QUESTION
    assert data["finding"] == FINDING
    assert data["n_illegal_fail_closed"] == 3
    assert data["legal_promoted"] is True
    assert data["parent"]["sha"] == "2cf5fd6"
    assert data["science_sha"] == "20c0d86"
    assert f"@{data['science_sha']}" in text
    rows = {row["rewrite"]: row for row in data["illegal"]}
    assert rows["ablate_da1"]["law"] == "ns_gate"
    assert rows["flip_mal_gaba"]["law"] == "no_unpublished_mal"
    assert rows["zero_lc10a"]["law"] == "published_lc10a"
    assert str(rows["ablate_da1"]["gate"]["p1"]["3b"]) in text
    assert str(rows["zero_lc10a"]["gate"]["p1"]["1"]) in text
    legal = data["legal"]
    assert legal["rewrite"] == "ablate_ppk23_f"
    assert str(legal["gate"]["p1"]["1"]) in text
    assert "ns_gate" in text
    assert "no_unpublished_mal" in text
    assert "published_lc10a" in text
    assert "Do not overwrite" in text
    next_text = (REPO / "NEXT.md").read_text(encoding="utf-8")
    assert "This tree is closed" in next_text
    assert "—" not in next_text
    assert scan_text(next_text) == []
    agents = (REPO / "AGENTS.md").read_text(encoding="utf-8")
    assert "does not pin commercial GraphForge" in agents
    assert "—" not in agents


def test_methods_card_and_citation() -> None:
    methods = (REPO / "METHODS.yaml").read_text(encoding="utf-8")
    assert "science_lock:" in methods
    assert "pre_specified: false" in methods
    assert "—" not in methods
    assert "What it is not" not in methods
    cite = (REPO / "CITATION.cff").read_text(encoding="utf-8")
    assert "cff-version: 1.2.0" in cite
    assert "Martial Systems LLC" in cite
