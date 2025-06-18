from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from .report_debts import collect_debts
from .report_grades import collect_bad_grades

_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

REPORT_CONFIGS = {
    "debts": {
        "sheet_name": "Звіт по боргах",
        "details_header": "Які роботи не здані (Борги)",
        "fill_hex": "D9EAD3",
        "details_width": 45,
        "collector": collect_debts,
        "empty_message": "Боржників немає",
    },
    "grades": {
        "sheet_name": "Погані оцінки",
        "details_header": "Роботи з поганими оцінками (нижче 3)",
        "fill_hex": "F4CCCC",
        "details_width": 55,
        "collector": collect_bad_grades,
        "empty_message": "Поганих оцінок немає",
    },
}


def _replace_sheet(workbook, name):
    if name in workbook.sheetnames:
        del workbook[name]
    return workbook.create_sheet(name, 0)


def write_report_sheet(workbook, rows, *, sheet_name, details_header, fill_hex, details_width, empty_message):
    ws = _replace_sheet(workbook, sheet_name)

    ws["A1"] = "ПІБ Студента"
    ws["B1"] = "Предмет"
    ws["C1"] = details_header
    header_fill = PatternFill("solid", fgColor=fill_hex)
    for col in ("A1", "B1", "C1"):
        ws[col].font = Font(bold=True)
        ws[col].fill = header_fill

    if not rows:
        ws["A2"] = "Ура!"
        ws["B2"] = empty_message
        return ws

    sorted_rows = sorted(rows, key=lambda r: r.student)
    for offset, row in enumerate(sorted_rows):
        r = offset + 2
        ws.cell(r, 1, row.student)
        ws.cell(r, 2, row.subject)
        ws.cell(r, 3, row.details)

    last_row = len(sorted_rows) + 1

    block_start = 2
    for r in range(3, last_row + 2):
        same_student = r <= last_row and sorted_rows[r - 2].student == sorted_rows[block_start - 2].student
        if not same_student:
            if r - 1 > block_start:
                ws.merge_cells(start_row=block_start, start_column=1, end_row=r - 1, end_column=1)
                ws.cell(block_start, 1).alignment = Alignment(vertical="top")
            block_start = r

    for row in ws.iter_rows(min_row=1, max_row=last_row, min_col=1, max_col=3):
        for cell in row:
            cell.border = _BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=(cell.column == 3))

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 30
    ws.column_dimensions["C"].width = details_width

    return ws
