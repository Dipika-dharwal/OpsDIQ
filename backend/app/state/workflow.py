from dataclasses import dataclass, field
from typing import Literal, TypedDict

import pandas as pd
from app.repositories.local import Catalog
from app.schemas.contracts import Column, ImportOptions, Profile, Query, Result


class State(TypedDict, total=False):
    scope: str
    dataset: str
    status: Literal["running", "select_sheet", "ready", "failed"]
    error: str
    rows: int
    grouped: bool
    step: str


@dataclass
class ImportJob:
    catalog: Catalog
    name: str
    raw: bytes
    opts: ImportOptions
    sheets: list[str] = field(default_factory=list)
    sheet: str | None = None
    parsed: tuple | None = None
    inferred: dict = field(default_factory=dict)
    profile: Profile | None = None
    frame: pd.DataFrame | None = None


@dataclass
class AnalysisJob:
    catalog: Catalog
    query: Query
    fields: dict[str, Column] = field(default_factory=dict)
    frame: pd.DataFrame | None = None
    warnings: list[str] = field(default_factory=list)
    result: Result | None = None
