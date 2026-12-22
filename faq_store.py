"""Reads and saves the Excel sheet of questions and answers."""
import os
import threading
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.formula.translate import Translator

FAQ_PATH = Path(__file__).parent / "data" / "college-faq.xlsx"
SHEET = "FAQ"
COLUMNS = ["id", "category", "question", "other_ways_to_ask", "answer",
           "source_document", "updated_by", "last_updated"]
CATEGORIES = {"Fees": "FEES", "Timetable": "TIME", "Certificates": "CERT", "Hostel": "HOST"}
_lock = threading.Lock()  # so two admins cannot save at the same moment


def _column_numbers(sheet):
    header = {str(cell.value or "").strip().lower(): cell.column for cell in sheet[1]}
    missing = [name for name in COLUMNS if name not in header]
    if missing:
        raise ValueError("These columns are missing from the FAQ tab: " + ", ".join(missing))
    return header


def load_faqs():
    """Return every row of the FAQ tab as a list of dictionaries."""
    book = load_workbook(FAQ_PATH, data_only=True)
    sheet = book[SHEET]
    columns = _column_numbers(sheet)
    faqs = []
    for row in range(2, sheet.max_row + 1):
        faq = {name: sheet.cell(row, columns[name]).value for name in COLUMNS}
        if not faq["id"]:
            continue
        for name in COLUMNS[:-1]:
            faq[name] = str(faq[name] or "").strip()
        if not isinstance(faq["last_updated"], datetime):
            faq["last_updated"] = None
        faqs.append(faq)
    return faqs


def save_faq(faq_id, category, question, other_ways, answer, source, admin_name):
    """Change one row, or add a new row when faq_id is None. Returns the id.

    updated_by and last_updated are always filled here, never typed by hand.
    """
    with _lock:
        book = load_workbook(FAQ_PATH)
        sheet = book[SHEET]
        columns = _column_numbers(sheet)
        rows = {str(sheet.cell(r, columns["id"]).value): r
                for r in range(2, sheet.max_row + 1) if sheet.cell(r, columns["id"]).value}
        if faq_id is None:
            prefix = CATEGORIES[category]
            used = [int(i.split("-")[1]) for i in rows if i.startswith(prefix + "-") and i.split("-")[1].isdigit()]
            faq_id = f"{prefix}-{max(used, default=0) + 1:02d}"
            row = max(rows.values(), default=1) + 1
        else:
            row = rows[faq_id]
        values = dict(zip(COLUMNS, [faq_id, category, question, other_ways, answer, source,
                                    admin_name, datetime.now().replace(microsecond=0)]))
        for name, value in values.items():
            cell = sheet.cell(row, columns[name])
            cell.value = value
            if isinstance(value, str):
                cell.data_type = "s"  # plain text, even if it starts with "="
        sheet.cell(row, columns["last_updated"]).number_format = "dd-mmm-yyyy hh:mm AM/PM"
        if "status" in columns and row > 2:
            above = sheet.cell(row - 1, columns["status"]).value
            status = sheet.cell(row, columns["status"])
            if status.value is None and isinstance(above, str) and above.startswith("="):
                status.value = Translator(above, sheet.cell(row - 1, columns["status"]).coordinate).translate_formula(status.coordinate)
        # Save to a temporary file first, so a crash cannot damage the real sheet
        temporary = FAQ_PATH.with_name("saving.tmp.xlsx")
        try:
            book.save(temporary)
            os.replace(temporary, FAQ_PATH)
        finally:
            temporary.unlink(missing_ok=True)
        return faq_id

