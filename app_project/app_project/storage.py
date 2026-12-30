"""JSON persistence helpers for Ledger."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Union

from .ledger import Ledger, TaskItem


def save_ledger(ledger: Ledger, path: Union[str, Path]) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "items": [
            {
                "item_id": item.item_id,
                "title": item.title,
                "quantity": item.quantity,
                "completed": item.completed,
            }
            for item in ledger.items.values()
        ]
    }
    target.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return target


def load_ledger(path: Union[str, Path]) -> Ledger:
    target = Path(path)
    data = json.loads(target.read_text(encoding="utf-8"))
    ledger = Ledger()
    for entry in data.get("items", []):
        item = TaskItem(
            item_id=entry["item_id"],
            title=entry["title"],
            quantity=int(entry.get("quantity", 1)),
            completed=bool(entry.get("completed", False)),
        )
        ledger.items[item.item_id] = item
    return ledger
