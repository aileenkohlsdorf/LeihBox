from pydantic import BaseModel
from typing import Optional, Literal

class DeviceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    inventory_number: str

class DeviceRead(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    inventory_number: str
    status: str
    availability: Literal["available", "loaned", "unavailable"]

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    inventory_number: Optional[str] = None
    status: Optional[Literal["available", "unavailable"]] = None