from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from database.models import (
    get_all_registrations,
    get_today_registrations,
)


EXPORT_DIR = Path("exports")
EXPORT_DIR.mkdir(exist_ok=True)


def build_excel_file(rows, filename):
    file_path = EXPORT_DIR / filename

    wb = Workbook()
    ws = wb.active
    ws.title = "Registrations"

    headers = [
        "ID",
        "Telegram ID",
        "Username",
        "First Name",
        "Дата і час реєстрації",
    ]

    ws.append(headers)

    header_fill = PatternFill(
        start_color="1F4E78",
        end_color="1F4E78",
        fill_type="solid",
    )

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for row in rows:
        ws.append([
            row["id"],
            row["telegram_id"],
            row["username"] or "",
            row["first_name"] or "",
            row["registered_at"],
        ])

    for column_cells in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column_cells[0].column)

        for cell in column_cells:
            value = cell.value
            if value is not None:
                max_length = max(max_length, len(str(value)))

        ws.column_dimensions[column_letter].width = min(max_length + 3, 35)

    ws.freeze_panes = "A2"

    wb.save(file_path)

    return str(file_path)


def export_today_registrations():
    rows = get_today_registrations()
    return build_excel_file(rows, "registrations_today.xlsx")


def export_all_registrations():
    rows = get_all_registrations()
    return build_excel_file(rows, "registrations_all.xlsx")