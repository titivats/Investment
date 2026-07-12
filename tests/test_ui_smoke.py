from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from investment_plot.ui.main_window import MainWindow  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
