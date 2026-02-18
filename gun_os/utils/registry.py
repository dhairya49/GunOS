from collections import defaultdict
from typing import Any, Callable, Dict, Type


class Registry:
    def __init__(self) -> None:
        self._items: Dict[str, Any] = {}
        self._tags: Dict[str, set[str]] = defaultdict(set)

    def register(self, name: str, item: Any, *, tags: list[str] | None = None) -> None:
        if name in self._items:
            raise ValueError(f'Item {name} already registered')
        self._items[name] = item
        for tag in tags or []:
            self._tags[tag].add(name)

    def get(self, name: str) -> Any:
        return self._items[name]

    def get_by_tag(self, tag: str) -> Dict[str, Any]:
        return {name: self._items[name] for name in self._tags.get(tag, set())}

    def items(self) -> Dict[str, Any]:
        return dict(self._items)


def singleton(cls: Type) -> Callable[..., Any]:
    instances: Dict[Type, Any] = {}

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]

    return wrapper
