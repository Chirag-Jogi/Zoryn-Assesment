# 📊 Finance Data Processing & Access Control Backend (Async)

A high-performance, production-grade FastAPI backend for financial record management, featuring Asynchronous SQLAlchemy 2.0, Robust RBAC (Role-Based Access Control), and Structured Logging.

---

## 🚀 Key Features

- **⚡ Full Async Architecture**: Migrated from sync to a fully non-blocking I/O stack using `FastAPI` + `SQLAlchemy 2.0` + `aiosqlite`.
- **🛡️ Secure Access Control**: Multi-tier RBAC system ensuring users (Admin, Analyst, Viewer) only access permitted operations.
- **📈 Advanced Analytics**: Real-time dashboard trends and category summations with complex SQL aggregations.
- **📝 Structured Logging**: Persistent file and console logging with automatic directory management.
- **🧹 Production Ready**: Global exception handling, standardized JSON responses, and type-safe schemas.

---

## 🛠️ Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database**: [SQLite](https://www.sqlite.org/) (via [aiosqlite](https://github.com/encode/aiosqlite))
- **ORM**: [SQLAlchemy 2.0](https://www.sqlalchemy.org/) (Async Extension)
- **Auth**: [JWT](https://jwt.io/) (jose) & [Passlib](https://passlib.readthedocs.io/) (bcrypt)
- **Validation**: [Pydantic v2](https://docs.pydantic.dev/)

---

## ⚙️ Quick Setup

### 1. Environment Preparation
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Seeding (Essential)
Run the asynchronous seeding script to generate tables and mock data:
```bash
python scripts/seed_db.py
```
*Creates: 1 Admin, 1 Analyst, 1 Viewer, and multiple financial records.*

### 3. Launching the API
```bash
uvicorn app.main:app --reload
```
The server will be available at: **http://127.0.0.1:8000**

---

## 🧪 Testing & Verification

### Interactive Documentation (Swagger)
Navigate to [/docs](http://127.0.0.1:8000/docs) to interact with the API directly.
1. Use `POST /auth/login` to get an access token.
2. Click **Authorize** and paste the token.

### Automated Edge Case Testing
We provide a dedicated script to verify security and logic stability:
```bash
python scripts/test_api.py
```
This tests:
- Duplicate registration prevention.
- Role-based permission enforcement (403 Forbidden checks).
- Dashboard data consistency.

---

## 🏗️ Architecture & Trade-offs

### Why Asynchronous SQLite?
Traditional SQLite is synchronous. By utilizing `aiosqlite` and SQLAlchemy's `AsyncSession`, we achieve non-blocking database interactions, allowing the backend to handle a significantly higher number of concurrent requests without thread-pool exhaustion.

### Unified Role Dependency
Permissions are enforced via a declarative dependency system (`check_role` in `app/api/deps.py`). This allows us to protect entire groups of endpoints with a single line of code, reducing boilerplate and human error.

---

## 👤 RBAC Matrix

| Operation | Admin | Analyst | Viewer |
| :--- | :---: | :---: | :---: |
| View Records | ✅ | ✅ | ✅ |
| Create Records | ✅ | ✅ | ❌ |
| Update/Delete | ✅ | ❌ | ❌ |
| View Dashboard | ✅ | ✅ | ✅ |

---

## 📝 Additional Notes
- **Logs**: Persistent logs are stored in `logs/app.log`.
- **Database**: The system uses `finance.db` (local SQLite) for maximum portability.
- **Development**: The project follows a strict separation of concerns (Models -> Schemas -> Endpoints).
