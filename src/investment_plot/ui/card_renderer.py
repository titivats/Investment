from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from PIL.ImageQt import ImageQt
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from investment_plot.config import CARD_HEIGHT, CARD_WIDTH
from investment_plot.models import Machine


def build_card_pixmap(
    machine: Machine,
    layout_row: int = 1,
    layout_column: int = 1,
    line_name: str = "Line 1",
) -> QPixmap:
    scale = 3
    width = CARD_WIDTH * scale
    height = CARD_HEIGHT * scale
    card = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle(
        (1, 1, width - 2, height - 2),
        radius=8,
        fill=(255, 255, 255, 255),
        outline=(213, 221, 229, 255),
        width=2,
    )
    draw.rounded_rectangle(
        (14 * scale, 12 * scale, (CARD_WIDTH - 14) * scale, 134 * scale),
        radius=6,
        fill=(255, 255, 255, 255),
        outline=(241, 245, 249, 255),
        width=1 * scale,
    )

    try:
        machine_image = Image.open(machine.image_path).convert("RGBA")
        machine_image.thumbnail((188 * scale, 112 * scale), Image.Resampling.LANCZOS)
        image_x = (width - machine_image.width) // 2
        image_y = 20 * scale + max(0, ((104 * scale) - machine_image.height) // 2)
        card.alpha_composite(machine_image, (image_x, image_y))
    except OSError:
        draw.rectangle(
            (24 * scale, 24 * scale, 196 * scale, 120 * scale),
            fill=(239, 242, 245, 255),
        )

    label_font = _load_card_font(18)
    value_font = _load_card_font(22, bold=True)
    label_color = (55, 65, 81, 255)
    value_color = (10, 18, 28, 255)
    rows = [
        ("Line Name", line_name),
        ("Operation", machine.name),
        ("Machine description", machine.model),
        ("Dimension", machine.dimension),
    ]
    panel_top = 146 * scale
    row_height = 31 * scale
    draw.line(
        (14 * scale, 140 * scale, (CARD_WIDTH - 14) * scale, 140 * scale),
        fill=(226, 232, 240, 255),
        width=2,
    )
    for index, (label, value) in enumerate(rows):
        y = panel_top + index * row_height
        draw.text((16 * scale, y), label, fill=label_color, font=label_font)
        value_x = 104 * scale
        draw.text(
            (value_x, y - 1 * scale),
            _elide_text(draw, value, value_font, (CARD_WIDTH - 120) * scale),
            fill=value_color,
            font=value_font,
        )

    qimage = ImageQt(card)
    pixmap = QPixmap.fromImage(qimage)
    return pixmap.scaled(CARD_WIDTH, CARD_HEIGHT, Qt.KeepAspectRatio, Qt.SmoothTransformation)


def _load_card_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            Path("C:/Windows/Fonts/segoeuib.ttf"),
            Path("C:/Windows/Fonts/arialbd.ttf"),
            Path("C:/Windows/Fonts/tahomabd.ttf"),
        ]
        if bold
        else [
            Path("C:/Windows/Fonts/segoeui.ttf"),
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/tahoma.ttf"),
        ]
    )
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def _elide_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    max_width: int,
) -> str:
    if draw.textlength(text, font=font) <= max_width:
        return text
    ellipsis = "..."
    trimmed = text
    while trimmed and draw.textlength(trimmed + ellipsis, font=font) > max_width:
        trimmed = trimmed[:-1]
    return trimmed + ellipsis if trimmed else ellipsis
