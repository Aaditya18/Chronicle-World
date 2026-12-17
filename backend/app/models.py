from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class SimulationType(str, Enum):
    random_walk = "random_walk"
    epidemic = "epidemic"
    predator_prey = "predator_prey"


class SimulationRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=4000)
    steps: int = Field(default=100, ge=1, le=5000)
    seed: int | None = Field(default=None, ge=0, le=2**32 - 1)

    @field_validator("prompt")
    @classmethod
    def normalize_prompt(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("prompt cannot be blank")
        return value


class SimulationConfig(BaseModel):
    type: SimulationType
    parameters: dict[str, float | int | str] = Field(default_factory=dict)
    explanation: str


class SimulationResult(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    prompt: str
    config: SimulationConfig
    steps: int
    seed: int
    data: list[dict[str, Any]]
    created_at: datetime = Field(default_factory=datetime.utcnow)

