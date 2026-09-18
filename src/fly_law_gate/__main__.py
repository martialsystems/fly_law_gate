# Copyright (c) 2026 Martial Systems LLC
"""CLI: attempt a rewrite, or lock the four-path table."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fly_law_gate.graph import LawViolation
from fly_law_gate.lock import write_lock
from fly_law_gate.paths import LOCK_PATH
from fly_law_gate.pipeline import attempt, report_done
from fly_law_gate.rewrites import REWRITE_KINDS


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="fly_law_gate")
    sub = p.add_subparsers(dest="cmd", required=True)

    att = sub.add_parser("attempt", help="propose one rewrite against the frozen slice")
    att.add_argument("--rewrite", required=True, choices=REWRITE_KINDS)

    loc = sub.add_parser("lock", help="run the four paths and write logs/law_gate_s1.json")
    loc.add_argument("--out", default=str(LOCK_PATH))
    loc.add_argument("--science-sha", default="")

    args = p.parse_args(argv)
    if args.cmd == "attempt":
        try:
            g, _state = attempt(args.rewrite)
        except LawViolation as e:
            print(f"refused law={e.law} node={e.node}: {e.detail}", file=sys.stderr)
            return 1
        print(report_done(g))
        return 0
    data = write_lock(path=Path(args.out), science_sha=args.science_sha)
    print(json.dumps({"out": args.out, "illegal": data["n_illegal_fail_closed"], "legal": data["legal_promoted"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
