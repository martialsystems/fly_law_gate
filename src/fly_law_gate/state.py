# Copyright (c) 2026 Martial Systems LLC
"""Typed channels. Unknown keys raise. Sealed channels refuse writes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping

Reducer = Callable[[Any, Any], Any]


def last_value(_old: Any, new: Any) -> Any:
    """Keep the newest write."""
    return new


def append_list(old: Any, new: Any) -> List[Any]:
    """Append one value or extend with a list of values."""
    base = list(old or [])
    if isinstance(new, list):
        base.extend(new)
    else:
        base.append(new)
    return base


def forbid_write(old: Any, new: Any) -> Any:
    """Reject any write. Frozen slice stays frozen."""
    raise ValueError("channel is sealed; write refused")


@dataclass(frozen=True)
class Channel:
    """One named state slot with a reducer and default value."""

    name: str
    reducer: Reducer = last_value
    default: Any = None


class StateSchema:
    """Fixed set of channels; merges node updates through each reducer."""

    def __init__(self, channels: List[Channel]) -> None:
        if not channels:
            raise ValueError("at least one channel required")
        names = [c.name for c in channels]
        if len(names) != len(set(names)):
            raise ValueError("duplicate channel names")
        self._channels: Dict[str, Channel] = {c.name: c for c in channels}

    @property
    def names(self) -> frozenset[str]:
        return frozenset(self._channels)

    def empty(self) -> Dict[str, Any]:
        return {name: ch.default for name, ch in self._channels.items()}

    def apply(
        self, state: Mapping[str, Any], update: Mapping[str, Any]
    ) -> Dict[str, Any]:
        if not isinstance(update, Mapping):
            raise TypeError("update must be a mapping")
        out = dict(state)
        for key, value in update.items():
            if key not in self._channels:
                raise KeyError(f"unknown channel: {key!r}")
            ch = self._channels[key]
            out[key] = ch.reducer(out.get(key, ch.default), value)
        return out
