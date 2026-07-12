from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

from investment_plot.config import PROJECT_ROOT
from investment_plot.exporters.common import find_template
from investment_plot.models import LayoutMachine


def export_powerpoint(
    items: list[LayoutMachine],
    output_path: Path,
    recipe_name: str = "",
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    template = find_template(
        "*.pptx",
        [
            PROJECT_ROOT / "Template_PowerPoint",
            PROJECT_ROOT / "Template_Excel",
            PROJECT_ROOT,
        ],
    )

    presentation = Presentation(template) if template else Presentation()
    slide = presentation.slides[0] if presentation.slides else presentation.slides.add_slide(
        presentation.slide_layouts[6]
    )

    slide_width = presentation.slide_width
    slide_height = presentation.slide_height
    margin = Inches(0.45)
    title_box = slide.shapes.add_textbox(
        margin,
        Inches(0.15),
        slide_width - margin * 2,
        Inches(0.35),
    )
    title_frame = title_box.text_frame
    title_frame.text = recipe_name.strip() or "Machine Investment Layout"
    title_frame.paragraphs[0].font.size = Pt(18)
    title_frame.paragraphs[0].font.bold = True

    if not items:
        note = slide.shapes.add_textbox(margin, Inches(1.0), slide_width - margin * 2, Inches(0.5))
        note.text_frame.text = "No machines in layout."
        presentation.save(output_path)
        return output_path

    sorted_items = sorted(items, key=lambda item: (item.row, item.column))
    content_top = Inches(0.75)
    content_left = margin
    content_width = slide_width - margin * 2
    card_gap = Inches(0.12)
    available_width = content_width - card_gap * (len(items) - 1)
    card_width = max(Inches(1.25), min(Inches(2.0), available_width / len(items)))
    image_height = Inches(1.0)
    card_height = Inches(1.75)

    for index, item in enumerate(sorted_items):
        machine = item.machine
        left = content_left + index * (card_width + card_gap)
        top = content_top

        if machine.image_path.exists():
            slide.shapes.add_picture(
                str(machine.image_path),
                left,
                top,
                width=card_width,
                height=image_height,
            )

        text_box = slide.shapes.add_textbox(
            left,
            top + image_height + Inches(0.05),
            card_width,
            card_height,
        )
        frame = text_box.text_frame
        frame.word_wrap = True
        frame.margin_left = Inches(0.03)
        frame.margin_right = Inches(0.03)
        frame.text = f"Machine Area: {machine.area}"
        frame.paragraphs[0].font.size = Pt(9)
        frame.paragraphs[0].font.bold = True

        for text in [
            f"Line Name: {item.line_name}",
            f"Operation: {machine.name}",
            f"Machine description: {machine.model}",
            f"Dimension: {machine.dimension}",
            f"Row {item.row}, Column {item.column}",
        ]:
            paragraph = frame.add_paragraph()
            paragraph.text = text
            paragraph.font.size = Pt(7)

    presentation.save(output_path)
    return output_path
