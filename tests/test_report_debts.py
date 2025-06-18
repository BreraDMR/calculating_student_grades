from pathlib import Path

import openpyxl

from core.models import ReportRow
from core.report_debts import collect_debts

FIXTURE = Path(__file__).parent / "fixtures" / "sample.xlsx"


def load_workbook():
    return openpyxl.load_workbook(FIXTURE, data_only=True)


def test_skips_topics_and_summary_sheets():
    rows = collect_debts(load_workbook())
    subjects = {row.subject for row in rows}
    assert "Tеми" not in subjects
    assert "СемЕкЗал)))" not in subjects


def test_collects_empty_retry_and_fractional_below_threshold():
    rows = set(collect_debts(load_workbook()))

    assert rows == {
        ReportRow("Іванов Іван", "Предмет А", "Завдання 2\nЗавдання 3"),
        ReportRow("Петров Петро", "Предмет А", "Завдання 1\nЗавдання 2"),
        ReportRow("Іванов Іван", "Предмет Б", "Лаб 1"),
        ReportRow("Сидоров Сидір", "Предмет Б", "Лаб 1"),
    }


def test_student_with_no_debts_is_not_reported():
    rows = collect_debts(load_workbook())
    assert all(row.student != "Сидоров Сидір" or row.subject != "Предмет А" for row in rows)
