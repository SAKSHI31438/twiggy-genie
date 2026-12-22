
import asyncio
import json

from mcp import Client
from mcp.client.oauth import BearerAuth

from app.core.config import MCP_SERVER_URL


async def call_mcp_tool_async(
    access_token: str,
    tool_name: str,
    arguments: dict
) -> str:

    auth = BearerAuth(
        access_token,
        allow_insecure_http=True
    )

    async with Client(
        MCP_SERVER_URL,
        auth=auth
    ) as client:

        result = await client.call_tool(
            tool_name,
            arguments
        )

        if getattr(result, "isError", False):
            raise RuntimeError(
                f"MCP tool failed: {tool_name}"
            )

        structured = getattr(
            result,
            "structured_content",
            None
        )

        if structured is not None:
            return json.dumps(
                structured,
                default=str
            )

        text_parts = []

        for item in result.content:
            if hasattr(item, "text"):
                text_parts.append(item.text)

        return "\n".join(text_parts)


def call_mcp_tool(
    access_token: str,
    tool_name: str,
    arguments: dict
) -> str:

    return asyncio.run(
        call_mcp_tool_async(
            access_token,
            tool_name,
            arguments
        )
    )
