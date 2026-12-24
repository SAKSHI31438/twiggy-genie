
from app.agent.genie_agent import (
    build_mcp_tools,
    make_thread_id
)


def test_agent_has_required_mcp_tools():
    tools = build_mcp_tools(
        "fake-test-token",
        {}
    )

    tool_names = {
        tool.name for tool in tools
    }

    expected_tools = {
        "search_restaurants",
        "get_menu",
        "add_to_cart",
        "remove_from_cart",
        "view_cart",
        "preview_order",
        "track_order",
        "cancel_order",
        "get_order_history",
        "get_my_favorites",
        "remember_favorite_dish",
        "find_my_usual_order"
    }

    assert tool_names == expected_tools


def test_agent_cannot_place_order_directly():
    tools = build_mcp_tools(
        "fake-test-token",
        {}
    )

    tool_names = {
        tool.name for tool in tools
    }

    assert "place_order" not in tool_names


def test_conversation_memory_is_user_isolated():
    thread_a = make_thread_id(
        "user-1",
        "conversation-1"
    )

    thread_b = make_thread_id(
        "user-2",
        "conversation-1"
    )

    assert thread_a != thread_b


def test_different_conversations_are_isolated():
    thread_a = make_thread_id(
        "user-1",
        "conversation-1"
    )

    thread_b = make_thread_id(
        "user-1",
        "conversation-2"
    )

    assert thread_a != thread_b
