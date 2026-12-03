"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    status: ItemStatus = ItemStatus.new


class ItemUpdate(TypedDict, total=False):
    title: Annotated[str, Field(min_length=1, max_length=200)]
    description: str
    status: ItemStatus


class Item(ItemCreate):
    id: int
    created_at: datetime
