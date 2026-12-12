from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

HOUSES = ("A", "B", "C", "D")

class HouseInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    used: float = Field(ge=0, allow_inf_nan=False)
    generated: float = Field(ge=0, allow_inf_nan=False)

class SubmissionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    houses: dict[str, HouseInput]

class HouseResult(BaseModel):
    house: str
    used: float
    generated: float
    net_usage: float
    status: Literal["surplus", "deficit", "balanced"]

class Totals(BaseModel):
    used: float
    generated: float
    net_usage: float
    status: Literal["surplus", "deficit", "balanced"]
