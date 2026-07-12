from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

from investment_plot.exporters import export_excel, export_powerpoint
from investment_plot.models import LayoutMachine, Machine


class ExporterTests(unittest.TestCase):
    def setUp(self) -> None:
        machine = Machine.create(
            area="AOI/AXI",
            capex_number="CAPEX-002",
            name="Export Machine",
            model="EX-1",
            dimension="1200X900MM",
            image_path=Path("missing.png"),
            budget_price="USD 125,000",
            machine_leadtime="16 weeks",
            pr_number="PR-002",
            pr_price="USD 123,500",
            po_number="PO-002",
            etd="2026-08-01",
            eta="2026-09-10",
            shipment_mode="Sea",
            latest_status="PO released",
        )
        self.item = LayoutMachine(
            machine=machine,
            x=24,
            y=44,
            row=1,
            column=1,
            line_name="Line 1",
        )

    def test_excel_template_receives_tracking_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "machine_list.xlsx"
            export_excel([self.item], output, "Export Test")

            workbook = load_workbook(output, data_only=False)
            sheet = workbook.active
            expected = {
                "G5": "USD 125,000",
                "H5": "16 weeks",
                "K5": "PR-002",
                "L5": "USD 123,500",
                "M5": "PO-002",
                "N5": "2026-08-01",
                "O5": "2026-09-10",
                "P5": "Sea",
                "Q5": "PO released",
            }
            self.assertTrue(all(sheet[cell].value == value for cell, value in expected.items()))
            workbook.close()

    def test_powerpoint_export_creates_a_file_without_machine_image(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "layout.pptx"
            export_powerpoint([self.item], output, "Export Test")
            self.assertTrue(output.exists())
            self.assertGreater(output.stat().st_size, 0)
