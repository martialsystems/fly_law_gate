# Copyright (c) 2026 Martial Systems LLC
"""Tiny fail-closed graph. Illegal writes do not promote."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple

from fly_law_gate.audit import GENESIS, seal_event, verify_audit
from fly_law_gate.state import StateSchema

NodeFn = Callable[[Dict[str, Any]], Optional[Mapping[str, Any]]]
LawFn = Callable[[Dict[str, Any], str], None]


class GraphError(RuntimeError):
    """Illegal graph structure or execution fault."""


class LawViolation(GraphError):
    """Raised when a product law fails after a node (fail closed)."""

    def __init__(self, law: str, node: str, detail: str) -> None:
        self.law = law
        self.node = node
        self.detail = detail
        super().__init__(f"law {law!r} failed after node {node!r}: {detail}")


@dataclass
class _Node:
    name: str
    fn: NodeFn
    laws: List[Tuple[str, LawFn]] = field(default_factory=list)


class Graph:
    """Directed graph over a StateSchema with optional post-node laws."""

    def __init__(
        self, schema: StateSchema, *, entry: str, terminal: str = "END"
    ) -> None:
        self.schema = schema
        self.entry = entry
        self.terminal = terminal
        self._nodes: Dict[str, _Node] = {}
        self._edges: Dict[str, str] = {}
        self._audit: List[Dict[str, Any]] = []
        self.last_state: Dict[str, Any] = {}

    def add_node(
        self,
        name: str,
        fn: NodeFn,
        *,
        laws: Optional[List[Tuple[str, LawFn]]] = None,
    ) -> None:
        if name in self._nodes or name == self.terminal:
            raise GraphError(f"node already exists: {name}")
        self._nodes[name] = _Node(name=name, fn=fn, laws=list(laws or []))

    def add_edge(self, src: str, dst: str) -> None:
        self._edges[src] = dst

    def require_law(self, node: str, law_name: str, law_fn: LawFn) -> None:
        if node not in self._nodes:
            raise GraphError(f"unknown node: {node}")
        self._nodes[node].laws.append((law_name, law_fn))

    @property
    def audit_log(self) -> List[Dict[str, Any]]:
        return list(self._audit)

    def verify_audit(self) -> None:
        """Raise ValueError if the last run's audit chain is broken."""
        verify_audit(self._audit)

    def _record(self, event: Mapping[str, Any]) -> None:
        prev = self._audit[-1]["hash"] if self._audit else GENESIS
        self._audit.append(seal_event(prev, dict(event)))

    def run(
        self,
        initial: Optional[Mapping[str, Any]] = None,
        *,
        max_steps: int = 32,
    ) -> Dict[str, Any]:
        if self.entry not in self._nodes:
            raise GraphError(f"entry node missing: {self.entry}")
        if max_steps < 1:
            raise GraphError("max_steps must be >= 1")

        state = self.schema.empty()
        if initial:
            state = self.schema.apply(state, dict(initial))
        self.last_state = dict(state)

        node = self.entry
        steps = 0
        self._audit.clear()
        self._record(
            {"event": "run_start", "entry": self.entry, "max_steps": max_steps}
        )

        while node != self.terminal:
            if steps >= max_steps:
                self._record(
                    {"event": "budget_fail", "node": node, "max_steps": max_steps}
                )
                raise GraphError(
                    f"max_steps={max_steps} exceeded at {node!r} "
                    "(autonomous budget fail-safe)"
                )
            if node not in self._nodes:
                raise GraphError(f"unknown node during run: {node}")

            steps += 1
            spec = self._nodes[node]
            update = spec.fn(dict(state)) or {}
            try:
                state = self.schema.apply(state, update)
            except KeyError as e:
                self._record(
                    {"event": "write_fail", "node": node, "detail": str(e)}
                )
                raise GraphError(f"node {node!r} wrote illegal channel: {e}") from e
            except ValueError as e:
                self._record(
                    {"event": "write_fail", "node": node, "detail": str(e)}
                )
                raise GraphError(f"node {node!r} sealed-channel write: {e}") from e

            self.last_state = dict(state)

            for law_name, law_fn in spec.laws:
                try:
                    law_fn(dict(state), node)
                    self._record(
                        {"event": "law_ok", "node": node, "law": law_name}
                    )
                except LawViolation:
                    self._record(
                        {
                            "event": "law_fail",
                            "node": node,
                            "law": law_name,
                        }
                    )
                    raise
                except Exception as e:
                    viol = LawViolation(law_name, node, str(e))
                    self._record(
                        {
                            "event": "law_fail",
                            "node": node,
                            "law": law_name,
                            "detail": str(e),
                        }
                    )
                    raise viol from e

            self._record({"event": "node_ok", "node": node, "step": steps})
            if node not in self._edges:
                raise GraphError(f"no outgoing edge from {node!r}")
            node = self._edges[node]

        self._record({"event": "terminal", "steps": steps})
        verify_audit(self._audit)
        self.last_state = dict(state)
        return state
