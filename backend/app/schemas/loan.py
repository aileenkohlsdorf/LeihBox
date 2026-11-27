from datetime import date
from pydantic import BaseModel, model_validator
from typing import Literal

class LoanCreate(BaseModel):
    device_id: int
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("Das Enddatum darf nicht vor dem Startdatum liegen.")
        return self

class LoanRead(BaseModel):
    id: int
    user_id: int
    device_id: int
    start_date: date
    end_date: date
    status: str
    username: str

class LoanStatusUpdate(BaseModel):
    status: str
