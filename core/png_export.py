import textwrap

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1000
PADDING = 24
LINE_SPACING = 6
WRAP_CHARS = 90

_FONT_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "C:\\Windows\\Fonts\\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)

_FONT_CANDIDATES_BOLD = (
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:\\Windows\\Fonts\\arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)


def _load_font(size, bold=False):
    for path in (_FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(text, width=WRAP_CHARS):
    lines = []
    for raw_line in text.split("\n"):
        lines.extend(textwrap.wrap(raw_line, width) or [""])
    return lines


def render_student_png(student, rows, title, fill_hex, output_path):
    """Зберігає компактну PNG-картинку (білий фон) з рядками одного студента -
    зручно для пересилання батькам без усієї книги."""
    title_font = _load_font(26, bold=True)
    header_font = _load_font(18, bold=True)
    subject_font = _load_font(17, bold=True)
    body_font = _load_font(16)

    blocks = []
    for row in rows:
        subject_lines = _wrap(row.subject)
        detail_lines = _wrap(row.details)
        blocks.append((subject_lines, detail_lines))

    line_height = body_font.size + LINE_SPACING
    height = PADDING * 2 + title_font.size + 24 + header_font.size + 16
    for subject_lines, detail_lines in blocks:
        height += len(subject_lines) * line_height + len(detail_lines) * line_height + 14

    image = Image.new("RGB", (WIDTH, max(height, 200)), "white")
    draw = ImageDraw.Draw(image)

    y = PADDING
    draw.text((PADDING, y), f"{title}: {student}", font=title_font, fill="black")
    y += title_font.size + 24

    fill_rgb = tuple(int(fill_hex[i:i + 2], 16) for i in (0, 2, 4))
    draw.rectangle((PADDING, y, WIDTH - PADDING, y + header_font.size + 12), fill=fill_rgb)
    draw.text((PADDING + 6, y + 4), "Предмет / Деталі", font=header_font, fill="black")
    y += header_font.size + 12 + 10

    for row, (subject_lines, detail_lines) in zip(rows, blocks):
        for line in subject_lines:
            draw.text((PADDING, y), line, font=subject_font, fill="black")
            y += line_height
        for line in detail_lines:
            draw.text((PADDING + 16, y), f"- {line}", font=body_font, fill="#444444")
            y += line_height
        y += 14

    image.save(output_path, "PNG")
    return output_path
