from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List


@dataclass
class TransportDetail:
    travel_date: date
    departure: str
    arrival: str
    transport: str
    category: str
    amount: int
    note: str = ""


@dataclass
class TripApplicationData:
    applicant_name: str
    department: str
    position: str
    application_date: date
    destination: str
    purpose: str
    departure_date: date
    return_date: date
    departure_station: str
    arrival_station: str
    via_station: str
    trip_type: str
    use_shinkansen: bool
    lodging_nights: int
    per_diem: int
    lodging_fee_per_night: int
    transport_details: List[TransportDetail] = field(default_factory=list)
