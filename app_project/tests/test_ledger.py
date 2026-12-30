"""Automated unit tests for ledger, storage, and CLI."""

import json
import tempfile
import unittest
from pathlib import Path

from app_project.cli import main as cli_main
from app_project.ledger import Ledger
from app_project.storage import load_ledger, save_ledger


class LedgerTests(unittest.TestCase):
    def test_add_complete_and_remove_items(self) -> None:
        ledger = Ledger()
        item = ledger.add_item("SKU-1", "USB Cable", quantity=3)
        self.assertEqual(item.quantity, 3)
        self.assertFalse(item.completed)
        self.assertEqual(ledger.total_quantity(), 3)

        ledger.complete_item("SKU-1")
        self.assertEqual(ledger.pending_items(), [])

        self.assertTrue(ledger.remove_item("SKU-1"))
        self.assertIsNone(ledger.get_item("SKU-1"))

    def test_validation_errors(self) -> None:
        ledger = Ledger()
        with self.assertRaises(ValueError):
            ledger.add_item("", "Valid", 1)
        with self.assertRaises(ValueError):
            ledger.add_item("ID-1", "  ", 1)
        with self.assertRaises(ValueError):
            ledger.add_item("ID-1", "Valid", -2)

        ledger.add_item("ID-1", "Valid", 1)
        with self.assertRaises(KeyError):
            ledger.add_item("ID-1", "Duplicate", 1)

    def test_save_and_load_roundtrip(self) -> None:
        ledger = Ledger()
        ledger.add_item("A1", "Notebook", 2)
        ledger.complete_item("A1")

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ledger.json"
            save_ledger(ledger, target)
            loaded = load_ledger(target)
            self.assertEqual(loaded.total_quantity(), 2)
            self.assertTrue(loaded.get_item("A1").completed)

    def test_cli_flow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger_path = str(Path(tmp) / "cli_ledger.json")
            self.assertEqual(cli_main(["--file", ledger_path, "add", "--id", "T1", "--title", "Ship", "--qty", "5"]), 0)
            self.assertEqual(cli_main(["--file", ledger_path, "complete", "--id", "T1"]), 0)
            data = json.loads(Path(ledger_path).read_text(encoding="utf-8"))
            self.assertTrue(data["items"][0]["completed"])


if __name__ == "__main__":
    unittest.main()
