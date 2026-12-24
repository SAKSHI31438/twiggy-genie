
import asyncio

from mcp import Client

from app.mcp_server.server import mcp


REQUIRED_TOOLS = {
    "search_restaurants",
    "get_menu",
    "add_to_cart",
    "remove_from_cart",
    "view_cart",
    "preview_order",
    "place_order",
    "track_order",
    "cancel_order"
}


def test_all_required_tools_are_registered():

    async def inspect_tools():
        async with Client(mcp) as client:
            result = await client.list_tools()

            return {
                tool.name
                for tool in result.tools
            }

    actual_tools = asyncio.run(inspect_tools())

    assert actual_tools == REQUIRED_TOOLS
