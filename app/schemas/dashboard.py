from pydantic import BaseModel
from typing import List, Dict

class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float

class CategoryTotal(BaseModel):
    category: str
    total: float
    type: str # income or expense

class MonthlyTrend(BaseModel):
    month: str # e.g., "2024-01"
    income: float
    expenses: float

class DashboardData(BaseModel):
    summary: DashboardSummary
    category_totals: List[CategoryTotal]
    trends: List[MonthlyTrend]
