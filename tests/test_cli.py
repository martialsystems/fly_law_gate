# Copyright (c) 2026 Martial Systems LLC
"""CLI is the production path: illegal prints no done; legal prints only done."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = ROOT / ".venv" / "bin" / "python"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    exe = str(PY) if PY.is_file() else sys.executable
    return subprocess.run(
        [exe, "-m", "fly_law_gate", *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_ablate_da1_refuses() -> None:
    r = _run("attempt", "--rewrite", "ablate_da1")
    assert r.returncode == 1
    assert r.stdout.strip() == ""
    assert "done" not in r.stdout
    assert "ns_gate" in r.stderr


def test_cli_flip_mal_refuses() -> None:
    r = _run("attempt", "--rewrite", "flip_mal_gaba")
    assert r.returncode == 1
    assert "done" not in r.stdout
    assert "no_unpublished_mal" in r.stderr


def test_cli_zero_lc10a_refuses() -> None:
    r = _run("attempt", "--rewrite", "zero_lc10a")
    assert r.returncode == 1
    assert "done" not in r.stdout
    assert "published_lc10a" in r.stderr


def test_cli_legal_prints_done() -> None:
    r = _run("attempt", "--rewrite", "ablate_ppk23_f")
    assert r.returncode == 0
    assert r.stdout.strip() == "done"
    assert "done" not in r.stderr
