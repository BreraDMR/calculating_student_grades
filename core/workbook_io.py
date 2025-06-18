import shutil
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl import Workbook

from .xlsx_report import write_report_sheet


def backup_file(path):
    """Копія оригіналу поруч із ним перед перезаписом, з таймстампом аж до мікросекунд,
    щоб два запуски поспіль не затерли один бекап іншим."""
    src = Path(path)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_path = src.with_name(f"{src.stem}_backup_{timestamp}{src.suffix}")
    shutil.copy2(src, backup_path)
    return str(backup_path)


def load_for_analysis(path):
    """Грейди/борги читаються з обчисленими значеннями (формули -> їх результат)."""
    return openpyxl.load_workbook(path, data_only=True)


def load_for_writing(path):
    """ВАЖЛИВО: тут теж data_only=True, навмисно так само як у load_for_analysis.

    Джерельні файли містять формули (напр. заголовки-гіперлінки на Google Classroom),
    і openpyxl під час save() не зберігає кешований результат формули - тільки сам
    її текст. Якщо відкрити книгу у звичайному режимі (data_only=False) і зберегти
    назад, кешовані значення всіх формул у книзі зникають, і наступне відкриття з
    data_only=True (наш аналіз) бачить замість них None - заголовки/оцінки "зникають".
    Тож для збереження "в цей же файл" теж читаємо обчислені значення: формули
    застигають як статичні значення, але самі дані не псуються.
    """
    return openpyxl.load_workbook(path, data_only=True)


def save_into_same_file(path, report_kind, rows, config):
    backup_path = backup_file(path)
    workbook = load_for_writing(path)
    write_report_sheet(
        workbook,
        rows,
        sheet_name=config["sheet_name"],
        details_header=config["details_header"],
        fill_hex=config["fill_hex"],
        details_width=config["details_width"],
        empty_message=config["empty_message"],
    )
    workbook.save(path)
    return backup_path


def save_into_new_file(output_path, report_kind, rows, config):
    workbook = Workbook()
    workbook.remove(workbook.active)
    write_report_sheet(
        workbook,
        rows,
        sheet_name=config["sheet_name"],
        details_header=config["details_header"],
        fill_hex=config["fill_hex"],
        details_width=config["details_width"],
        empty_message=config["empty_message"],
    )
    workbook.save(output_path)
