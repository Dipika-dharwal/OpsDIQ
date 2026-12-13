from dataclasses import dataclass
from typing import TypedDict

from app.llm.local import Interpreter
from app.repositories.local import Catalog


class CalculationState(TypedDict, total=False):
    dataset: str
    version: str
    requirement: str
    history: list[dict]
    formulas: list[dict]
    metric_names: list[str]
    intent: dict
    proposal: dict
    revision: int
    validation: str
    preview_ref: str
    status: str
    question: str
    feedback: str
    approved: bool
    executed: bool


@dataclass
class CalculationJob:
    store: Catalog
    scope: str
    model: Interpreter
    preview: dict | None = None
