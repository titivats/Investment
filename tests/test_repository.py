from __future__ import annotations

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from investment_plot.models import LayoutMachine, Machine
from investment_plot.repository import MachineRepository


class MachineRepositoryTests(unittest.TestCase):
    def test_legacy_schema_migrates_and_round_trips_all_machine_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "legacy.sqlite3"
            self._create_legacy_database(db_path)
            repository = MachineRepository(db_path)

            legacy = repository.list_machines()[0]
            self.assertEqual(legacy.budget_price, "")
            self.assertEqual(legacy.latest_status, "")

            machine = self._machine()
            repository.add_machine(machine)
            loaded = next(item for item in repository.list_machines() if item.id == machine.id)
            self.assertEqual(loaded.pr_number, "PR-001")
            self.assertEqual(loaded.shipment_mode, "Sea")

            loaded.latest_status = "In transit"
            repository.update_machine(loaded)
            updated = next(item for item in repository.list_machines() if item.id == machine.id)
            self.assertEqual(updated.latest_status, "In transit")

    def test_recipe_round_trip_preserves_line_and_position(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repository = MachineRepository(Path(temp_dir) / "recipes.sqlite3")
            machine = self._machine()
            repository.add_machine(machine)
            item = LayoutMachine(
                machine=machine,
                x=268,
                y=380,
                row=2,
                column=2,
                line_name="Line 2",
            )

            repository.save_recipe("Test Recipe", [item])
            loaded = repository.load_recipe("Test Recipe", {machine.id: machine})

            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].line_name, "Line 2")
            self.assertEqual((loaded[0].row, loaded[0].column), (2, 2))
            self.assertEqual((loaded[0].x, loaded[0].y), (268, 380))

    @staticmethod
    def _machine() -> Machine:
        return Machine.create(
            area="SMT",
            capex_number="CAPEX-001",
            name="Test Machine",
            model="TM-1",
            dimension="1000X800MM",
            image_path=Path("test.png"),
            budget_price="USD 100,000",
            machine_leadtime="12 weeks",
            pr_number="PR-001",
            pr_price="USD 98,000",
            po_number="PO-001",
            etd="2026-08-01",
            eta="2026-09-01",
            shipment_mode="Sea",
            latest_status="PO released",
        )

    @staticmethod
    def _create_legacy_database(db_path: Path) -> None:
        with closing(sqlite3.connect(db_path)) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE machines (
                        id TEXT PRIMARY KEY,
                        area TEXT NOT NULL,
                        capex_number TEXT NOT NULL DEFAULT 'FY27-2125-CB-XX',
                        name TEXT NOT NULL,
                        model TEXT NOT NULL,
                        dimension TEXT NOT NULL,
                        image_path TEXT NOT NULL,
                        layout_row INTEGER,
                        layout_column INTEGER,
                        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
                connection.execute(
                    """
                    INSERT INTO machines (id, area, name, model, dimension, image_path)
                    VALUES ('legacy', 'SMT', 'Legacy', 'L-1', '1X1MM', 'legacy.png')
                    """
                )
