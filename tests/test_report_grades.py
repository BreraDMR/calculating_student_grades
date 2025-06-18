from pathlib import Path

import openpyxl

from core.models import ReportRow
from core.report_grades import collect_bad_grades

FIXTURE = Path(__file__).parent / "fixtures" / "sample.xlsx"


def load_workbook():
    return openpyxl.load_workbook(FIXTURE, data_only=True)


def test_skips_topics_and_summary_sheets():
    rows = collect_bad_grades(load_workbook())
    subjects = {row.subject for row in rows}
    assert "Tеми" not in subjects
    assert "СемЕкЗал)))" not in subjects


def test_collects_exact_two_and_fractional_below_threshold():
    rows = set(collect_bad_grades(load_workbook()))

    assert rows == {
        ReportRow("Іванов Іван", "Предмет А", "Завдання 2 (оцінка: 2)"),
        ReportRow("Петров Петро", "Предмет А", "Завдання 1 (оцінка: 2.3)"),
    }


def test_retry_mark_and_empty_cells_are_not_bad_grades():
    rows = collect_bad_grades(load_workbook())
    assert all(row.subject != "Предмет Б" for row in rows)
