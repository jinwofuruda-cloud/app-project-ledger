"""Core ledger domain logic."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class TaskItem:
    item_id: str
    title: str
    quantity: int = 1
    completed: bool = False

    def toggle(self) -> None:
        self.completed = not self.completed


@dataclass
class Ledger:
    items: Dict[str, TaskItem] = field(default_factory=dict)

    def add_item(self, item_id: str, title: str, quantity: int = 1) -> TaskItem:
        if not item_id or not item_id.strip():
            raise ValueError("item_id must be non-empty")
        if not title or not title.strip():
            raise ValueError("title must be non-empty")
        if quantity < 0:
            raise ValueError("quantity must be non-negative")
        if item_id in self.items:
            raise KeyError(f"duplicate item_id: {item_id}")
        item = TaskItem(item_id=item_id.strip(), title=title.strip(), quantity=quantity)
        self.items[item.item_id] = item
        return item

    def get_item(self, item_id: str) -> Optional[TaskItem]:
        return self.items.get(item_id)

    def complete_item(self, item_id: str) -> TaskItem:
        item = self.items[item_id]
        item.completed = True
        return item

    def remove_item(self, item_id: str) -> bool:
        return self.items.pop(item_id, None) is not None

    def pending_items(self) -> List[TaskItem]:
        return [item for item in self.items.values() if not item.completed]

    def total_quantity(self) -> int:
        return sum(item.quantity for item in self.items.values())
