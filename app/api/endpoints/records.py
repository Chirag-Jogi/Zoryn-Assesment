from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from datetime import datetime
from app.api import deps
from app.db.session import get_db
from app.models.record import FinancialRecord, RecordType
from app.models.user import User, UserRole
from app.schemas.record import FinancialRecordCreate, FinancialRecordUpdate, FinancialRecord as RecordSchema

router = APIRouter()

@router.post("/", response_model=RecordSchema)
async def create_record(
    *,
    db: AsyncSession = Depends(get_db),
    record_in: FinancialRecordCreate,
    current_user: User = Depends(deps.check_role([UserRole.ADMIN, UserRole.ANALYST]))
) -> Any:
    """
    Create a new financial record. 
    Only Admin and Analysts are allowed to create records.
    """
    db_record = FinancialRecord(
        **record_in.dict(exclude={"date"}),
        date=record_in.date or datetime.utcnow(),
        owner_id=current_user.id
    )
    db.add(db_record)
    await db.commit()
    await db.refresh(db_record)
    return db_record

@router.get("/", response_model=List[RecordSchema])
async def read_records(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    type: Optional[RecordType] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Retrieve all records with filtering support.
    Accessible by all authenticated users (Admin, Analyst, Viewer).
    """
    query = select(FinancialRecord)
    
    if type:
        query = query.filter(FinancialRecord.type == type)
    if category:
        query = query.filter(FinancialRecord.category == category)
    if start_date:
        query = query.filter(FinancialRecord.date >= start_date)
    if end_date:
        query = query.filter(FinancialRecord.date <= end_date)
        
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@router.put("/{record_id}", response_model=RecordSchema)
async def update_record(
    *,
    db: AsyncSession = Depends(get_db),
    record_id: int,
    record_in: FinancialRecordUpdate,
    current_user: User = Depends(deps.check_role([UserRole.ADMIN]))
) -> Any:
    """
    Update a financial record. 
    ADMIN ONLY.
    """
    query = select(FinancialRecord).where(FinancialRecord.id == record_id)
    result = await db.execute(query)
    db_record = result.scalar_one_or_none()
    
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
        
    update_data = record_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_record, field, value)
        
    db.add(db_record)
    await db.commit()
    await db.refresh(db_record)
    return db_record

@router.delete("/{record_id}", response_model=RecordSchema)
async def delete_record(
    *,
    db: AsyncSession = Depends(get_db),
    record_id: int,
    current_user: User = Depends(deps.check_role([UserRole.ADMIN]))
) -> Any:
    """
    Delete a financial record. 
    ADMIN ONLY.
    """
    query = select(FinancialRecord).where(FinancialRecord.id == record_id)
    result = await db.execute(query)
    db_record = result.scalar_one_or_none()
    
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    await db.delete(db_record)
    await db.commit()
    return db_record
