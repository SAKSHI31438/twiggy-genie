
from contextvars import ContextVar


current_mcp_user: ContextVar[dict | None] = ContextVar(
    "current_mcp_user",
    default=None
)


def get_mcp_user() -> dict:
    user = current_mcp_user.get()

    if user is None:
        raise PermissionError("Authentication required")

    return user
