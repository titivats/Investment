from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook
from pptx import Presentation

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

    @staticmethod
    def _make_item(
        operation: str,
        line_name: str,
        row: int,
        column: int,
    ) -> LayoutMachine:
        machine = Machine.create(
            area="SMT",
            capex_number=f"CAPEX-{row}-{column}",
            name=operation,
            model=f"MODEL-{row}-{column}",
            dimension="1000X800MM",
            image_path=Path("missing.png"),
        )
        return LayoutMachine(
            machine=machine,
            x=24 + (column - 1) * 244,
            y=44 + (row - 1) * 336,
            row=row,
            column=column,
            line_name=line_name,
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

    def test_excel_stacks_line_sections_in_one_sheet_and_resets_items(self) -> None:
        line_1_item_2 = self._make_item("Line 1 Machine 2", "Line 1", 1, 2)
        line_2_item_1 = self._make_item("Line 2 Machine 1", "Line 2", 2, 1)

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "grouped_machine_list.xlsx"
            export_excel(
                [line_2_item_1, line_1_item_2, self.item],
                output,
                "Grouped Export",
            )

            workbook = load_workbook(output, data_only=False)
            self.assertEqual(workbook.sheetnames, ["Machine list"])
            sheet = workbook.active
            self.assertEqual(sheet["B3"].value, "Line 1")
            self.assertEqual(sheet["B23"].value, "Line 2")
            self.assertEqual(
                [sheet["B5"].value, sheet["B6"].value],
                [1, 2],
            )
            self.assertEqual(sheet["B25"].value, 1)
            self.assertIsNone(sheet["B26"].value)
            self.assertEqual(sheet["D6"].value, "Line 1 Machine 2")
            self.assertEqual(sheet["D25"].value, "Line 2 Machine 1")
            self.assertEqual(sheet["H2"].value, "=SUM(G21,G41)")
            self.assertEqual(sheet["B4"].style_id, sheet["B24"].style_id)
            self.assertEqual(sheet["B5"].style_id, sheet["B25"].style_id)
            workbook.close()

    def test_powerpoint_creates_line_slides_and_resets_item_numbers(self) -> None:
        line_1_item_2 = self._make_item("Line 1 Machine 2", "Line 1", 1, 2)
        line_2_item_1 = self._make_item("Line 2 Machine 1", "Line 2", 2, 1)

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "grouped_layout.pptx"
            export_powerpoint(
                [line_2_item_1, line_1_item_2, self.item],
                output,
                "Grouped Export",
            )

            presentation = Presentation(output)
            self.assertEqual(len(presentation.slides), 2)
            line_1_text = _slide_text(presentation.slides[0])
            line_2_text = _slide_text(presentation.slides[1])
            self.assertIn("Line 1", line_1_text)
            self.assertIn("Item 1: Export Machine", line_1_text)
            self.assertIn("Item 2: Line 1 Machine 2", line_1_text)
            self.assertIn("Line 2", line_2_text)
            self.assertIn("Item 1: Line 2 Machine 1", line_2_text)
            self.assertNotIn("Item 2:", line_2_text)


def _slide_text(slide) -> str:  # type: ignore[no-untyped-def]
    return "\n".join(shape.text for shape in slide.shapes if hasattr(shape, "text_frame"))
