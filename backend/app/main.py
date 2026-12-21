
from fastapi import FastAPI

from app.database.connection import db
from app.api.routes import auth, users, evaluation

app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering platform using MCP",
    version="1.0.0",
)

# Prevent duplicate user email registrations
db["users"].create_index("email", unique=True)
db["users"].create_index("id", unique=True)

# Authentication APIs
app.include_router(
    auth.router,
    prefix="/api/auth",
    tags=["Authentication"],
)

# User profile and address APIs
app.include_router(
    users.router,
    prefix="/api/users",
    tags=["User Profile"],
)

# Evaluation API
app.include_router(
    evaluation.router,
    prefix="/api/eval",
    tags=["Evaluation"],
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Twiggy Genie API",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Twiggy Genie Backend",
    }
