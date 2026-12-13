from typing import Annotated, Literal

from app.schemas.contracts import Chart, Contract, Formula, Key, Name
from pydantic import Field

Message = Annotated[str, Field(min_length=1, max_length=1500)]


class Start(Contract):
    requirement: Message
    formulas: list[Formula] = Field(default_factory=list, max_length=12)
    metric_names: list[Name] = Field(default_factory=list, max_length=12)


class Decision(Contract):
    action: Literal["approve", "refine", "cancel"]
    revision: int = Field(ge=1)
    feedback: Message | None = None


class Intent(Contract):
    op: Literal[
        "+",
        "-",
        "*",
        "/",
        "percent",
        "sum",
        "average",
        "min",
        "max",
        "median",
        "distinct",
        "count",
        "clarify",
        "unsupported",
    ]
    left: Key | None = None
    right: Key | None = None
    name: Name | None = None
    question: Annotated[str, Field(max_length=400)] | None = None


class Proposal(Contract):
    name: Name
    kind: Literal["row", "metric"]
    expression: str
    explanation: str
    inputs: list[str]
    output: Literal["number", "percentage"]
    conditions: list[str]
    spec: Formula | Chart
