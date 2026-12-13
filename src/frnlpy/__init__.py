"""ULTRST-Armada semantic frontend/UI state runtime for Python."""

from __future__ import annotations

from typing import Any, Callable, Dict, List


class StateStore:
    """Observable semantic state store for UI and client runtimes."""

    def __init__(self, initial: Dict[str, Any] | None = None) -> None:
        self._state: Dict[str, Any] = dict(initial or {})
        self._listeners: List[Callable[[Dict[str, Any]], None]] = []

    def get(self, key: str, default: Any = None) -> Any:
        return self._state.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._state[key] = value
        self._notify()

    def snapshot(self) -> Dict[str, Any]:
        return dict(self._state)

    def subscribe(self, listener: Callable[[Dict[str, Any]], None]) -> None:
        self._listeners.append(listener)

    def _notify(self) -> None:
        snap = self.snapshot()
        for listener in self._listeners:
            listener(snap)


__all__ = ["StateStore"]
