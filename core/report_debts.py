from .models import ReportRow
from .sheets import (
    DEFAULT_SKIP_SHEETS,
    DEFAULT_THRESHOLD,
    FIRST_STUDENT_ROW,
    HEADER_ROW,
    as_number,
    cell_text,
    last_header_col,
    last_student_row,
    subject_sheets,
)

RETRY_MARK = "♻"


def collect_debts(workbook, skip_sheets=DEFAULT_SKIP_SHEETS, threshold=DEFAULT_THRESHOLD):
    rows = []
    for ws in subject_sheets(workbook, skip_sheets):
        last_row = last_student_row(ws)
        if last_row < FIRST_STUDENT_ROW:
            continue
        last_col = last_header_col(ws)

        for r in range(FIRST_STUDENT_ROW, last_row + 1):
            student = cell_text(ws.cell(r, 1).value)
            if not student:
                continue

            missing = []
            for c in range(2, last_col + 1):
                header = cell_text(ws.cell(HEADER_ROW, c).value)
                if not header:
                    continue

                raw = ws.cell(r, c).value
                value = cell_text(raw)
                number = as_number(raw)
                is_debt = (
                    value == ""
                    or value == RETRY_MARK
                    or (number is not None and number < threshold)
                )
                if is_debt:
                    missing.append(header)

            if missing:
                rows.append(ReportRow(student, ws.title, "\n".join(missing)))

    return rows
