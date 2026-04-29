from __future__ import annotations

from trip_app.models import TripApplicationData


def calculate_transport_total(data: TripApplicationData) -> int:
    return sum(max(0, int(detail.amount or 0)) for detail in data.transport_details)


def calculate_lodging_total(data: TripApplicationData) -> int:
    return max(0, data.lodging_nights) * max(0, data.lodging_fee_per_night)


def calculate_total_expense(data: TripApplicationData) -> int:
    transport_total = calculate_transport_total(data)
    lodging_total = calculate_lodging_total(data)
    return transport_total + max(0, data.per_diem) + lodging_total
