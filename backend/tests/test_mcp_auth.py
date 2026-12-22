
import pytest
from fastapi import FastAPI

from fastapi.testclient import TestClient

from app.mcp_server import auth
from app.mcp_server.auth import MCPBearerAuthMiddleware
from app.mcp_server.context import get_mcp_user


def create_test_app():
    """
    Create a lightweight FastAPI app for testing
    authentication middleware without starting MCP.
    """

    test_app = FastAPI()

    test_app.add_middleware(MCPBearerAuthMiddleware)

    @test_app.post("/mcp")
    async def fake_mcp_endpoint():
        user = get_mcp_user()
        return {"user_id": user["id"]}

    return test_app


def test_mcp_rejects_missing_token():
    test_app = create_test_app()

    with TestClient(test_app) as client:
        response = client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "ping"
            }
        )

    assert response.status_code == 401


def test_mcp_rejects_invalid_token(monkeypatch):
    def reject_token(token):
        raise ValueError("Invalid token")

    monkeypatch.setattr(
        auth,
        "get_user_from_token",
        reject_token
    )

    test_app = create_test_app()

    with TestClient(test_app) as client:
        response = client.post(
            "/mcp",
            headers={
                "Authorization": "Bearer invalid-token"
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "ping"
            }
        )

    assert response.status_code == 401


def test_mcp_accepts_authenticated_request(monkeypatch):
    monkeypatch.setattr(
        auth,
        "get_user_from_token",
        lambda token: {
            "id": "test-user-123",
            "diet": "veg",
            "allergens": [],
            "city": "Pune",
            "budget": 1000
        }
    )

    test_app = create_test_app()

    with TestClient(test_app) as client:
        response = client.post(
            "/mcp",
            headers={
                "Authorization": "Bearer valid-test-token"
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "ping"
            }
        )

    assert response.status_code == 200
    assert response.json()["user_id"] == "test-user-123"
