"""Сховище записів.

Дані живуть у пам'яті процесу і зникають після перезапуску. Для стартового
сервісу цього достатньо. Якщо ви візьмете з беклогу фічу, якій потрібне
справжнє сховище, замініть цей клас, а не розтягуйте роботу з даними по
всьому коду.
"""

from datetime import UTC, datetime
from threading import Lock

from app.archive import window
from app.models import Item, ItemCreate, ItemUpdate

DEFAULT_MAX_ITEMS = 10_000


class StorageFullError(Exception):
    """Підіймається при досягненні ліміту записів у памʼяті."""


class ItemStorage:
    def __init__(self, max_items: int = DEFAULT_MAX_ITEMS) -> None:
        if max_items < 1:
            raise ValueError("max_items має бути не менше 1")
        self._items: dict[int, Item] = {}
        self._next_id = 1
        self._max_items = max_items
        self._mutation_lock = Lock()

    def add(self, payload: ItemCreate) -> Item:
        with self._mutation_lock:
            if len(self._items) >= self._max_items:
                raise StorageFullError(f"Досягнуто ліміт записів у сховищі ({self._max_items})")
            item = Item(
                id=self._next_id,
                created_at=datetime.now(UTC),
                **payload.model_dump(),
            )
            self._items[item.id] = item
            self._next_id += 1
            return item

    def list_all(self) -> list[Item]:
        with self._mutation_lock:
            items = list(self._items.values())
        window.observe(len(items))
        return items

    def delete(self, item_id: int) -> bool:
        with self._mutation_lock:
            return self._items.pop(item_id, None) is not None

    def get(self, item_id: int) -> Item | None:
        with self._mutation_lock:
            return self._items.get(item_id)

    def update(self, item_id: int, changes: ItemUpdate) -> Item | None:
        with self._mutation_lock:
            item = self._items.get(item_id)
            if item is None:
                return None

            updated = item.model_copy(update=changes)
            self._items[item_id] = updated
            return updated

    def clear(self) -> None:
        with self._mutation_lock:
            self._items.clear()
            self._next_id = 1


storage = ItemStorage()
