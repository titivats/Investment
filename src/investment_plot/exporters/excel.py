from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from investment_plot.config import EXAMPLE_TEMPLATE, PROJECT_ROOT
from investment_plot.exporters.common import find_template, group_layout_items_by_line
from investment_plot.models import LayoutMachine


HEADERS = (
    "Item",
    "CAPEX Number",
    "Operation",
    "Machine description",
    "Quantity",
    "Budget Price",
    "Machine leadtime",
    "Row",
    "Column",
    "PR Number",
    "PR Price",
    "PO Number",
    "ETD",
    "ETA",
    "Shipment mode",
    "Latest Status",
)
SECTION_CAPACITY = 16


def export_excel(items: list[LayoutMachine], output_path: Path, recipe_name: str = "") -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    line_groups = group_layout_items_by_line(items) or [("Machine Layout", [])]
    template = find_template(
        "*.xlsx",
        [EXAMPLE_TEMPLATE.parent, PROJECT_ROOT / "Template_Excel"],
    )

    if template:
        workbook = load_workbook(template)
        sheet = workbook.active
        for extra_sheet in list(workbook.worksheets):
            if extra_sheet is not sheet:
                workbook.remove(extra_sheet)
        _prepare_example_sheet(sheet, line_groups, recipe_name)
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Machine List"
        _prepare_plain_sheet(sheet, line_groups, recipe_name)

    _normalize_column_widths(sheet)
    workbook.active = 0
    workbook.save(output_path)
    return output_path


def _prepare_example_sheet(
    sheet: Worksheet,
    line_groups: list[tuple[str, list[LayoutMachine]]],
    recipe_name: str = "",
) -> None:
    """Repeat the template's first styled section vertically for each line."""
    source_title_row = 3
    source_header_row = 4
    source_data_row = 5
    source_total_row = 21
    last_column = 17

    for merged_range in list(sheet.merged_cells.ranges):
        sheet.unmerge_cells(str(merged_range))
    if sheet.max_row > source_total_row:
        sheet.delete_rows(
            source_total_row + 1,
            sheet.max_row - source_total_row,
        )
    _insert_layout_columns(sheet, source_total_row)

    title_style = _capture_row_style(sheet, source_title_row, last_column)
    header_style = _capture_row_style(sheet, source_header_row, last_column)
    data_style = _capture_row_style(sheet, source_data_row, last_column)
    total_style = _capture_row_style(sheet, source_total_row, last_column)
    sheet.delete_rows(source_title_row, sheet.max_row - source_title_row + 1)

    total_rows: list[int] = []
    title_row = source_title_row
    for line_name, items in line_groups:
        ordered_items = sorted(items, key=lambda item: (item.row, item.column))
        header_row = title_row + 1
        first_data_row = title_row + 2
        capacity = max(SECTION_CAPACITY, len(ordered_items))
        total_row = first_data_row + capacity

        _apply_row_style(sheet, title_row, title_style)
        _apply_row_style(sheet, header_row, header_style)
        for row in range(first_data_row, total_row):
            _apply_row_style(sheet, row, data_style)
        _apply_row_style(sheet, total_row, total_style)

        sheet.merge_cells(
            start_row=title_row,
            start_column=2,
            end_row=title_row,
            end_column=4,
        )
        sheet.cell(row=title_row, column=2, value=line_name or "Machine Layout")
        sheet.cell(
            row=title_row,
            column=5,
            value=(
                f"Recipe: {recipe_name.strip()}"
                if recipe_name.strip()
                else "Machines selected from layout"
            ),
        )
        for column, header in enumerate(HEADERS, start=2):
            sheet.cell(row=header_row, column=column, value=header)

        for item_number, item in enumerate(ordered_items, start=1):
            row = first_data_row + item_number - 1
            for column, value in enumerate(_item_values(item, item_number), start=2):
                sheet.cell(row=row, column=column, value=value)

        last_data_row = total_row - 1
        sheet.cell(row=total_row, column=5, value="Total Machines")
        sheet.cell(
            row=total_row,
            column=6,
            value=f"=SUM(F{first_data_row}:F{last_data_row})",
        )
        sheet.cell(
            row=total_row,
            column=7,
            value=f"=SUM(G{first_data_row}:G{last_data_row})",
        )
        sheet.cell(
            row=total_row,
            column=12,
            value=f"=SUM(L{first_data_row}:L{last_data_row})",
        )
        total_rows.append(total_row)

        spacer_row = total_row + 1
        sheet.row_dimensions[spacer_row].height = 8
        title_row = spacer_row + 1

    sheet["G2"] = "Total Investment"
    sheet["H2"] = f"=SUM({','.join(f'G{row}' for row in total_rows)})"
    sheet.sheet_view.showGridLines = False
    sheet.freeze_panes = "B5"
    sheet.print_area = f"B2:Q{total_rows[-1]}"
    workbook = sheet.parent
    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True


def _prepare_plain_sheet(
    sheet: Worksheet,
    line_groups: list[tuple[str, list[LayoutMachine]]],
    recipe_name: str = "",
) -> None:
    title_row = 3
    total_rows: list[int] = []
    for line_name, items in line_groups:
        ordered_items = sorted(items, key=lambda item: (item.row, item.column))
        header_row = title_row + 1
        first_data_row = title_row + 2
        capacity = max(SECTION_CAPACITY, len(ordered_items))
        total_row = first_data_row + capacity

        sheet.merge_cells(
            start_row=title_row,
            start_column=2,
            end_row=title_row,
            end_column=4,
        )
        title_cell = sheet.cell(row=title_row, column=2, value=line_name)
        title_cell.font = Font(size=12, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill("solid", fgColor="244F82")
        title_cell.alignment = Alignment(vertical="center")
        sheet.cell(
            row=title_row,
            column=5,
            value=(f"Recipe: {recipe_name.strip()}" if recipe_name.strip() else ""),
        )
        for column, header in enumerate(HEADERS, start=2):
            cell = sheet.cell(row=header_row, column=column, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="3E6EA8")

        for item_number, item in enumerate(ordered_items, start=1):
            row = first_data_row + item_number - 1
            for column, value in enumerate(_item_values(item, item_number), start=2):
                sheet.cell(row=row, column=column, value=value)

        last_data_row = total_row - 1
        sheet.cell(row=total_row, column=5, value="Total Machines").font = Font(bold=True)
        sheet.cell(
            row=total_row,
            column=6,
            value=f"=SUM(F{first_data_row}:F{last_data_row})",
        ).font = Font(bold=True)
        sheet.cell(
            row=total_row,
            column=7,
            value=f"=SUM(G{first_data_row}:G{last_data_row})",
        ).font = Font(bold=True)
        sheet.cell(
            row=total_row,
            column=12,
            value=f"=SUM(L{first_data_row}:L{last_data_row})",
        ).font = Font(bold=True)
        total_rows.append(total_row)
        title_row = total_row + 2

    sheet["G2"] = "Total Investment"
    sheet["G2"].font = Font(bold=True)
    sheet["H2"] = f"=SUM({','.join(f'G{row}' for row in total_rows)})"
    sheet.freeze_panes = "B5"
    sheet.sheet_view.showGridLines = False
    sheet.print_area = f"B2:Q{total_rows[-1]}"


def _item_values(item: LayoutMachine, item_number: int) -> tuple[object, ...]:
    machine = item.machine
    return (
        item_number,
        machine.capex_number,
        machine.name,
        _machine_description(item),
        1,
        machine.budget_price,
        machine.machine_leadtime,
        item.row,
        item.column,
        machine.pr_number,
        machine.pr_price,
        machine.po_number,
        machine.etd,
        machine.eta,
        machine.shipment_mode,
        machine.latest_status,
    )


def _capture_row_style(
    sheet: Worksheet,
    row: int,
    last_column: int,
) -> tuple[float | None, tuple[object, ...]]:
    styles = tuple(
        copy(sheet.cell(row=row, column=column)._style)
        for column in range(1, last_column + 1)
    )
    return sheet.row_dimensions[row].height, styles


def _apply_row_style(
    sheet: Worksheet,
    row: int,
    row_template: tuple[float | None, tuple[object, ...]],
) -> None:
    height, styles = row_template
    sheet.row_dimensions[row].height = height
    for column, style in enumerate(styles, start=1):
        sheet.cell(row=row, column=column)._style = copy(style)


def _normalize_column_widths(sheet: Worksheet) -> None:
    for column in range(1, sheet.max_column + 1):
        column_letter = get_column_letter(column)
        current_width = sheet.column_dimensions[column_letter].width or 0
        sheet.column_dimensions[column_letter].width = max(14, current_width)


def _insert_layout_columns(sheet: Worksheet, last_row: int) -> None:
    """Move the template's tracking columns so Row and Column stay visible."""
    source_start = 9
    source_end = 15
    for row in range(1, last_row + 1):
        for column in range(source_end, source_start - 1, -1):
            source = sheet.cell(row=row, column=column)
            target = sheet.cell(row=row, column=column + 2)
            target.value = source.value
            if source.has_style:
                target._style = copy(source._style)
            target.number_format = source.number_format
            target.alignment = copy(source.alignment)
            source.value = None

    for column in range(source_start, source_end + 1):
        old_width = sheet.column_dimensions[get_column_letter(column)].width
        sheet.column_dimensions[get_column_letter(column + 2)].width = old_width
    sheet.column_dimensions["I"].width = 9
    sheet.column_dimensions["J"].width = 10


def _machine_description(item: LayoutMachine) -> str:
    machine = item.machine
    return (
        f"Area: {machine.area} | Model: {machine.model} | "
        f"Dimension: {machine.dimension}"
    )
