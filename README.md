# Simulation AI Backend

FastAPI backend for turning natural-language prompts into validated, executable simulations.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[test]"
python -m uvicorn backend.app.main:app --reload
```

OpenAPI documentation is available at `http://localhost:8000/docs`.
The browser dashboard is available at `http://localhost:8000/app`.

## Project layout

```text
backend/
  app/       FastAPI routes, simulation engines, and world model
  tests/     API tests
frontend/
  web/       Browser dashboard and map UI
pyproject.toml
```

## API

`POST /api/simulations`

```json
{
  "prompt": "Model an epidemic in a population of 1000 with infection rate 0.08",
  "steps": 120,
  "seed": 42
}
```

The response includes the generated simulation type, normalized parameters, explanation, and a time-series `data` array. Supported engines are `random_walk`, `epidemic`, and `predator_prey`. The parser is deliberately deterministic today; a provider adapter can replace `parse_prompt` while preserving the validated `SimulationConfig` contract.

## Fictional world simulator

Create a world beginning at 4000 BC (`-4000`) and ending at 2026 AD. It starts with six fictional cradle civilizations, then generates successor states through cultural splits, migrations, and collapse:

`POST /api/worlds?seed=42`

Then use `GET /api/worlds/{id}` and control time with `POST /api/worlds/{id}/control`:

```json
{"action": "advance", "years": 250}
```

Other actions are `pause`, `resume`, `speed` with a `value`, `seek` with a `year`, and `reset`. The world response includes fictional civilizations, color identifiers, active/fallen status, fall reasons, population, ancestry, gender, religion, social-role breakdowns, discoveries, and historical events. The model is deliberately fictional and deterministic by seed; it does not claim to reproduce real history.

Civilization falls now include structured incident records. Earthquakes expose magnitude, depth, epicenter, affected area, casualties, and infrastructure damage. Volcanic eruptions expose a fictional volcano name, VEI scale, duration, ashfall radius, affected area, and casualties. Wars expose the fictional war name, attacker and defender, regions, start/end years, duration, scale, losses, and displacement; war-start and war-end entries are added to the main timeline.

The dashboard now uses real physical Earth geography as its only map base, with randomized fictional civilization borders drawn directly over the world outline. Cradle civilizations have fixed geographic origin anchors, successor states form near their predecessor, and territory expansion is localized with deterministic randomness rather than scattering one civilization across the globe. Modern national borders and country names are omitted. It uses Leaflet/Esri physical map tiles, so it requires an internet connection in the browser.

Settlement history includes fictionalized migration waves beginning at 4000 BC, moving through western uplands, northern steppe corridors, South Asian riverlands, eastern riverlands, island Southeast Asia, Africa, Australia, and the American continents. Each migration adds a timeline event with route, destination, estimated migrants, carried technologies, and settlement pattern, then seeds new civilization anchors in that destination region.

The living world population has a hard global cap of 12 billion. The cumulative “people ever lived” statistic is not capped.

## Production notes

The current store is in-memory for a simple first backend slice. Before deployment, add persistent storage, authentication, request quotas, background jobs for long simulations, and a frontend for the timeline, maps, graphs, and civilization indicators.

