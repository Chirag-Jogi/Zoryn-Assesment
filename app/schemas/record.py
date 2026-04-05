from pydantic import BaseModel, confloat
from typing import Optional
from datetime import datetime
from enum import Enum

class RecordType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"

class FinancialRecordBase(BaseModel):
    # Use confloat to ensure the amount is not negative
    amount: confloat(gt=0)
    type: RecordType
    category: str
    description: Optional[str] = None
    date: Optional[datetime] = None

class FinancialRecordCreate(FinancialRecordBase):
    pass

class FinancialRecordUpdate(BaseModel):
    amount: Optional[confloat(gt=0)] = None
    type: Optional[RecordType] = None
    category: Optional[str] = None
    description: Optional[str] = None
    date: Optional[datetime] = None

class FinancialRecord(FinancialRecordBase):
    id: int
    owner_id: int
    date: datetime

    class Config:
        from_attributes = True
