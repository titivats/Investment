from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter

from investment_plot.config import EXAMPLE_TEMPLATE, PROJECT_ROOT
from investment_plot.exporters.common import find_template
from investment_plot.models import LayoutMachine


def export_excel(items: list[LayoutMachine], output_path: Path, recipe_name: str = "") -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    template = find_template(
        "*.xlsx",
        [EXAMPLE_TEMPLATE.parent, PROJECT_ROOT / "Template_Excel"],
    )
    if template:
        workbook = load_workbook(template)
        sheet = workbook.active
        _prepare_example_sheet(sheet, items, recipe_name)
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Machine List"

        headers = [
            "No.",
            "CAPEX Number",
            "Operation",
            "Machine description",
            "Quantity",
            "Budget Price",
            "Machine leadtime",
            "PR Number",
            "PR Price",
            "PO Number",
            "ETD",
            "ETA",
            "Shipment mode",
            "Latest Status",
            "Row",
            "Column",
        ]
        for col, value in enumerate(headers, start=1):
            sheet.cell(row=1, column=col, value=value)

        ordered_items = sorted(items, key=lambda row: (row.row, row.column))
        for index, item in enumerate(ordered_items, start=1):
            machine = item.machine
            values = [
                index,
                machine.capex_number,
                machine.name,
                _machine_description(item),
                1,
                machine.budget_price,
                machine.machine_leadtime,
                machine.pr_number,
                machine.pr_price,
                machine.po_number,
                machine.etd,
                machine.eta,
                machine.shipment_mode,
                machine.latest_status,
                item.row,
                item.column,
            ]
            excel_row = index + 1
            for col, value in enumerate(values, start=1):
                sheet.cell(row=excel_row, column=col, value=value)

    for col in range(1, sheet.max_column + 1):
        column_letter = sheet.cell(row=1, column=col).column_letter
        current_width = sheet.column_dimensions[column_letter].width or 0
        sheet.column_dimensions[column_letter].width = max(14, current_width)

    workbook.save(output_path)
    return output_path


def _prepare_example_sheet(
    sheet,
    items: list[LayoutMachine],
    recipe_name: str = "",
) -> None:  # type: ignore[no-untyped-def]
    """Reuse the example's first styled section as the exported machine list."""
    section_title_row = 3
    header_row = 4
    first_data_row = 5
    total_row = 21

    # Remove the example's additional sections so sample machines never leak into the export.
    for merged_range in list(sheet.merged_cells.ranges):
        if merged_range.min_row > total_row:
            sheet.unmerge_cells(str(merged_range))
    if sheet.max_row > total_row:
        sheet.delete_rows(total_row + 1, sheet.max_row - total_row)
    _insert_layout_columns(sheet, total_row)

    line_names = []
    for item in items:
        if item.line_name not in line_names:
            line_names.append(item.line_name)
    sheet["B3"] = " / ".join(line_names) or "Machine Layout"
    sheet["E3"] = (
        f"Recipe: {recipe_name.strip()}"
        if recipe_name.strip()
        else "Machines selected from layout"
    )
    sheet["B4"] = "Item"
    sheet["C4"] = "CAPEX Number"
    sheet["D4"] = "Operation"
    sheet["E4"] = "Machine description"
    sheet["F4"] = "Quantity"
    sheet["G4"] = "Budget Price"
    sheet["H4"] = "Machine leadtime"
    sheet["I4"] = "Row"
    sheet["J4"] = "Column"
    sheet["K4"] = "PR Number"
    sheet["L4"] = "PR Price"
    sheet["M4"] = "PO Number"
    sheet["N4"] = "ETD"
    sheet["O4"] = "ETA"
    sheet["P4"] = "Shipment mode"
    sheet["Q4"] = "Latest Status"

    ordered_items = sorted(items, key=lambda row: (row.row, row.column))
    required_rows = first_data_row + max(0, len(ordered_items) - 16)
    if required_rows > total_row - 1:
        extra_rows = required_rows - (total_row - 1)
        sheet.insert_rows(total_row, extra_rows)
        for row in range(total_row, total_row + extra_rows):
            _copy_row_style(sheet, row - 1, row)
        total_row += extra_rows

    # Clear all example values while retaining the example's formatting.
    for row in range(first_data_row, total_row):
        for col in range(1, 18):
            sheet.cell(row=row, column=col).value = None

    for index, item in enumerate(ordered_items, start=1):
        row = first_data_row + index - 1
        machine = item.machine
        sheet.cell(row=row, column=2, value=index)
        sheet.cell(row=row, column=3, value=machine.capex_number)
        sheet.cell(row=row, column=4, value=machine.name)
        sheet.cell(
            row=row,
            column=5,
            value=_machine_description(item),
        )
        sheet.cell(row=row, column=6, value=1)
        sheet.cell(row=row, column=7, value=machine.budget_price)
        sheet.cell(row=row, column=8, value=machine.machine_leadtime)
        sheet.cell(row=row, column=9, value=item.row)
        sheet.cell(row=row, column=10, value=item.column)
        sheet.cell(row=row, column=11, value=machine.pr_number)
        sheet.cell(row=row, column=12, value=machine.pr_price)
        sheet.cell(row=row, column=13, value=machine.po_number)
        sheet.cell(row=row, column=14, value=machine.etd)
        sheet.cell(row=row, column=15, value=machine.eta)
        sheet.cell(row=row, column=16, value=machine.shipment_mode)
        sheet.cell(row=row, column=17, value=machine.latest_status)

    sheet.cell(row=total_row, column=2, value=None)
    sheet.cell(row=total_row, column=5, value="Total Machines")
    sheet.cell(row=total_row, column=6, value=f"=SUM(F{first_data_row}:F{total_row - 1})")
    sheet.cell(row=total_row, column=7, value=None)
    sheet.cell(row=total_row, column=12, value=None)
    sheet.sheet_view.showGridLines = False
    workbook = sheet.parent
    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True


def _insert_layout_columns(sheet, last_row: int) -> None:  # type: ignore[no-untyped-def]
    """Move the template's tracking columns so Row and Column stay visible."""
    source_start = 9  # I:O contains PR and logistics fields in the template.
    source_end = 15
    for row in range(1, last_row + 1):
        for col in range(source_end, source_start - 1, -1):
            source = sheet.cell(row=row, column=col)
            target = sheet.cell(row=row, column=col + 2)
            target.value = source.value
            if source.has_style:
                target._style = copy(source._style)
            target.number_format = source.number_format
            target.alignment = copy(source.alignment)
            source.value = None

    for col in range(source_start, source_end + 1):
        old_width = sheet.column_dimensions[get_column_letter(col)].width
        sheet.column_dimensions[get_column_letter(col + 2)].width = old_width
    sheet.column_dimensions["I"].width = 9
    sheet.column_dimensions["J"].width = 10


def _copy_row_style(
    sheet,
    source_row: int,
    target_row: int,
) -> None:  # type: ignore[no-untyped-def]
    sheet.row_dimensions[target_row].height = sheet.row_dimensions[source_row].height
    for col in range(1, sheet.max_column + 1):
        source = sheet.cell(row=source_row, column=col)
        target = sheet.cell(row=target_row, column=col)
        if source.has_style:
            target._style = copy(source._style)
        if source.number_format:
            target.number_format = source.number_format
        if source.alignment:
            target.alignment = copy(source.alignment)


def _machine_description(item: LayoutMachine) -> str:
    machine = item.machine
    return (
        f"Line: {item.line_name} | Area: {machine.area} | "
        f"Model: {machine.model} | Dimension: {machine.dimension}"
    )
