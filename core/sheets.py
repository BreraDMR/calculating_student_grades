HEADER_ROW = 2
FIRST_STUDENT_ROW = 5

# Листи, які не є предметними журналами: довідкові ("Tеми"), зведені листи, що
# дублюють оцінки з листів предметів ("СемЕкЗал)))", "Рубіжне оцінювання"), і
# самі звітні листи, які генерує цей застосунок.
DEFAULT_SKIP_SHEETS = (
    "Tеми",
    "Звіт по боргах",
    "Погані оцінки",
    "СемЕкЗал)))",
    "Рубіжне оцінювання",
)

DEFAULT_THRESHOLD = 3


def subject_sheets(workbook, skip_sheets=DEFAULT_SKIP_SHEETS):
    return [ws for ws in workbook.worksheets if ws.title not in skip_sheets]


def cell_text(value):
    if value is None:
        return ""
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return str(value)
    return str(value).strip()


def as_number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = cell_text(value)
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def last_student_row(ws):
    for row in range(ws.max_row, FIRST_STUDENT_ROW - 1, -1):
        if cell_text(ws.cell(row, 1).value) != "":
            return row
    return FIRST_STUDENT_ROW - 1


def last_header_col(ws):
    for col in range(ws.max_column, 1, -1):
        if cell_text(ws.cell(HEADER_ROW, col).value) != "":
            return col
    return 1


def all_students(workbook, skip_sheets=DEFAULT_SKIP_SHEETS):
    """Усі студенти, що зустрічаються хоч на одному предметному листі - використовується
    для статистики ("скільки студентів без жодної проблеми")."""
    names = set()
    for ws in subject_sheets(workbook, skip_sheets):
        last_row = last_student_row(ws)
        for row in range(FIRST_STUDENT_ROW, last_row + 1):
            name = cell_text(ws.cell(row, 1).value)
            if name:
                names.add(name)
    return names
