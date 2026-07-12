# Investment Plot

PySide6 desktop application for maintaining machine investment data, arranging
machines by production line, and exporting layouts to Excel or PowerPoint.

## Core Features

- SQLite-backed machine master data and procurement/logistics tracking.
- Basic, Procurement, and Logistics tabs in a fixed-height master-data panel.
- Drag-and-drop production layouts with multiple scrollable line lanes.
- Named recipes for saving and restoring machine placement.
- Styled Excel export with production-line sections stacked in one worksheet.
- PowerPoint export with separate, paginated slides and item numbering per line.

## Project Structure

```text
src/investment_plot/
  app.py                    Application bootstrap
  config.py                 Paths and layout constants
  models.py                 Domain data classes
  repository.py             SQLite schema, migrations, and queries
  exporters/
    common.py               Template lookup
    excel.py                Excel export
    powerpoint.py           PowerPoint export
  ui/
    canvas.py               Drag-and-drop scene and view
    card_renderer.py        Machine card bitmap rendering
    machine_list.py         Draggable machine library widget
    master_data_panel.py    Master-data tabs and form mapping
    workspace_panel.py      Responsive line/layout toolbar
    main_window.py          Application workflows and coordination
    styles.py               Qt stylesheet
tests/                      Repository, export, and UI regression tests
```

## Data

The primary database is `investment_plot.sqlite3` in the project root. Schema
migrations are additive, existing rows are preserved, and SQLite foreign keys
and a busy timeout are enabled on every connection.

Use Recipe Workflow to persist production layouts. Machine records, tracking
fields, recipes, and recipe items are all stored in SQLite.

## Run

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m pip install -e .
.\venv\Scripts\python.exe -m investment_plot
```

## Tests

```powershell
$env:QT_QPA_PLATFORM='offscreen'
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests use temporary databases and do not modify `investment_plot.sqlite3`.

## Output

- Excel: `exports/excel/`
- PowerPoint: `exports/layout/`
- Pre-refactor safety snapshots: `backups/`
