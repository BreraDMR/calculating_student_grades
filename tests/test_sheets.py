from pathlib import Path

import openpyxl

from core.sheets import all_students

FIXTURE = Path(__file__).parent / "fixtures" / "sample.xlsx"


def load_workbook():
    return openpyxl.load_workbook(FIXTURE, data_only=True)


def test_all_students_covers_everyone_including_clean_ones():
    students = all_students(load_workbook())
    assert students == {"Іванов Іван", "Петров Петро", "Сидоров Сидір"}
