from __future__ import annotations

from pathlib import Path

from investment_plot.models import LayoutMachine


def find_template(pattern: str, folders: list[Path]) -> Path | None:
    for folder in folders:
        if folder.exists():
            matches = sorted(folder.glob(pattern))
            if matches:
                return matches[0]
    return None


def group_layout_items_by_line(
    items: list[LayoutMachine],
) -> list[tuple[str, list[LayoutMachine]]]:
    """Return layout items grouped in visual line order and column order."""
    groups: dict[str, list[LayoutMachine]] = {}
    for item in sorted(items, key=lambda layout_item: (layout_item.row, layout_item.column)):
        line_name = item.line_name.strip() or "Line 1"
        groups.setdefault(line_name, []).append(item)
    return list(groups.items())
