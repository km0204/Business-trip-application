from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Dict

from openpyxl import load_workbook

from trip_app.fare_calculator import (
    calculate_lodging_total,
    calculate_total_expense,
    calculate_transport_total,
)
from trip_app.models import TripApplicationData


SHEET_NAMES: Dict[str, str] = {
    "application": "出張申請書",
    "special": "旅費特例申請書",
    "expense": "旅費計算書",
}

# 既存テンプレートに合わせて後から簡単に変更できるように定義
CELL_MAP: Dict[str, Dict[str, str]] = {
    "application": {
        "applicant_name": "C4",
        "department": "C5",
        "position": "F5",
        "application_date": "H4",
        "destination": "C7",
        "purpose": "C8",
        "departure_date": "C10",
        "return_date": "F10",
        "departure_station": "C11",
        "arrival_station": "F11",
        "via_station": "H11",
        "trip_type": "C12",
        "use_shinkansen": "F12",
    },
    "special": {
        "destination": "C4",
        "purpose": "C5",
        "lodging_nights": "C7",
        "per_diem": "F7",
        "lodging_fee_per_night": "H7",
        "lodging_total": "C8",
        "transport_total": "F8",
        "total_expense": "H8",
    },
    "expense": {
        "transport_total": "H4",
        "per_diem": "H5",
        "lodging_total": "H6",
        "total_expense": "H7",
    },
}

DETAIL_START_ROW = 10
DETAIL_COLUMNS = {
    "travel_date": "A",
    "departure": "B",
    "arrival": "C",
    "transport": "D",
    "category": "E",
    "amount": "F",
    "note": "G",
}


def write_to_excel(data: TripApplicationData, template_path: Path) -> BytesIO:
    wb = load_workbook(template_path)

    application_sheet = wb[SHEET_NAMES["application"]]
    special_sheet = wb[SHEET_NAMES["special"]]
    expense_sheet = wb[SHEET_NAMES["expense"]]

    transport_total = calculate_transport_total(data)
    lodging_total = calculate_lodging_total(data)
    total_expense = calculate_total_expense(data)

    _write_sheet(
        application_sheet,
        CELL_MAP["application"],
        {
            "applicant_name": data.applicant_name,
            "department": data.department,
            "position": data.position,
            "application_date": data.application_date,
            "destination": data.destination,
            "purpose": data.purpose,
            "departure_date": data.departure_date,
            "return_date": data.return_date,
            "departure_station": data.departure_station,
            "arrival_station": data.arrival_station,
            "via_station": data.via_station,
            "trip_type": data.trip_type,
            "use_shinkansen": "有" if data.use_shinkansen else "無",
        },
    )

    _write_sheet(
        special_sheet,
        CELL_MAP["special"],
        {
            "destination": data.destination,
            "purpose": data.purpose,
            "lodging_nights": data.lodging_nights,
            "per_diem": data.per_diem,
            "lodging_fee_per_night": data.lodging_fee_per_night,
            "lodging_total": lodging_total,
            "transport_total": transport_total,
            "total_expense": total_expense,
        },
    )

    _write_sheet(
        expense_sheet,
        CELL_MAP["expense"],
        {
            "transport_total": transport_total,
            "per_diem": data.per_diem,
            "lodging_total": lodging_total,
            "total_expense": total_expense,
        },
    )

    for idx, detail in enumerate(data.transport_details):
        row = DETAIL_START_ROW + idx
        expense_sheet[f"{DETAIL_COLUMNS['travel_date']}{row}"] = detail.travel_date
        expense_sheet[f"{DETAIL_COLUMNS['departure']}{row}"] = detail.departure
        expense_sheet[f"{DETAIL_COLUMNS['arrival']}{row}"] = detail.arrival
        expense_sheet[f"{DETAIL_COLUMNS['transport']}{row}"] = detail.transport
        expense_sheet[f"{DETAIL_COLUMNS['category']}{row}"] = detail.category
        expense_sheet[f"{DETAIL_COLUMNS['amount']}{row}"] = detail.amount
        expense_sheet[f"{DETAIL_COLUMNS['note']}{row}"] = detail.note

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def _write_sheet(sheet, mapping: Dict[str, str], values: Dict[str, object]) -> None:
    for key, cell in mapping.items():
        if key in values:
            sheet[cell] = values[key]
