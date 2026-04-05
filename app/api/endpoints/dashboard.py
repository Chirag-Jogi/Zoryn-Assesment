from typing import Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, case, select
from app.api import deps
from app.db.session import get_db
from app.models.record import FinancialRecord, RecordType
from app.models.user import User, UserRole
from app.schemas.dashboard import DashboardSummary, CategoryTotal, MonthlyTrend, DashboardData

router = APIRouter()

@router.get("/summary", response_model=DashboardSummary)
async def get_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Get total income, total expenses, and net balance.
    Accessible by all authenticated users.
    """
    # Use select() for async compliance
    income_query = select(func.sum(FinancialRecord.amount)).where(FinancialRecord.type == "income")
    expense_query = select(func.sum(FinancialRecord.amount)).where(FinancialRecord.type == "expense")
    
    income_result = await db.execute(income_query)
    expense_result = await db.execute(expense_query)
    
    income = income_result.scalar() or 0.0
    expenses = expense_result.scalar() or 0.0
    
    return {
        "total_income": income,
        "total_expenses": expenses,
        "net_balance": income - expenses
    }

@router.get("/category-totals", response_model=List[CategoryTotal])
async def get_category_totals(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Get totals grouped by category.
    """
    query = select(
        FinancialRecord.category,
        func.sum(FinancialRecord.amount).label("total"),
        FinancialRecord.type
    ).group_by(FinancialRecord.category, FinancialRecord.type)
    
    result = await db.execute(query)
    rows = result.all()
    
    return [{"category": r[0], "total": r[1], "type": r[2]} for r in rows]

@router.get("/trends", response_model=List[MonthlyTrend])
async def get_trends(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Get monthly income and expense trends.
    """
    # Fixed SQLAlchemy 2.0 case syntax (using positional elements or dict-style)
    # The error "is now passed as a series of positional elements, rather than as a list"
    # means we should use case((cond, value), else_=...) instead of case([(cond, value)], else_=...).
    query = select(
        func.strftime("%Y-%m", FinancialRecord.date).label("month"),
        func.sum(case((FinancialRecord.type == "income", FinancialRecord.amount), else_=0)).label("income"),
        func.sum(case((FinancialRecord.type == "expense", FinancialRecord.amount), else_=0)).label("expenses")
    ).group_by("month").order_by("month")
    
    result = await db.execute(query)
    rows = result.all()
    
    return [{"month": r[0], "income": r[1], "expenses": r[2]} for r in rows]
