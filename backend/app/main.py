from collections.abc import MutableMapping
from contextlib import asynccontextmanager
from typing import Any
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .engines import run
from .models import SimulationRequest, SimulationResult
from .parser import parse_prompt
from .world import ERA_END, ERA_START, WorldEngine

STORE: MutableMapping[UUID, SimulationResult] = {}
WORLD_STORE: MutableMapping[UUID, WorldEngine] = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    STORE.clear()
    WORLD_STORE.clear()
    yield
    STORE.clear()
    WORLD_STORE.clear()


app = FastAPI(title="Simulation AI Backend", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/app", StaticFiles(directory="frontend/web", html=True), name="web")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "simulation-ai-backend"}


@app.post("/api/simulations", response_model=SimulationResult, status_code=status.HTTP_201_CREATED)
def create_simulation(request: SimulationRequest) -> SimulationResult:
    seed = request.seed if request.seed is not None else 42
    config = parse_prompt(request.prompt)
    result = SimulationResult(prompt=request.prompt, config=config, steps=request.steps, seed=seed, data=run(config, request.steps, seed))
    STORE[result.id] = result
    return result


@app.get("/api/simulations", response_model=list[SimulationResult])
def list_simulations() -> list[SimulationResult]:
    return list(STORE.values())


@app.get("/api/simulations/{simulation_id}", response_model=SimulationResult)
def get_simulation(simulation_id: UUID) -> SimulationResult:
    result = STORE.get(simulation_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return result


@app.post("/api/worlds", status_code=status.HTTP_201_CREATED)
def create_world(seed: int = 42) -> dict:
    world_id = uuid4()
    WORLD_STORE[world_id] = WorldEngine(seed=seed)
    return {"id": world_id, "world": WORLD_STORE[world_id].snapshot()}


@app.get("/api/worlds/{world_id}")
def get_world(world_id: UUID) -> dict:
    world = WORLD_STORE.get(world_id)
    if world is None:
        raise HTTPException(status_code=404, detail="World not found")
    return {"id": world_id, "world": world.snapshot()}


@app.post("/api/worlds/{world_id}/control")
def control_world(world_id: UUID, command: dict) -> dict:
    world = WORLD_STORE.get(world_id)
    if world is None:
        raise HTTPException(status_code=404, detail="World not found")
    action = command.get("action")
    try:
        if action == "pause":
            world.paused = True
        elif action == "resume":
            world.paused = False
        elif action == "speed":
            world.speed = max(1, min(int(command.get("value", 1)), 10_000))
        elif action == "advance":
            world.advance(int(command.get("years", world.speed)))
        elif action == "seek":
            world.seek(int(command["year"]))
        elif action == "reset":
            world.reset()
        else:
            raise HTTPException(status_code=400, detail="action must be pause, resume, speed, advance, seek, or reset")
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return {"id": world_id, "world": world.snapshot(), "bounds": {"start": ERA_START, "end": ERA_END}}

