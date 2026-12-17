import random
import math
from typing import Any

from .models import SimulationConfig, SimulationType


def run(config: SimulationConfig, steps: int, seed: int) -> list[dict[str, Any]]:
    if config.type is SimulationType.epidemic:
        return _epidemic(config, steps)
    if config.type is SimulationType.predator_prey:
        return _predator_prey(config, steps)
    return _random_walk(config, steps, seed)


def _random_walk(config: SimulationConfig, steps: int, seed: int) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    agents = min(int(config.parameters.get("agents", 1)), 1000)
    step_size = float(config.parameters.get("step_size", 1.0))
    positions = [[0.0, 0.0] for _ in range(agents)]
    frames = []
    for step in range(steps + 1):
        frames.append({"step": step, "agents": [{"x": round(x, 4), "y": round(y, 4)} for x, y in positions]})
        for position in positions:
            angle = rng.random() * 6.283185307179586
            position[0] += step_size * math.cos(angle)
            position[1] += step_size * math.sin(angle)
    return frames


def _epidemic(config: SimulationConfig, steps: int) -> list[dict[str, Any]]:
    total = int(config.parameters.get("population", 1000))
    infected = min(int(config.parameters.get("initial_infected", 1)), total)
    recovered = 0
    rate = float(config.parameters.get("infection_rate", 0.08))
    recovery = float(config.parameters.get("recovery_rate", 0.05))
    frames = []
    for step in range(steps + 1):
        susceptible = max(total - infected - recovered, 0)
        frames.append({"step": step, "susceptible": round(susceptible, 4), "infected": round(infected, 4), "recovered": round(recovered, 4)})
        new_infections = min(susceptible, susceptible * rate * infected / max(total, 1))
        new_recoveries = infected * recovery
        infected += new_infections - new_recoveries
        recovered += new_recoveries
    return frames


def _predator_prey(config: SimulationConfig, steps: int) -> list[dict[str, Any]]:
    prey = float(config.parameters.get("prey", 80))
    predators = float(config.parameters.get("predators", 12))
    frames = []
    for step in range(steps + 1):
        frames.append({"step": step, "prey": round(max(prey, 0), 4), "predators": round(max(predators, 0), 4)})
        births = 0.035 * prey
        predation = 0.0015 * prey * predators
        predator_change = 0.0008 * prey * predators - 0.04 * predators
        prey += births - predation
        predators += predator_change
    return frames

