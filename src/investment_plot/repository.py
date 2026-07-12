from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from investment_plot.models import LayoutMachine, Machine


class MachineRepository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    def _init_db(self) -> None:
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS machines (
                        id TEXT PRIMARY KEY,
                        area TEXT NOT NULL,
                        capex_number TEXT NOT NULL DEFAULT 'FY27-2125-CB-XX',
                        name TEXT NOT NULL,
                        model TEXT NOT NULL,
                        dimension TEXT NOT NULL,
                        image_path TEXT NOT NULL,
                        budget_price TEXT NOT NULL DEFAULT '',
                        machine_leadtime TEXT NOT NULL DEFAULT '',
                        pr_number TEXT NOT NULL DEFAULT '',
                        pr_price TEXT NOT NULL DEFAULT '',
                        po_number TEXT NOT NULL DEFAULT '',
                        etd TEXT NOT NULL DEFAULT '',
                        eta TEXT NOT NULL DEFAULT '',
                        shipment_mode TEXT NOT NULL DEFAULT '',
                        latest_status TEXT NOT NULL DEFAULT '',
                        layout_row INTEGER,
                        layout_column INTEGER,
                        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
                columns = {
                    row[1] for row in connection.execute("PRAGMA table_info(machines)")
                }
                if "capex_number" not in columns:
                    connection.execute(
                        "ALTER TABLE machines ADD COLUMN capex_number "
                        "TEXT NOT NULL DEFAULT 'FY27-2125-CB-XX'"
                    )
                if "layout_row" not in columns:
                    connection.execute("ALTER TABLE machines ADD COLUMN layout_row INTEGER")
                if "layout_column" not in columns:
                    connection.execute("ALTER TABLE machines ADD COLUMN layout_column INTEGER")
                tracking_columns = {
                    "budget_price": "TEXT NOT NULL DEFAULT ''",
                    "machine_leadtime": "TEXT NOT NULL DEFAULT ''",
                    "pr_number": "TEXT NOT NULL DEFAULT ''",
                    "pr_price": "TEXT NOT NULL DEFAULT ''",
                    "po_number": "TEXT NOT NULL DEFAULT ''",
                    "etd": "TEXT NOT NULL DEFAULT ''",
                    "eta": "TEXT NOT NULL DEFAULT ''",
                    "shipment_mode": "TEXT NOT NULL DEFAULT ''",
                    "latest_status": "TEXT NOT NULL DEFAULT ''",
                }
                for column_name, declaration in tracking_columns.items():
                    if column_name not in columns:
                        connection.execute(
                            f"ALTER TABLE machines ADD COLUMN {column_name} {declaration}"
                        )
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS recipes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS recipe_items (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        recipe_id INTEGER NOT NULL,
                        machine_id TEXT NOT NULL,
                        layout_row INTEGER NOT NULL,
                        layout_column INTEGER NOT NULL,
                        line_name TEXT NOT NULL DEFAULT 'Line 1',
                        x REAL NOT NULL,
                        y REAL NOT NULL,
                        FOREIGN KEY(recipe_id) REFERENCES recipes(id),
                        FOREIGN KEY(machine_id) REFERENCES machines(id)
                    )
                    """
                )
                recipe_item_columns = {
                    row[1] for row in connection.execute("PRAGMA table_info(recipe_items)")
                }
                if "line_name" not in recipe_item_columns:
                    connection.execute(
                        "ALTER TABLE recipe_items ADD COLUMN line_name "
                        "TEXT NOT NULL DEFAULT 'Line 1'"
                    )

    def list_machines(self) -> list[Machine]:
        with closing(self._connect()) as connection:
            with connection:
                rows = connection.execute(
                    """
                    SELECT id, area, capex_number, name, model, dimension, image_path,
                           budget_price, machine_leadtime, pr_number, pr_price,
                           po_number, etd, eta, shipment_mode, latest_status,
                           layout_row, layout_column
                    FROM machines
                    ORDER BY created_at DESC, name ASC
                    """
                ).fetchall()
        return [
            Machine(
                id=row["id"],
                area=row["area"],
                capex_number=row["capex_number"],
                name=row["name"],
                model=row["model"],
                dimension=row["dimension"],
                image_path=Path(row["image_path"]),
                budget_price=row["budget_price"],
                machine_leadtime=row["machine_leadtime"],
                pr_number=row["pr_number"],
                pr_price=row["pr_price"],
                po_number=row["po_number"],
                etd=row["etd"],
                eta=row["eta"],
                shipment_mode=row["shipment_mode"],
                latest_status=row["latest_status"],
                layout_row=row["layout_row"],
                layout_column=row["layout_column"],
            )
            for row in rows
        ]

    def add_machine(self, machine: Machine) -> None:
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO machines (
                        id, area, capex_number, name, model, dimension, image_path,
                        budget_price, machine_leadtime, pr_number, pr_price,
                        po_number, etd, eta, shipment_mode, latest_status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        machine.id,
                        machine.area,
                        machine.capex_number,
                        machine.name,
                        machine.model,
                        machine.dimension,
                        str(machine.image_path),
                        machine.budget_price,
                        machine.machine_leadtime,
                        machine.pr_number,
                        machine.pr_price,
                        machine.po_number,
                        machine.etd,
                        machine.eta,
                        machine.shipment_mode,
                        machine.latest_status,
                    ),
                )

    def update_machine(self, machine: Machine) -> None:
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    UPDATE machines
                    SET area = ?, capex_number = ?, name = ?, model = ?,
                        dimension = ?, image_path = ?, budget_price = ?,
                        machine_leadtime = ?, pr_number = ?, pr_price = ?,
                        po_number = ?, etd = ?, eta = ?, shipment_mode = ?,
                        latest_status = ?
                    WHERE id = ?
                    """,
                    (
                        machine.area,
                        machine.capex_number,
                        machine.name,
                        machine.model,
                        machine.dimension,
                        str(machine.image_path),
                        machine.budget_price,
                        machine.machine_leadtime,
                        machine.pr_number,
                        machine.pr_price,
                        machine.po_number,
                        machine.etd,
                        machine.eta,
                        machine.shipment_mode,
                        machine.latest_status,
                        machine.id,
                    ),
                )

    def sync_layout_positions(self, items: list[LayoutMachine]) -> None:
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    "UPDATE machines SET layout_row = NULL, layout_column = NULL"
                )
                for item in items:
                    connection.execute(
                        """
                        UPDATE machines
                        SET layout_row = ?, layout_column = ?
                        WHERE id = ?
                        """,
                        (item.row, item.column, item.machine.id),
                    )

    def save_recipe(self, name: str, items: list[LayoutMachine]) -> None:
        recipe_name = name.strip()
        if not recipe_name:
            raise ValueError("Recipe name is required")
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO recipes (name) VALUES (?)
                    ON CONFLICT(name) DO UPDATE SET updated_at = CURRENT_TIMESTAMP
                    """,
                    (recipe_name,),
                )
                recipe_id = connection.execute(
                    "SELECT id FROM recipes WHERE name = ?", (recipe_name,)
                ).fetchone()[0]
                connection.execute("DELETE FROM recipe_items WHERE recipe_id = ?", (recipe_id,))
                for item in items:
                    connection.execute(
                        """
                        INSERT INTO recipe_items
                            (recipe_id, machine_id, layout_row, layout_column, line_name, x, y)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            recipe_id,
                            item.machine.id,
                            item.row,
                            item.column,
                            item.line_name,
                            item.x,
                            item.y,
                        ),
                    )

    def list_recipes(self) -> list[str]:
        with closing(self._connect()) as connection:
            return [
                row[0]
                for row in connection.execute(
                    "SELECT name FROM recipes ORDER BY updated_at DESC, name ASC"
                ).fetchall()
            ]

    def load_recipe(self, name: str, machines: dict[str, Machine]) -> list[LayoutMachine]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT ri.machine_id, ri.layout_row, ri.layout_column, ri.line_name, ri.x, ri.y
                FROM recipe_items ri
                JOIN recipes r ON r.id = ri.recipe_id
                WHERE r.name = ?
                ORDER BY ri.layout_row, ri.layout_column
                """,
                (name,),
            ).fetchall()
        return [
            LayoutMachine(
                machine=machines[row["machine_id"]],
                x=row["x"],
                y=row["y"],
                row=row["layout_row"],
                column=row["layout_column"],
                line_name=row["line_name"],
            )
            for row in rows
            if row["machine_id"] in machines
        ]
