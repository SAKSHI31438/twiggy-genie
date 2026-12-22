
from starlette.responses import JSONResponse

from app.auth.security import decode_access_token
from app.database.connection import db
from app.mcp_server.context import current_mcp_user


users_collection = db["users"]


def get_user_from_token(token: str) -> dict:
    """Verify a Phase 2 JWT and retrieve its user."""

    payload = decode_access_token(token)
    user_id = payload.get("sub")

    if not user_id:
        raise ValueError("Token has no user identity")

    user = users_collection.find_one({"id": user_id})

    if not user:
        raise ValueError("User does not exist")

    user.pop("_id", None)
    user.pop("password_hash", None)

    return user


class MCPBearerAuthMiddleware:
    """Protect the MCP HTTP endpoint with JWT bearer authentication."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")

        # Only protect MCP requests, not normal REST endpoints.
        if path not in ("/mcp", "/mcp/"):
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        authorization = headers.get(b"authorization", b"").decode(
            "utf-8", errors="ignore"
        )

        scheme, separator, token = authorization.partition(" ")

        if (
            not separator
            or scheme.lower() != "bearer"
            or not token.strip()
        ):
            response = JSONResponse(
                status_code=401,
                content={"detail": "Bearer authentication required"},
                headers={"WWW-Authenticate": "Bearer"}
            )
            await response(scope, receive, send)
            return

        try:
            user = get_user_from_token(token.strip())
        except Exception:
            response = JSONResponse(
                status_code=401,
                content={"detail": "Invalid or expired bearer token"},
                headers={"WWW-Authenticate": "Bearer"}
            )
            await response(scope, receive, send)
            return

        context_token = current_mcp_user.set(user)

        try:
            await self.app(scope, receive, send)
        finally:
            current_mcp_user.reset(context_token)
