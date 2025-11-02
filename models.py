from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

@dataclass
class User:
    id: int
    login: str
    email: str
    role: str

@dataclass
class CarBrand:
    id: int
    name: str
    logo_path: Optional[str] = None

@dataclass
class CarModel:
    id: int
    brand_id: int
    name: str
    years: Optional[str] = None

@dataclass
class Engine:
    id: int
    model_id: int
    code: str
    volume: float
    power_hp: int
    power_nm: int
    fuel_type: str  # petrol, diesel
    years: Optional[str] = None

@dataclass
class ECU:
    id: int
    engine_id: int
    name: str
    processor: str
    identifier: str
    obd_location: Optional[str] = None

@dataclass
class Firmware:
    id: int
    ecu_id: int
    name: str
    description: str
    modifications: str
    price: float
    file_path: str
    is_verified: bool = False

@dataclass
class ConnectionScheme:
    id: int
    ecu_id: int
    scheme_data: str
    equipment: str
    instructions: str
    pinout_diagram: Optional[str] = None