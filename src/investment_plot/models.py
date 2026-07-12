from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4


@dataclass(slots=True)
class Machine:
    id: str
    area: str
    name: str
    model: str
    dimension: str
    image_path: Path
    capex_number: str = "FY27-2125-CB-XX"
    budget_price: str = ""
    machine_leadtime: str = ""
    pr_number: str = ""
    pr_price: str = ""
    po_number: str = ""
    etd: str = ""
    eta: str = ""
    shipment_mode: str = ""
    latest_status: str = ""
    layout_row: int | None = None
    layout_column: int | None = None

    @classmethod
    def create(
        cls,
        area: str,
        name: str,
        model: str,
        dimension: str,
        image_path: Path,
        capex_number: str = "FY27-2125-CB-XX",
        budget_price: str = "",
        machine_leadtime: str = "",
        pr_number: str = "",
        pr_price: str = "",
        po_number: str = "",
        etd: str = "",
        eta: str = "",
        shipment_mode: str = "",
        latest_status: str = "",
    ) -> "Machine":
        return cls(
            id=str(uuid4()),
            area=area.strip(),
            name=name.strip(),
            model=model.strip(),
            dimension=dimension.strip(),
            image_path=image_path,
            capex_number=capex_number.strip() or "FY27-2125-CB-XX",
            budget_price=budget_price.strip(),
            machine_leadtime=machine_leadtime.strip(),
            pr_number=pr_number.strip(),
            pr_price=pr_price.strip(),
            po_number=po_number.strip(),
            etd=etd.strip(),
            eta=eta.strip(),
            shipment_mode=shipment_mode.strip(),
            latest_status=latest_status.strip(),
        )


@dataclass(slots=True)
class LayoutMachine:
    machine: Machine
    x: float
    y: float
    row: int
    column: int
    line_name: str = "Line 1"
