"""Prompt-to-spec parsing with an optional LLM hook and deterministic fallback."""

import json
import os
import re
from urllib.request import Request, urlopen
from typing import Any

from .models import SimulationConfig, SimulationType


def parse_prompt(prompt: str) -> SimulationConfig:
    """Convert a prompt into a bounded simulation spec.

    The local parser intentionally remains available without credentials so the API
    works in development and tests. An OpenAI-compatible adapter can be added behind
    this function later without changing the API contract.
    """
    llm_config = _parse_with_configured_provider(prompt)
    if llm_config is not None:
        return llm_config

    text = prompt.lower()
    if any(word in text for word in ("epidemic", "disease", "infection", "virus", "sir")):
        population = _number(text, r"(?:population|people)\s*(?:of|=)?\s*(\d+)", 1000)
        infection_rate = _number(text, r"(?:infection|transmission)\s*(?:rate|probability)?\s*(?:of|=)?\s*(0?\.\d+|1(?:\.0)?)", 0.08)
        recovery_rate = _number(text, r"recovery\s*(?:rate|probability)?\s*(?:of|=)?\s*(0?\.\d+|1(?:\.0)?)", 0.05)
        return SimulationConfig(
            type=SimulationType.epidemic,
            parameters={"population": min(population, 100_000), "initial_infected": 1, "infection_rate": infection_rate, "recovery_rate": recovery_rate},
            explanation="A simple SIR-style epidemic model with susceptible, infected, and recovered populations.",
        )
    if any(word in text for word in ("predator", "prey", "wolves", "rabbits", "lotka")):
        return SimulationConfig(
            type=SimulationType.predator_prey,
            parameters={"prey": _number(text, r"(?:prey|rabbits)\s*(?:of|=)?\s*(\d+)", 80), "predators": _number(text, r"(?:predator|wolves)\s*(?:of|=)?\s*(\d+)", 12)},
            explanation="A discrete Lotka-Volterra-inspired predator-prey model.",
        )
    return SimulationConfig(
        type=SimulationType.random_walk,
        parameters={"agents": _number(text, r"(?:agents|walkers|particles)\s*(?:of|=)?\s*(\d+)", 1), "step_size": _number(text, r"step\s*(?:size)?\s*(?:of|=)?\s*(\d+(?:\.\d+)?)", 1.0)},
        explanation="A bounded 2D random-walk simulation for exploring stochastic motion.",
    )


def parse_llm_json(raw: str) -> SimulationConfig:
    """Validate a future provider's JSON output against the same contract."""
    payload: dict[str, Any] = json.loads(raw)
    return SimulationConfig.model_validate(payload)


def _parse_with_configured_provider(prompt: str) -> SimulationConfig | None:
    """Use an OpenAI-compatible endpoint when explicitly configured.

    The endpoint is opt-in so local development never depends on a network call.
    Invalid provider responses fall back to the local parser rather than exposing
    arbitrary model output to the simulation engines.
    """
    endpoint = os.getenv("SIMULATION_LLM_URL")
    if not endpoint:
        return None
    payload = {
        "model": os.getenv("SIMULATION_LLM_MODEL", "gpt-4o-mini"),
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "Return only JSON matching {type: random_walk|epidemic|predator_prey, parameters: object, explanation: string}. Keep parameters numeric and bounded."},
            {"role": "user", "content": prompt},
        ],
    }
    headers = {"Content-Type": "application/json"}
    api_key = os.getenv("SIMULATION_LLM_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        request = Request(endpoint, data=json.dumps(payload).encode(), headers=headers, method="POST")
        with urlopen(request, timeout=20) as response:
            body = json.loads(response.read().decode())
        content = body["choices"][0]["message"]["content"]
        return parse_llm_json(content)
    except (OSError, KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError):
        return None


def _number(text: str, pattern: str, default: float | int) -> float | int:
    match = re.search(pattern, text)
    if not match:
        return default
    value = float(match.group(1))
    return int(value) if value.is_integer() else value

