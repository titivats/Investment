from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

from investment_plot.config import PROJECT_ROOT
from investment_plot.exporters.common import find_template, group_layout_items_by_line
from investment_plot.models import LayoutMachine


CARDS_PER_SLIDE = 8
CARD_COLUMNS = 4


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
    line_groups = group_layout_items_by_line(items) or [("Machine Layout", [])]

    first_slide = presentation.slides[0] if presentation.slides else None
    slide_index = 0
    for line_name, line_items in line_groups:
        numbered_items = list(enumerate(line_items, start=1))
        batches = _chunks(numbered_items, CARDS_PER_SLIDE) or [[]]
        for page_number, batch in enumerate(batches, start=1):
            if slide_index == 0 and first_slide is not None:
                slide = first_slide
            else:
                slide = presentation.slides.add_slide(_blank_layout(presentation))
            _render_line_slide(
                presentation,
                slide,
                line_name,
                line_items,
                batch,
                recipe_name,
                page_number,
                len(batches),
            )
            slide_index += 1

    presentation.save(output_path)
    return output_path


def _render_line_slide(
    presentation: Presentation,
    slide,
    line_name: str,
    line_items: list[LayoutMachine],
    batch: list[tuple[int, LayoutMachine]],
    recipe_name: str,
    page_number: int,
    page_count: int,
) -> None:  # type: ignore[no-untyped-def]
    slide_width = presentation.slide_width
    slide_height = presentation.slide_height
    margin = Inches(0.42)

    page_suffix = f" ({page_number}/{page_count})" if page_count > 1 else ""
    title_box = slide.shapes.add_textbox(
        margin,
        Inches(0.14),
        slide_width - margin * 2,
        Inches(0.34),
    )
    title_frame = title_box.text_frame
    title_frame.clear()
    title_paragraph = title_frame.paragraphs[0]
    title_paragraph.text = f"{line_name}{page_suffix}"
    title_paragraph.font.size = Pt(18)
    title_paragraph.font.bold = True
    title_paragraph.font.color.rgb = RGBColor(21, 61, 107)

    subtitle_box = slide.shapes.add_textbox(
        margin,
        Inches(0.48),
        slide_width - margin * 2,
        Inches(0.24),
    )
    subtitle = recipe_name.strip() or "Machine Investment Layout"
    subtitle = f"{subtitle} | {len(line_items)} machine(s)"
    subtitle_paragraph = subtitle_box.text_frame.paragraphs[0]
    subtitle_paragraph.text = subtitle
    subtitle_paragraph.font.size = Pt(8)
    subtitle_paragraph.font.color.rgb = RGBColor(93, 112, 130)

    if not batch:
        note = slide.shapes.add_textbox(
            margin,
            Inches(1.0),
            slide_width - margin * 2,
            Inches(0.5),
        )
        note_paragraph = note.text_frame.paragraphs[0]
        note_paragraph.text = "No machines in this line."
        note_paragraph.font.size = Pt(11)
        note_paragraph.font.color.rgb = RGBColor(93, 112, 130)
        return

    content_top = Inches(0.82)
    content_bottom = Inches(0.32)
    horizontal_gap = Inches(0.12)
    vertical_gap = Inches(0.14)
    content_width = slide_width - margin * 2
    content_height = slide_height - content_top - content_bottom
    card_width = int(
        (content_width - horizontal_gap * (CARD_COLUMNS - 1)) / CARD_COLUMNS
    )
    card_rows = 2
    card_height = int((content_height - vertical_gap * (card_rows - 1)) / card_rows)

    for batch_index, (item_number, item) in enumerate(batch):
        row, column = divmod(batch_index, CARD_COLUMNS)
        left = int(margin + column * (card_width + horizontal_gap))
        top = int(content_top + row * (card_height + vertical_gap))
        _add_machine_card(
            slide,
            item,
            item_number,
            left,
            top,
            card_width,
            card_height,
        )


def _add_machine_card(
    slide,
    item: LayoutMachine,
    item_number: int,
    left: int,
    top: int,
    width: int,
    height: int,
) -> None:  # type: ignore[no-untyped-def]
    machine = item.machine
    padding = Inches(0.07)
    image_height = int(height * 0.4)

    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = RGBColor(255, 255, 255)
    card.line.color.rgb = RGBColor(202, 214, 225)
    card.line.width = Pt(0.8)

    image_left = int(left + padding)
    image_top = int(top + padding)
    image_width = int(width - padding * 2)
    image_box_height = int(image_height - padding)
    if machine.image_path.exists():
        slide.shapes.add_picture(
            str(machine.image_path),
            image_left,
            image_top,
            width=image_width,
            height=image_box_height,
        )
    else:
        placeholder = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            image_left,
            image_top,
            image_width,
            image_box_height,
        )
        placeholder.fill.solid()
        placeholder.fill.fore_color.rgb = RGBColor(244, 247, 250)
        placeholder.line.color.rgb = RGBColor(221, 228, 235)
        placeholder_text = placeholder.text_frame.paragraphs[0]
        placeholder_text.text = "No image"
        placeholder_text.font.size = Pt(8)
        placeholder_text.font.color.rgb = RGBColor(126, 143, 158)

    text_top = int(top + image_height + Inches(0.02))
    text_height = int(height - image_height - padding)
    text_box = slide.shapes.add_textbox(
        int(left + padding),
        text_top,
        int(width - padding * 2),
        text_height,
    )
    frame = text_box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.02)
    frame.margin_right = Inches(0.02)
    frame.margin_top = Inches(0.01)
    frame.margin_bottom = Inches(0.01)

    heading = frame.paragraphs[0]
    heading.text = f"Item {item_number}: {machine.name}"
    heading.font.size = Pt(9)
    heading.font.bold = True
    heading.font.color.rgb = RGBColor(21, 61, 107)

    details = (
        f"Machine Area: {machine.area}",
        f"CAPEX Number: {machine.capex_number}",
        f"Machine description: {machine.model}",
        f"Dimension: {machine.dimension}",
        f"Row {item.row}, Column {item.column}",
    )
    for text in details:
        paragraph = frame.add_paragraph()
        paragraph.text = text
        paragraph.font.size = Pt(7)
        paragraph.font.color.rgb = RGBColor(52, 72, 91)
        paragraph.space_after = Pt(0)


def _blank_layout(presentation: Presentation):  # type: ignore[no-untyped-def]
    index = 6 if len(presentation.slide_layouts) > 6 else -1
    return presentation.slide_layouts[index]


def _chunks(
    values: list[tuple[int, LayoutMachine]],
    size: int,
) -> list[list[tuple[int, LayoutMachine]]]:
    return [values[index : index + size] for index in range(0, len(values), size)]
