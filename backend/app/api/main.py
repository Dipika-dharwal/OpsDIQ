import hashlib
import os
from functools import lru_cache
from pathlib import Path
from typing import Annotated
from urllib.parse import quote

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"
from app.graphs.workflows import analytics, ingestion, run, visualization
from app.llm.local import Interpreter, LocalModel
from app.repositories.local import Local
from app.schemas.assistant import Decision, Start
from app.schemas.contracts import ImportOptions, Profile, Query, RenameColumns, Result
from app.services.assistant import interact
from app.services.ingest import Invalid, relabel, require
from app.state.workflow import AnalysisJob, ImportJob
from fastapi import Depends, FastAPI, File, Form, Header, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.middleware.trustedhost import TrustedHostMiddleware

ROOT = Path(__file__).resolve().parents[3]
app = FastAPI(title="OpsDIQ", version="1.0")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])


@lru_cache
def catalog():
    return Local(Path(os.getenv("OPSDIQ_DATA_DIR", ROOT / "data")))


def session(x_ops_session: Annotated[str, Header(pattern="^[a-f0-9]{64}$")]):
    return hashlib.sha256(x_ops_session.encode()).hexdigest()


Scope = Annotated[str, Depends(session)]
Store = Annotated[Local, Depends(catalog)]


def error(message, status=422):
    return JSONResponse({"error": message}, status_code=status)


@app.middleware("http")
async def envelope(request: Request, call_next):
    if request.method == "POST":
        if request.headers.get("origin") not in (None, "http://" + request.headers.get("host", "")):
            return error("Invalid origin.", 403)
        length = request.headers.get("content-length", "")
        if (
            not length.isdigit()
            or int(length) > 5_100_000
            or request.headers.get("transfer-encoding")
        ):
            return error("Request too large. Choose a file up to 5 MB.", 413)
    try:
        response = await call_next(request)
    except Exception:  # noqa: BLE001 - keep untrusted content out of client errors
        return error("Processing failed. Check the input and retry.", 500)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.exception_handler(Invalid)
async def invalid(req, exc):
    return error(str(exc))


@app.exception_handler(LookupError)
async def missing(req, exc):
    return error("Dataset unavailable in this session.", 404)


@app.exception_handler(RequestValidationError)
async def validation(req, exc):
    return error("Check field names, calculation operators, types and limits.")


@app.post("/api/v1/import")
def upload(
    scope: Scope,
    store: Store,
    file: Annotated[UploadFile, File()],
    options: Annotated[str, Form()] = "{}",
) -> Profile | dict:
    try:
        opts = ImportOptions.model_validate_json(options)
    except ValidationError:
        raise Invalid("Check header row, unique nonempty labels and types.") from None
    raw = file.file.read(5000001)
    require(
        len(raw) <= int(os.getenv("OPSDIQ_MAX_UPLOAD_BYTES", "5000000")),
        "File exceeds the upload limit.",
    )
    job = ImportJob(store, Path(file.filename or "").name, raw, opts)
    state = run(ingestion, job, scope)
    if state["status"] == "select_sheet":
        return {"sheets": job.sheets}
    return job.profile


@app.get("/api/v1/datasets/{key}")
def open_dataset(key: str, scope: Scope, store: Store) -> Profile:
    return store.lookup(scope, key)


@app.post("/api/v1/datasets/{key}/labels")
def rename_columns(key: str, changes: RenameColumns, scope: Scope, store: Store) -> Profile:
    profile = store.lookup(scope, key)
    relabel(profile, changes)
    store.save_labels(scope, profile)
    return profile


@app.get("/api/v1/datasets/{key}/original", response_class=Response)
def download_original(key: str, scope: Scope, store: Store) -> Response:
    name, raw = store.original(scope, key)
    disposition = "attachment; filename*=UTF-8''" + quote(name, safe="")
    return Response(
        raw,
        media_type="application/octet-stream",
        headers={"Content-Disposition": disposition},
    )


@app.post("/api/v1/datasets/{key}/query")
def query(key: str, q: Query, scope: Scope, store: Store) -> Result:
    job = AnalysisJob(store, q)
    run(analytics, job, scope, key)
    if q.chart:
        run(visualization, job, scope, key)
    return job.result


Model = Annotated[Interpreter, Depends(LocalModel)]


@app.post("/api/v1/datasets/{key}/assistant")
def start_calculation(key: str, body: Start, scope: Scope, store: Store, model: Model):
    return interact(store, scope, key, model, start=body)


@app.get("/api/v1/datasets/{key}/assistant/{thread}")
def get_calculation(key: str, thread: str, scope: Scope, store: Store, model: Model):
    return interact(store, scope, key, model, thread=thread)


@app.post("/api/v1/datasets/{key}/assistant/{thread}")
def decide_calculation(
    key: str, thread: str, body: Decision, scope: Scope, store: Store, model: Model
):
    return interact(store, scope, key, model, thread=thread, decision=body)


dist = ROOT / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True))
