"""CLI entrypoint for app_project."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .ledger import Ledger
from .storage import load_ledger, save_ledger


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="app_project", description="Task & inventory ledger CLI")
    parser.add_argument("--file", required=True, help="Path to ledger JSON file")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a new item")
    add_p.add_argument("--id", required=True, dest="item_id")
    add_p.add_argument("--title", required=True)
    add_p.add_argument("--qty", type=int, default=1)

    done_p = sub.add_parser("complete", help="Mark an item as completed")
    done_p.add_argument("--id", required=True, dest="item_id")

    sub.add_parser("list", help="List items as JSON")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        ledger = load_ledger(args.file)
    except FileNotFoundError:
        ledger = Ledger()

    try:
        if args.command == "add":
            item = ledger.add_item(args.item_id, args.title, args.qty)
            save_ledger(ledger, args.file)
            print(json.dumps({"status": "added", "item_id": item.item_id}))
        elif args.command == "complete":
            item = ledger.complete_item(args.item_id)
            save_ledger(ledger, args.file)
            print(json.dumps({"status": "completed", "item_id": item.item_id}))
        elif args.command == "list":
            rows = [
                {
                    "item_id": i.item_id,
                    "title": i.title,
                    "quantity": i.quantity,
                    "completed": i.completed,
                }
                for i in ledger.items.values()
            ]
            print(json.dumps(rows, indent=2))
    except (ValueError, KeyError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
