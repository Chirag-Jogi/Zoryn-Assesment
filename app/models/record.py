import enum
from datetime import datetime
from sqlalchemy import Column, Integer, Float, String, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base

class RecordType(str, enum.Enum):
    INCOME = "income"
    EXPENSE = "expense"

class FinancialRecord(Base):
    __tablename__ = "financial_records"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    type = Column(String, nullable=False)  # income or expense
    category = Column(String, index=True, nullable=False)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    description = Column(String, nullable=True)
    
    # Ownership: Track which user owns this record
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", backref="records")
