from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_epidemic_simulation() -> None:
    response = client.post("/api/simulations", json={"prompt": "Model an epidemic in a population of 500 with infection rate 0.2", "steps": 4, "seed": 7})
    assert response.status_code == 201
    body = response.json()
    assert body["config"]["type"] == "epidemic"
    assert len(body["data"]) == 5
    assert body["seed"] == 7


def test_random_walk_is_deterministic() -> None:
    payload = {"prompt": "Simulate 3 particles taking a random walk", "steps": 3, "seed": 99}
    first = client.post("/api/simulations", json=payload).json()
    second = client.post("/api/simulations", json=payload).json()
    assert first["data"] == second["data"]


def test_invalid_prompt() -> None:
    response = client.post("/api/simulations", json={"prompt": "  "})
    assert response.status_code == 422


def test_world_lifecycle() -> None:
    created = client.post("/api/worlds?seed=11")
    assert created.status_code == 201
    world_id = created.json()["id"]
    initial = created.json()["world"]
    assert initial["year"] == -4000
    assert initial["active_civilizations"] == 6
    assert sum(1 for c in initial["civilizations"] if c["founding_reason"] == "cradle") == 6
    advanced = client.post(f"/api/worlds/{world_id}/control", json={"action": "advance", "years": 500})
    assert advanced.status_code == 200
    assert advanced.json()["world"]["year"] == -3500
    assert advanced.json()["world"]["population"] > 0


def test_world_seek_bounds() -> None:
    world_id = client.post("/api/worlds").json()["id"]
    response = client.post(f"/api/worlds/{world_id}/control", json={"action": "seek", "year": 3000})
    assert response.status_code == 400

