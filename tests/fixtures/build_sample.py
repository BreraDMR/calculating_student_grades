"""
Генерує tests/fixtures/sample.xlsx - невелику книгу з навмисно підібраними
крайніми випадками для перевірки core/report_debts.py і core/report_grades.py:
порожня клітинка, "♻", рівно "2", дробове "2.3", і зведений лист, який має
бути пропущений. Запускати один раз (або повторно, якщо знадобиться змінити
фікстюру): python tests/fixtures/build_sample.py
"""
from pathlib import Path

from openpyxl import Workbook

OUTPUT = Path(__file__).parent / "sample.xlsx"


def main():
    wb = Workbook()

    topics = wb.active
    topics.title = "Tеми"
    topics["A1"] = "Список тем (не предмет, має ігноруватись)"

    summary = wb.create_sheet("СемЕкЗал)))")
    summary["A2"] = "СемЕкЗал)))"
    summary["B2"] = "Предмет А : Залік"
    summary["A5"] = "Іванов Іван"
    summary["B5"] = 2  # якщо лист не буде пропущено - дасть хибний борг/неуд

    subject_a = wb.create_sheet("Предмет А")
    subject_a["A2"] = "Предмет А"
    subject_a["B2"] = "Завдання 1"
    subject_a["C2"] = "Завдання 2"
    subject_a["D2"] = "Завдання 3"
    subject_a.append([None] * 4)  # row 3 (дати, не використовуються тестом)
    subject_a.append([None] * 4)  # row 4
    subject_a.append(["Іванов Іван", 3, 2, None])      # row 5
    subject_a.append(["Петров Петро", 2.3, "♻", 5])     # row 6
    subject_a.append(["Сидоров Сидір", 5, 4, 5])         # row 7

    subject_b = wb.create_sheet("Предмет Б")
    subject_b["A2"] = "Предмет Б"
    subject_b["B2"] = "Лаб 1"
    subject_b.append([None])
    subject_b.append([None])
    subject_b.append(["Іванов Іван", "♻"])
    subject_b.append(["Петров Петро", 5])
    subject_b.append(["Сидоров Сидір", None])

    wb.save(OUTPUT)
    print(f"Збережено {OUTPUT}")


if __name__ == "__main__":
    main()
