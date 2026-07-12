from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from investment_plot.ui.main_window import MainWindow  # noqa: E402
from investment_plot.ui.widgets import DropdownComboBox  # noqa: E402


class MainWindowSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_master_tabs_and_second_line_vertical_scroll(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch(
                "investment_plot.ui.main_window.DB_PATH",
                Path(temp_dir) / "ui.sqlite3",
            ):
                window = MainWindow()
                window.resize(1280, 760)
                window.show()
                self.app.processEvents()

                self.assertEqual(window.master_panel.tabs.count(), 3)
                self.assertLessEqual(window.master_panel.height(), 196)

                window.workspace.set_line_name("Line 2")
                window.update_line()
                self.app.processEvents()

                scroll = window.layout_view.verticalScrollBar()
                self.assertTrue(scroll.isVisible())
                self.assertGreater(scroll.maximum(), 0)
                self.assertEqual(window.scene.sceneRect().height(), 704)
                window.close()

    def test_alignment_and_responsive_workspace_toolbar(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch(
                "investment_plot.ui.main_window.DB_PATH",
                Path(temp_dir) / "ui.sqlite3",
            ):
                window = MainWindow()
                window.resize(1536, 840)
                window.show()
                self.app.processEvents()

                self.assertFalse(window.workspace._compact)
                self.assertEqual(window.master_panel.height(), 188)
                self.assertEqual(window.recipe_panel.height(), 82)
                self.assertIsInstance(window.area_filter, DropdownComboBox)
                self.assertIsInstance(window.recipe_selector, DropdownComboBox)
                control_heights = {
                    window.recipe_name_input.height(),
                    window.recipe_selector.height(),
                    window.master_panel.area_input.height(),
                    window.master_panel.capex_input.height(),
                }
                self.assertEqual(len(control_heights), 1)
                self.assertTrue(34 <= control_heights.pop() <= 38)

                toolbar_controls = (
                    window.workspace.title,
                    window.workspace.line_name_input,
                    window.workspace.update_line_button,
                    window.workspace.edit_line_button,
                    window.workspace.cancel_line_button,
                    window.workspace.remove_line_button,
                    window.workspace.remove_selected_button,
                    window.workspace.export_powerpoint_button,
                    window.workspace.export_excel_button,
                )
                centers = [control.geometry().center().y() for control in toolbar_controls]
                self.assertLessEqual(max(centers) - min(centers), 1)
                self.assertEqual(window.workspace.update_line_button.text(), "Apply Line")
                self.assertEqual(window.workspace.remove_selected_button.text(), "Remove M/C")
                self.assertEqual(window.workspace.export_powerpoint_button.text(), "PowerPoint")
                self.assertLess(
                    window.workspace.remove_line_button.geometry().right(),
                    window.workspace.remove_selected_button.geometry().left(),
                )
                self.assertLess(
                    window.workspace.export_powerpoint_button.geometry().right(),
                    window.workspace.export_excel_button.geometry().left(),
                )
                self.assertLessEqual(
                    window.workspace.export_excel_button.geometry().right(),
                    window.workspace.width() - 16,
                )

                combo_image = window.area_filter.grab().toImage()
                self.assertEqual(
                    combo_image.pixelColor(12, combo_image.height() // 2).name(),
                    "#ffffff",
                )
                self.assertEqual(window.layout_view.horizontalScrollBar().value(), 0)
                self.assertIsNone(window.scene.selected_line_name)
                window.scene.select_line("Line 1")
                self.app.processEvents()
                self.assertEqual(window.scene.selected_line_name, "Line 1")
                self.assertTrue(window.workspace.remove_line_button.isEnabled())

                window.resize(1280, 760)
                self.app.processEvents()
                self.assertTrue(window.workspace._compact)
                self.assertEqual(window.workspace.update_line_button.text(), "Apply")
                self.assertEqual(window.workspace.export_powerpoint_button.text(), "PPTX")
                self.assertEqual(window.workspace.export_excel_button.text(), "XLSX")
                self.assertLessEqual(
                    window.workspace.export_excel_button.geometry().right(),
                    window.workspace.width() - 16,
                )
                window.close()


if __name__ == "__main__":
    unittest.main()
