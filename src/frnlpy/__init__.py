from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from gutpy import is_blank, is_email, normalize_storage_path
from krnlpy import ServiceRuntime

@dataclass(frozen=True)
class AccessibilityContract:
    role: str
    label: str
    focusable: bool = True
    live: str = "off"

    def validate(self) -> bool:
        return not is_blank(self.role) and not is_blank(self.label) and self.live in ("off", "polite", "assertive")

@dataclass
class ComponentDefinition:
    name: str
    version: str = "0.1.0"
    props: Dict[str, Any] = field(default_factory=dict)
    slots: List[str] = field(default_factory=list)
    accessibility: Optional[AccessibilityContract] = None

class ComponentRegistry:
    def __init__(self) -> None:
        self._items: Dict[str, ComponentDefinition] = {}

    def register(self, comp: ComponentDefinition) -> None:
        self._items[comp.name] = comp

    def get(self, name: str) -> Optional[ComponentDefinition]:
        return self._items.get(name)

    def has(self, name: str) -> bool:
        return name in self._items

    def list_names(self) -> List[str]:
        return sorted(self._items.keys())

class FrontendStore:
    def __init__(self, initial: Optional[Dict[str, Any]] = None) -> None:
        self._state: Dict[str, Any] = dict(initial or {})
        self._subs: List[Callable[[Dict[str, Any]], None]] = []

    def get(self, key: str, default: Any = None) -> Any:
        return self._state.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._state[key] = value
        for fn in self._subs:
            fn(dict(self._state))

    def subscribe(self, fn: Callable[[Dict[str, Any]], None]) -> None:
        self._subs.append(fn)

    def snapshot(self) -> Dict[str, Any]:
        return dict(self._state)

class Router:
    def __init__(self) -> None:
        self._routes: Dict[str, str] = {}
        self._history: List[str] = []

    def register(self, path: str, target: str) -> None:
        self._routes[normalize_storage_path(path)] = target

    def navigate(self, path: str) -> Optional[str]:
        norm = normalize_storage_path(path)
        if norm in self._routes:
            self._history.append(norm)
            return self._routes[norm]
        return None

    def current(self) -> Optional[str]:
        return self._history[-1] if self._history else None

class ThemeManager:
    def __init__(self, default_theme: str = "light") -> None:
        self._themes: Dict[str, Dict[str, str]] = {
            "light": {"bg": "#ffffff", "fg": "#111111"},
            "dark": {"bg": "#111111", "fg": "#ffffff"},
        }
        self._active = default_theme

    def register(self, name: str, tokens: Dict[str, str]) -> None:
        self._themes[name] = dict(tokens)

    def set_theme(self, name: str) -> bool:
        if name in self._themes:
            self._active = name
            return True
        return False

    def token(self, key: str, default: Optional[str] = None) -> Optional[str]:
        return self._themes.get(self._active, {}).get(key, default)

    @property
    def active_theme(self) -> str:
        return self._active

class ValidationEngine:
    @staticmethod
    def validate_field(value: Any, rules: Dict[str, Any]) -> List[str]:
        errs: List[str] = []
        s = "" if value is None else str(value)
        if rules.get("required") and is_blank(s):
            errs.append("required")
        if "min_length" in rules and len(s) < int(rules["min_length"]):
            errs.append("min_length")
        if rules.get("email") and not is_blank(s) and not is_email(s):
            errs.append("email")
        return errs

class UiSession:
    def __init__(self, session_id: str, locale: str = "en-US") -> None:
        self.session_id = session_id
        self.locale = locale
        self.mounted: List[str] = []
        self.events: List[str] = []

    def mount(self, component_name: str) -> None:
        if component_name not in self.mounted:
            self.mounted.append(component_name)
        self.events.append(f"mount:{component_name}")

    def unmount(self, component_name: str) -> None:
        if component_name in self.mounted:
            self.mounted.remove(component_name)
        self.events.append(f"unmount:{component_name}")

class FrontendFacade:
    def __init__(self, runtime: Optional[ServiceRuntime] = None) -> None:
        self.runtime = runtime or ServiceRuntime()
        self.registry = ComponentRegistry()
        self.store = FrontendStore()
        self.router = Router()
        self.themes = ThemeManager()
        self.session = UiSession("default")
