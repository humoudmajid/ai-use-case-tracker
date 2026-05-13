import pytest
from fastapi.testclient import TestClient
from main import app
from db import get_db

client = TestClient(app)


def clear_db():
    conn = get_db()
    conn.execute("DELETE FROM usecases")
    conn.commit()
    conn.close()


def insert_usecase(ai_tool: str, time_saved_minutes: int):
    import uuid
    conn = get_db()
    conn.execute(
        "INSERT INTO usecases (id, title, body, ai_tool, time_saved_minutes) VALUES (?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), "Test title", "Test body", ai_tool, time_saved_minutes)
    )
    conn.commit()
    conn.close()


# Empty database returns zeros not null or 500
def test_stats_empty_database():
    clear_db()
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_time_saved"] == 0
    assert data["per_tool"] == []


# Single use case returns correct totals
def test_stats_single_usecase():
    clear_db()
    insert_usecase("Claude", 30)
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_time_saved"] == 30
    assert len(data["per_tool"]) == 1
    assert data["per_tool"][0]["ai_tool"] == "Claude"
    assert data["per_tool"][0]["use_case_count"] == 1
    assert data["per_tool"][0]["total_time_saved"] == 30


# Multiple use cases for same tool aggregate correctly
def test_stats_multiple_usecases_same_tool():
    clear_db()
    insert_usecase("Claude", 30)
    insert_usecase("Claude", 45)
    insert_usecase("Claude", 25)
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_time_saved"] == 100
    assert len(data["per_tool"]) == 1
    assert data["per_tool"][0]["use_case_count"] == 3
    assert data["per_tool"][0]["total_time_saved"] == 100


# Multiple tools aggregate independently
def test_stats_multiple_tools():
    clear_db()
    insert_usecase("Claude", 30)
    insert_usecase("Claude", 20)
    insert_usecase("ChatGPT", 45)
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_time_saved"] == 95
    assert len(data["per_tool"]) == 2
    tools = {t["ai_tool"]: t for t in data["per_tool"]}
    assert tools["Claude"]["use_case_count"] == 2
    assert tools["Claude"]["total_time_saved"] == 50
    assert tools["ChatGPT"]["use_case_count"] == 1
    assert tools["ChatGPT"]["total_time_saved"] == 45


# TEXT stored as string still aggregates correctly (legacy data)
def test_stats_handles_text_time_saved():
    clear_db()
    conn = get_db()
    import uuid
    conn.execute(
        "INSERT INTO usecases (id, title, body, ai_tool, time_saved_minutes) VALUES (?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), "Test", "Test", "Claude", "30")
    )
    conn.commit()
    conn.close()
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_time_saved"] == 30
