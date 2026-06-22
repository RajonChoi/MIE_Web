from pathlib import Path

from pydantic import BaseModel
from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .dataframe_service import (
    SEARCH_FIELDS,
    apply_ai_plan,
    apply_basic_filters,
    build_ai_plan,
    build_empty_records,
    normalize_filters,
)
from .db import read_cmdb_columns, read_cmdb_dataframe

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="cmdb-service")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.mount("/cmdb/static", StaticFiles(directory=str(BASE_DIR / "static")), name="cmdb-static")

class ChatRequest(BaseModel):
    message: str


def get_base_path(request: Request, default_prefix: str = "/cmdb") -> str:
    forwarded_prefix = request.headers.get("x-forwarded-prefix", "").rstrip("/")
    return forwarded_prefix or default_prefix


def render_cmdb_page(request: Request) -> HTMLResponse:
    columns, metadata_source = read_cmdb_columns()
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={
            "base_path": get_base_path(request),
            "fields": SEARCH_FIELDS,
            "count": 0,
            "total": 0,
            "columns": columns,
            "initial_records": build_empty_records(columns),
            "metadata_source": metadata_source,
        },
    )


@app.get("/", response_class=RedirectResponse, include_in_schema=False)
async def cmdb_root() -> RedirectResponse:
    return RedirectResponse(url="/cmdb", status_code=307)


@app.get("/cmdb", response_class=HTMLResponse)
@app.get("/cmdb/", response_class=HTMLResponse, include_in_schema=False)
async def cmdb_index(request: Request) -> HTMLResponse:
    return render_cmdb_page(request)


@app.get("/api/search", response_class=JSONResponse)
@app.get("/cmdb/api/search", response_class=JSONResponse)
async def cmdb_search(
    keyword: str = Query(default=""),
    hostname: str = Query(default=""),
    service: str = Query(default=""),
    owner: str = Query(default=""),
    environment: str = Query(default=""),
    status: str = Query(default=""),
) -> JSONResponse:
    filters = normalize_filters(
        keyword=keyword,
        hostname=hostname,
        service=service,
        owner=owner,
        environment=environment,
        status=status,
    )
    source_df, data_source = read_cmdb_dataframe()
    result_df, _, query_text = apply_basic_filters(source_df, filters)
    return JSONResponse(
        {
            "count": len(result_df),
            "total": len(source_df),
            "filters": filters,
            "columns": list(source_df.columns),
            "records": result_df.to_dict(orient="records"),
            "query_text": query_text,
            "data_source": data_source,
        }
    )


@app.post("/api/chat", response_class=JSONResponse)
@app.post("/cmdb/api/chat", response_class=JSONResponse)
async def cmdb_chat(chat_request: ChatRequest) -> JSONResponse:
    source_df, data_source = read_cmdb_dataframe()
    plan = build_ai_plan(chat_request.message, source_df)
    result_df, query_text, _ = apply_ai_plan(source_df, plan)

    summary = (
        f"Returned {len(result_df)} rows from {len(source_df)} source rows"
        if not plan["group_by"]
        else f"Aggregated {len(source_df)} source rows by {plan['group_by']}"
    )

    return JSONResponse(
        {
            "message": chat_request.message,
            "summary": summary,
            "plan": plan,
            "columns": list(result_df.columns),
            "records": result_df.to_dict(orient="records"),
            "count": len(result_df),
            "total": len(source_df),
            "query_text": query_text,
            "data_source": data_source,
        }
    )


@app.get("/api/health", response_class=JSONResponse)
@app.get("/cmdb/api/health", response_class=JSONResponse)
async def cmdb_health() -> JSONResponse:
    return JSONResponse({"service": "cmdb", "status": "ok"})
