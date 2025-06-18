import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import openpyxl
import webview
from webview.dom import DOMEventHandler

from core import workbook_io
from core.png_export import render_student_png
from core.sheets import DEFAULT_SKIP_SHEETS, DEFAULT_THRESHOLD, all_students
from core.xlsx_report import REPORT_CONFIGS


def _first_path(dialog_result):
    """pywebview повертає різні типи з create_file_dialog залежно від ОС:
    на Windows SAVE-діалог дає кортеж (file_path,), а на macOS (Cocoa) - просто
    рядок file_path. Без цієї нормалізації result[0] на macOS брав перший символ
    шляху (тобто "/") замість самого шляху."""
    if not dialog_result:
        return None
    if isinstance(dialog_result, str):
        return dialog_result
    return dialog_result[0]


class Api:
    def __init__(self):
        self._window = None
        self._pending = None  # {"file_path", "report_kind", "rows"} - заповнюється prepare_report

    def set_window(self, window):
        self._window = window

    def on_loaded(self):
        dropzone = self._window.dom.get_element("#dropzone")
        if dropzone:
            dropzone.on(
                "drop",
                DOMEventHandler(self._handle_drop, prevent_default=True, stop_propagation=True),
            )

    def close_app(self):
        if self._window is not None:
            self._window.destroy()

    def choose_files(self):
        result = self._window.create_file_dialog(
            webview.FileDialog.OPEN,
            allow_multiple=True,
            file_types=("Excel files (*.xlsx)",),
        )
        return list(result) if result else []

    def _handle_drop(self, event):
        files = event.get("dataTransfer", {}).get("files", [])
        paths = [f["pywebviewFullPath"] for f in files if "pywebviewFullPath" in f]
        xlsx_paths = [p for p in paths if p.lower().endswith(".xlsx")]
        self._window.evaluate_js(f"onFileDropped({json.dumps(xlsx_paths)})")

    def list_sheets(self, file_paths):
        """Об'єднаний список листів по всіх обраних файлах (для пакетної обробки
        файли можуть відрізнятись за складом листів - беремо union)."""
        seen = []
        seen_set = set()
        for file_path in file_paths:
            try:
                workbook = openpyxl.load_workbook(file_path, read_only=True)
            except Exception as exc:
                return {"ok": False, "error": f"Не вдалося відкрити файл {file_path}: {exc}"}
            for name in workbook.sheetnames:
                if name not in seen_set:
                    seen_set.add(name)
                    seen.append(name)
            workbook.close()

        sheets = [{"name": name, "included": name not in DEFAULT_SKIP_SHEETS} for name in seen]
        return {"ok": True, "sheets": sheets, "default_threshold": DEFAULT_THRESHOLD}

    def prepare_report(self, file_path, report_kind, skip_sheets=None, threshold=None):
        """Рахує рядки звіту і повертає їх для перегляду. Нічого ще не пишеться на диск -
        запис відбувається тільки після confirm_report."""
        config = REPORT_CONFIGS.get(report_kind)
        if config is None:
            return {"ok": False, "error": f"Невідомий тип звіту: {report_kind}"}

        try:
            source_workbook = workbook_io.load_for_analysis(file_path)
        except Exception as exc:
            return {"ok": False, "error": f"Не вдалося відкрити файл: {exc}"}

        collector_kwargs = {}
        if skip_sheets is not None:
            collector_kwargs["skip_sheets"] = skip_sheets
        if threshold is not None:
            collector_kwargs["threshold"] = threshold

        rows = config["collector"](source_workbook, **collector_kwargs)
        self._pending = {"file_path": file_path, "report_kind": report_kind, "rows": rows}

        skip_for_students = collector_kwargs.get("skip_sheets", DEFAULT_SKIP_SHEETS)
        total_students = len(all_students(source_workbook, skip_for_students))
        students_with_issues = len({row.student for row in rows})
        subject_counts = Counter(row.subject for row in rows)
        top_subjects = [
            {"subject": subject, "count": count}
            for subject, count in subject_counts.most_common(5)
        ]

        return {
            "ok": True,
            "rows_count": len(rows),
            "details_header": config["details_header"],
            "rows": [asdict(row) for row in rows],
            "stats": {
                "total_students": total_students,
                "students_with_issues": students_with_issues,
                "students_clean": max(total_students - students_with_issues, 0),
                "top_subjects": top_subjects,
            },
        }

    def confirm_report(self, destination):
        if self._pending is None:
            return {"ok": False, "error": "Немає підготовленого звіту - спробуйте ще раз"}

        file_path = self._pending["file_path"]
        report_kind = self._pending["report_kind"]
        rows = self._pending["rows"]
        config = REPORT_CONFIGS[report_kind]
        backup_path = None

        try:
            if destination == "same":
                backup_path = workbook_io.save_into_same_file(file_path, report_kind, rows, config)
                output_path = file_path
            elif destination == "new":
                save_result = self._window.create_file_dialog(
                    webview.FileDialog.SAVE,
                    save_filename=f"{config['sheet_name']}.xlsx",
                    file_types=("Excel files (*.xlsx)",),
                )
                output_path = _first_path(save_result)
                if not output_path:
                    return {"ok": False, "error": "Збереження скасовано"}
                workbook_io.save_into_new_file(output_path, report_kind, rows, config)
            else:
                return {"ok": False, "error": f"Невідомий напрямок збереження: {destination}"}
        except Exception as exc:
            return {"ok": False, "error": f"Не вдалося зберегти файл: {exc}"}

        self._pending = None
        return {
            "ok": True,
            "rows_count": len(rows),
            "output_path": output_path,
            "backup_path": backup_path,
        }

    def export_student_png(self, student):
        """Картинка на білому фоні з рядками ОДНОГО студента - для пересилання батькам,
        без розкриття даних усього класу. Бере дані з останнього prepare_report."""
        if self._pending is None:
            return {"ok": False, "error": "Немає підготовленого звіту - спробуйте ще раз"}

        report_kind = self._pending["report_kind"]
        rows = [row for row in self._pending["rows"] if row.student == student]
        if not rows:
            return {"ok": False, "error": f"Немає записів для {student}"}

        config = REPORT_CONFIGS[report_kind]

        save_result = self._window.create_file_dialog(
            webview.FileDialog.SAVE,
            save_filename=f"{config['sheet_name']}_{student}.png",
            file_types=("PNG image (*.png)",),
        )
        output_path = _first_path(save_result)
        if not output_path:
            return {"ok": False, "error": "Збереження скасовано"}

        try:
            render_student_png(student, rows, config["sheet_name"], config["fill_hex"], output_path)
        except Exception as exc:
            return {"ok": False, "error": f"Не вдалося зберегти PNG: {exc}"}

        return {"ok": True, "output_path": output_path}

    def run_batch(self, file_paths, report_kind, destination, skip_sheets=None, threshold=None):
        """Пакетна обробка: на відміну від prepare/confirm, тут немає перегляду по кожному
        файлу окремо - застосунок одразу прогонює всі файли і повертає підсумок по кожному."""
        config = REPORT_CONFIGS.get(report_kind)
        if config is None:
            return {"ok": False, "error": f"Невідомий тип звіту: {report_kind}"}

        collector_kwargs = {}
        if skip_sheets is not None:
            collector_kwargs["skip_sheets"] = skip_sheets
        if threshold is not None:
            collector_kwargs["threshold"] = threshold

        output_dir = None
        if destination == "new":
            dir_result = self._window.create_file_dialog(webview.FileDialog.FOLDER)
            dir_path = _first_path(dir_result)
            if not dir_path:
                return {"ok": False, "error": "Вибір папки скасовано"}
            output_dir = Path(dir_path)
        elif destination != "same":
            return {"ok": False, "error": f"Невідомий напрямок збереження: {destination}"}

        results = []
        for file_path in file_paths:
            entry = {"file": file_path}
            try:
                source_workbook = workbook_io.load_for_analysis(file_path)
                rows = config["collector"](source_workbook, **collector_kwargs)

                if destination == "same":
                    backup_path = workbook_io.save_into_same_file(file_path, report_kind, rows, config)
                    entry.update(
                        ok=True, rows_count=len(rows), output_path=file_path, backup_path=backup_path
                    )
                else:
                    stem = Path(file_path).stem
                    output_path = str(output_dir / f"{config['sheet_name']}_{stem}.xlsx")
                    workbook_io.save_into_new_file(output_path, report_kind, rows, config)
                    entry.update(ok=True, rows_count=len(rows), output_path=output_path, backup_path=None)
            except Exception as exc:
                entry.update(ok=False, error=str(exc))
            results.append(entry)

        return {"ok": True, "results": results}
