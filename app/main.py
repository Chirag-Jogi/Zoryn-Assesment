from fastapi import FastAPI, Depends
from app.api.endpoints import auth, records, dashboard
from app.api import deps
from app.api.errors import global_exception_handler
from app.core import logging
from app.db.session import engine, Base
from app.models import user, record # Ensure models are loaded
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager

# Setup Logging
logging.setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables asynchronously on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title="Finance Data Processing API",
    description="Backend for Finance Dashboard with RBAC (Async Edition)",
    version="1.1.0",
    swagger_ui_parameters={"persistAuthorization": True},
    lifespan=lifespan
)

# Register Global Exception Handler
app.add_exception_handler(Exception, global_exception_handler)

# Connect the "Paste" box for Swagger
http_bearer = HTTPBearer(auto_error=False)

# Include Routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(records.router, prefix="/records", tags=["records"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])

@app.get("/")
async def root():
    return {"message": "Welcome to the Finance API Assessment. Visit /docs for documentation."}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/me")
async def get_current_user_info(current_user: user.User = Depends(deps.get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_active": current_user.is_active
    }
