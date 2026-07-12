from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMAGE_DIR = PROJECT_ROOT / "Image_Machine"
EXPORT_DIR = PROJECT_ROOT / "exports"
EXCEL_EXPORT_DIR = EXPORT_DIR / "excel"
LAYOUT_EXPORT_DIR = EXPORT_DIR / "layout"
DB_PATH = PROJECT_ROOT / "investment_plot.sqlite3"
EXAMPLE_TEMPLATE = PROJECT_ROOT / "example_template" / "MC_List_Leo_Rev01.xlsx"

MACHINE_MIME = "application/x-investment-plot-machine"
CARD_WIDTH = 220
CARD_HEIGHT = 280
CARD_GAP = 24
BASELINE_Y = 44
LINE_TOP = 12
LINE_PITCH = CARD_HEIGHT + 56

MACHINE_AREAS = (
    "SMT",
    "BACKLINE",
    "AOI/AXI",
    "COATING",
    "ROBOTIC",
    "CLEANING M/C",
    "REWORK",
    "CONVEYOR",
)
