from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Kind = Literal["number", "category", "date", "datetime", "boolean", "identifier", "text"]
Key = Annotated[str, Field(pattern=r"^[cf][0-9]{1,3}$")]
Name = Annotated[str, Field(min_length=1, max_length=100)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class RenameColumns(Contract):
    labels: dict[Key, Name] = Field(min_length=1, max_length=64)
    calculation_names: list[Name] = Field(default_factory=list, max_length=12)


class ImportOptions(Contract):
    sheet: str | None = None
    header: int | None = Field(None, ge=1, le=100)
    types: dict[Key, Kind] = {}
    labels: dict[Key, Name] = {}
    fill_blanks: dict[Key, Annotated[str, Field(max_length=1024)]] = {}
    publish: bool = False


class Column(Contract):
    original_name: str | None = None
    id: Key
    name: Name
    kind: Kind
    inferred: Kind
    missing: int
    invalid: int
    unique: int
    stats: str = ""
    choices: list[str] = []
    control: str = ""


class Profile(Contract):
    name: str
    sheet: str | None
    sheets: list[str]
    header: int
    rows: int
    duplicates: int
    columns: list[Column]
    warnings: list[str]
    digest: str
    preview: list[list[str]]
    id: str | None = None


class Formula(Contract):
    id: Annotated[str, Field(pattern=r"^f[0-9]{1,3}$")]
    name: Name
    left: Key
    right: Key
    op: Literal["+", "-", "*", "/", "percent"]
    precision: int = Field(2, ge=0, le=6)


class Predicate(Contract):
    field: Key
    mode: Literal["range", "in", "contains", "exact", "missing"]
    values: list[Annotated[str, Field(max_length=1024)]] = Field(max_length=500)


class Filters(Contract):
    join: Literal["and", "or"] = "and"
    items: list[Predicate] = Field(default_factory=list, max_length=64)


class Chart(Contract):
    kind: Literal["bar", "line", "pie", "scatter", "kpi", "table"]
    title: Name
    x: Key | None = None
    y: Key | None = None
    agg: Literal["count", "distinct", "sum", "average", "min", "max", "median"] = "count"
    local: Filters = Filters()


class Query(Contract):
    formulas: list[Formula] = Field(default_factory=list, max_length=12)
    filters: Filters = Filters()
    chart: Chart | None = None


class Result(Contract):
    count: int
    warnings: list[str]
    rows: list[list[str | float | int | None]]
    labels: list[str]
    kind: str
    precision: int = 2
    title: str = ""
    total: int
    keys: list[str] = []
