"""Tests for health check endpoint."""

import pytest


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test health check returns expected data."""
    response = await client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "environment" in data
    assert "timestamp" in data
    assert "line_configured" in data
    assert "database_enabled" in data


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test root endpoint returns app info."""
    response = await client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "LINE Bot PoC"
    assert "version" in data
