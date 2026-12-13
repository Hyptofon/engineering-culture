"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum
from typing import Annotated, TypedDict

from pydantic import BaseModel, Field

MAX_TITLE_LENGTH = 200
MAX_DESCRIPTION_LENGTH = 2000


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=MAX_TITLE_LENGTH)
    description: str = Field(default="", max_length=MAX_DESCRIPTION_LENGTH)
    status: ItemStatus = ItemStatus.new


class ItemUpdate(TypedDict, total=False):
    title: Annotated[str, Field(min_length=1, max_length=MAX_TITLE_LENGTH)]
    description: Annotated[str, Field(max_length=MAX_DESCRIPTION_LENGTH)]
    status: ItemStatus


class Item(ItemCreate):
    id: int
    created_at: datetime
