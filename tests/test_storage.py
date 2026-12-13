from concurrent.futures import ThreadPoolExecutor

import pytest

from app.models import ItemCreate
from app.storage import ItemStorage, StorageFullError


def test_concurrent_add_assigns_unique_ids_without_dropping_items():
    local_storage = ItemStorage()
    total_items = 200

    with ThreadPoolExecutor(max_workers=8) as pool:
        created = list(
            pool.map(
                lambda index: local_storage.add(ItemCreate(title=f"Заявка {index}")),
                range(total_items),
            )
        )

    ids = [item.id for item in created]
    assert len(set(ids)) == total_items
    assert sorted(ids) == list(range(1, total_items + 1))
    assert len(local_storage.list_all()) == total_items


def test_clear_resets_items_and_next_id():
    local_storage = ItemStorage()
    local_storage.add(ItemCreate(title="Перша заявка"))
    local_storage.clear()

    assert local_storage.list_all() == []
    assert local_storage.add(ItemCreate(title="Після очищення")).id == 1


def test_storage_enforces_capacity_without_leaking_ids():
    local_storage = ItemStorage(max_items=2)
    first = local_storage.add(ItemCreate(title="Перша"))
    local_storage.add(ItemCreate(title="Друга"))

    with pytest.raises(StorageFullError):
        local_storage.add(ItemCreate(title="Третя"))

    assert local_storage.delete(first.id) is True
    third = local_storage.add(ItemCreate(title="Після видалення"))
    assert third.id == 3
