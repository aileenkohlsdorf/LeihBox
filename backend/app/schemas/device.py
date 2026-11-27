from pydantic import BaseModel, Field
from typing import Optional, Literal

Icon = Literal[
    "laptop", "chromebook", "tablet", "beamer", "dokukamera", "presenter", "kamera",
    "mikrofon", "headset", "raspberrypi", "arduino", "adapter", "kabeltester"
]

class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    inventory_number: str = Field(min_length=1, max_length=50)
    icon: Icon = "laptop"

class DeviceRead(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    inventory_number: str
    icon: str
    status: str
    availability: Literal["available", "loaned", "unavailable"]

class DeviceUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    inventory_number: Optional[str] = Field(default=None, min_length=1, max_length=50)
    icon: Optional[Icon] = None
    status: Optional[Literal["available", "unavailable"]] = None
