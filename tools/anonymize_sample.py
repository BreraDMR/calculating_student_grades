"""
Одноразовий скрипт, яким був згенерований tests/fixtures-стиль демо-файл
sample_data/КМП-22-2_9_anonymized.xlsx з реального журналу групи.

Не призначений для повторного запуску ким-небудь іншим - посилається на
оригінальний файл поза репозиторієм (../../КМП-22-2_9.xlsx), якого тут немає
навмисно (реальні ПІБ студентів та викладачів). Залишений у репозиторії лише
для прозорості: як саме і які саме імена були замінені перед публікацією.

Запуск (з кореня app/, з активованим .venv):
    ./.venv/bin/python tools/anonymize_sample.py
"""
from pathlib import Path

import openpyxl

SOURCE = Path(__file__).parent.parent.parent / "КМП-22-2_9.xlsx"
OUTPUT = Path(__file__).parent.parent / "sample_data" / "КМП-22-2_9_anonymized.xlsx"

STUDENT_MAP = {
    "Арцеблюк Дмитро": "Ковальчук Олександр",
    "Безматерних Ростислав": "Бондаренко Богдан",
    "Вирозуб Максим": "Шевченко Вадим",
    "Гічко Максим": "Мельник Віталій",
    "Кругляк Денис": "Ткаченко Олег",
    "Куценко Нікіта": "Кравченко Тарас",
    "Напреєв Юрій": "Гончаренко Назар",
    "Павленко Іван": "Лисенко Ярослав",
    "Плис Максим": "Савченко Кирило",
    "Ситнік Микита": "Руденко Павло",
    "Токарчук Михайло": "Захарченко Сергій",
    "Тіщук Володимир": "Романенко Микола",
    "Ходас Андрій": "Іщенко Артем",
    "Циганок Михайло": "Овчаренко Валентин",
    "Чемикос Святослав": "Сидоренко Степан",
    "Чепішко Максим": "Москаленко Остап",
    "Черненко Євгеній": "Зайченко Анатолій",
    "Чистиков Данило": "Дяченко Геннадій",
    "Чуб Владислав": "Тимошенко Любомир",
    "Шульга Дамір": "Левченко Ярема",
}

# Тільки прізвища викладачів-керівників, які трапляються у заголовках колонок
# (напр. "ПП. Звіт (керівник Фесенко К.О.)") - інші частини рядка (посада,
# ініціали, назва роботи) не є ідентифікуючими і залишені без змін.
TEACHER_SURNAME_MAP = {
    "Кравець": "Бондар",
    "КРАВЕЦЬ": "БОНДАР",
    "Фесенко": "Мельниченко",
    "Вербоватий": "Гайовий",
    "Єсіпова": "Романюк",
    "Гетьман": "Поліщук",
    "Чемікос": "Дорошенко",
    "Чижикова": "Савчук",
    "Хуторний": "Кучеренко",
    "Сайко": "Литвиненко",
}


def anonymize_header_text(value):
    if not isinstance(value, str):
        return value
    for real, fake in TEACHER_SURNAME_MAP.items():
        value = value.replace(real, fake)
    return value


def main():
    workbook = openpyxl.load_workbook(SOURCE, data_only=True)

    for ws in workbook.worksheets:
        if ws.title == "Tеми":
            continue
        for row in range(5, ws.max_row + 1):
            cell = ws.cell(row, 1)
            if isinstance(cell.value, str):
                name = cell.value.strip()
                if name in STUDENT_MAP:
                    cell.value = STUDENT_MAP[name]

        for col in range(1, ws.max_column + 1):
            cell = ws.cell(2, col)
            cell.value = anonymize_header_text(cell.value)

    OUTPUT.parent.mkdir(exist_ok=True)
    workbook.save(OUTPUT)
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
