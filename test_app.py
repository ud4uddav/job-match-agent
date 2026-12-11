from fastapi.testclient import TestClient

import agent
import main


def fake_ask_json(system, user):
    return {
        "requirements": ["Python"],
        "score": 80,
        "matched": ["Python"],
        "gaps": ["LangGraph"],
        "tips": ["Add an agent project"],
    }


def test_graph_returns_result(monkeypatch):
    monkeypatch.setattr(agent, "ask_json", fake_ask_json)
    out = agent.app.invoke({"job_ad": "ad", "cv": "cv"})
    assert out["result"]["score"] == 80


def test_api_match(monkeypatch):
    monkeypatch.setattr(agent, "ask_json", fake_ask_json)
    client = TestClient(main.api)
    r = client.post("/match", json={"job_ad": "ad", "cv": "cv"})
    assert r.status_code == 200
    assert r.json()["score"] == 80


def test_api_rejects_long_input():
    client = TestClient(main.api)
    r = client.post("/match", json={"job_ad": "x" * 6000, "cv": "cv"})
    assert r.status_code == 422     

def test_home_page():
    client = TestClient(main.api)
    r = client.get("/")
    assert r.status_code == 200
    assert "Job Match Agent" in r.text
