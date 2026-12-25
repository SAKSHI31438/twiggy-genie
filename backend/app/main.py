import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.transport_security import TransportSecuritySettings

from app.api.routes import agent
from app.database.connection import client, db
from app.api.routes import (
    auth,
    users,
    evaluation,
    restaurants,
    menus,
    cart,
    orders,
)
from app.mcp_server.server import mcp
from app.mcp_server.auth import MCPBearerAuthMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the MCP Streamable HTTP session manager.
    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="Twiggy Genie API",
    description="Food ordering API and remote MCP server",
    version="1.0.0",
    lifespan=lifespan,
)

# Apply bearer authentication to the MCP endpoint.
app.add_middleware(MCPBearerAuthMiddleware)

# Configure allowed browser origins through the backend environment.
# Example:
# CORS_ORIGINS=https://your-frontend.onrender.com,http://localhost:5173
cors_origins_raw = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
)
cors_origins = [
    origin.strip().rstrip("/")
    for origin in cors_origins_raw.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# User indexes
db["users"].create_index("email", unique=True)
db["users"].create_index("id", unique=True)

# Commerce indexes
db["carts"].create_index("user_id", unique=True)
db["orders"].create_index("order_id", unique=True)
db["orders"].create_index("user_id")
db["confirmations"].create_index("confirmation_id", unique=True)
db["confirmations"].create_index("user_id")

# API routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["User Profile"])
app.include_router(evaluation.router, prefix="/api/eval", tags=["Evaluation"])
app.include_router(restaurants.router, prefix="/api/restaurants", tags=["Restaurants"])
app.include_router(menus.router, prefix="/api/menus", tags=["Menus"])
app.include_router(cart.router, prefix="/api/cart", tags=["Cart"])
app.include_router(orders.router, prefix="/api/orders", tags=["Orders"])
app.include_router(agent.router, prefix="/api/agent", tags=["Genie AI Agent"])


@app.get("/")
def root():
    return {"message": "Welcome to Twiggy Genie API"}


@app.get("/health")
def health():
    # Make deployment health checks verify database reachability too.
    try:
        client.admin.command("ping")
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        ) from error

    return {
        "status": "healthy",
        "database": "connected",
    }


# Mount MCP after registering normal REST routes.
# The SDK's default Streamable HTTP path is /mcp.
mcp_transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    allowed_hosts=[
        "twiggy-genie-api-y8ve.onrender.com",
        "twiggy-genie-api-y8ve.onrender.com:*",
    ],
    allowed_origins=[
        "https://twiggy-genie-murex.vercel.app",
    ],
)

app.mount(
    "/",
    mcp.streamable_http_app(
        transport_security=mcp_transport_security
    ),
)

