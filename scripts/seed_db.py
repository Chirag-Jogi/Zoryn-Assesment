import sys
import os
import asyncio
from datetime import datetime, timedelta
import random

# Force the project root into path for clean imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import AsyncSessionLocal, engine, Base
from app.models.user import User, UserRole
from app.models.record import FinancialRecord, RecordType
from app.core import security
from sqlalchemy import select

async def seed_data():
    """
    Populate the database with mock users and transactions 
    asynchronously using the new connection engine.
    """
    # 1. Create Tables First
    print("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # 2. Create Users
        print("Checking/Creating mock users...")
        users_to_create = [
            {"full_name": "Admin User", "email": "admin@example.com", "role": UserRole.ADMIN},
            {"full_name": "Analyst User", "email": "analyst@example.com", "role": UserRole.ANALYST},
            {"full_name": "Viewer User", "email": "viewer@example.com", "role": UserRole.VIEWER},
        ]
        
        db_users = []
        for u in users_to_create:
            query = select(User).where(User.email == u["email"])
            result = await db.execute(query)
            db_user = result.scalar_one_or_none()
            
            if not db_user:
                db_user = User(
                    full_name=u["full_name"],
                    email=u["email"],
                    hashed_password=security.get_password_hash("password123"),
                    role=u["role"]
                )
                db.add(db_user)
                print(f"Created {u['role']} user: {u['email']}")
            else:
                print(f"User {u['email']} already exists.")
            db_users.append(db_user)
        
        await db.commit()
        
        # 3. Create Financial Records (if empty)
        check_query = select(FinancialRecord).limit(1)
        result = await db.execute(check_query)
        if result.scalar_one_or_none():
            print("Records already exist, skipping record seeding.")
        else:
            print("Seeding mock financial records...")
            # We need an admin ID
            admin_query = select(User).where(User.role == UserRole.ADMIN)
            result = await db.execute(admin_query)
            admin = result.scalar_one_or_none()
            
            categories = {
                "income": ["Salary", "Freelance", "Investment", "Gift"],
                "expense": ["Rent", "Groceries", "Dining Out", "Transportation", "Utilities", "Health"]
            }
            
            now = datetime.utcnow()
            for month_back in range(4):
                month_date = now - timedelta(days=30 * month_back)
                
                # Income
                db.add(FinancialRecord(
                    amount=5000.0 + random.randint(0, 500),
                    type="income",
                    category="Salary",
                    description=f"Salary for {month_date.strftime('%B %Y')}",
                    date=month_date.replace(day=1),
                    owner_id=admin.id
                ))
                
                # Expenses
                for _ in range(5):
                    cat = random.choice(categories["expense"])
                    db.add(FinancialRecord(
                        amount=random.uniform(20.0, 500.0),
                        type="expense",
                        category=cat,
                        description=f"Expense for {cat}",
                        date=month_date.replace(day=random.randint(1, 28)),
                        owner_id=admin.id
                    ))
            
            await db.commit()
            print("Seeding complete! 🚀")

if __name__ == "__main__":
    asyncio.run(seed_data())
