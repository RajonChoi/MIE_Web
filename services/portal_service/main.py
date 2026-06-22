from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

PORTAL_LINKS = [
    {
        "tag": "SERVICE",
        "title": "Service Portal",
        "description": "Check core service status and operations tools in one place.",
        "href": "https://example.com/service",
        "footer": "Open service portal",
        "card_class": "card-1",
    },
    {
        "tag": "CMDB",
        "title": "CMDB Console",
        "description": "Jump straight into the CMDB page to search infrastructure inventory and review live dataframe results.",
        "href": "/cmdb/",
        "footer": "Go to CMDB",
        "card_class": "card-2",
        "is_button": True,
    },
    {
        "tag": "GUIDE",
        "title": "Docs Center",
        "description": "Open delivery guides, operations notes, and reference documents.",
        "href": "https://example.com/docs",
        "footer": "Read documents",
        "card_class": "card-3",
    },
    {
        "tag": "REQUEST",
        "title": "Request Desk",
        "description": "Track intake, improvement requests, and delivery handoffs.",
        "href": "https://example.com/request",
        "footer": "Create request",
        "card_class": "card-4",
    },
    {
        "tag": "AGENT",
        "title": "Graph Agents",
        "description": "Invoke LangGraph-powered agents through a dedicated API service surface.",
        "href": "/graph-agents/",
        "footer": "Open graph agents",
        "card_class": "card-5",
    },
    {
        "tag": "HELP",
        "title": "Support Center",
        "description": "Reach FAQs, runbooks, and support guidance quickly.",
        "href": "https://example.com/support",
        "footer": "Get support",
        "card_class": "card-6",
    },
    {
        "tag": "LOCAL",
        "title": "Notepad Sample",
        "description": "Sample card that targets the local Notepad executable. Browser security settings may block direct execution.",
        "href": "file:///C:/Windows/notepad.exe",
        "footer": "Try Notepad",
        "card_class": "card-3",
    },
    {
        "tag": "WEB",
        "title": "Google Sample",
        "description": "Sample card that opens Google in a browser tab. It will usually open in the system default browser.",
        "href": "https://www.google.com",
        "footer": "Open Google",
        "card_class": "card-4",
    },
]

app = FastAPI(title="portal-service")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.mount("/portal/static", StaticFiles(directory=str(BASE_DIR / "static")), name="portal-static")


def get_base_path(request: Request, default_prefix: str = "/portal") -> str:
    forwarded_prefix = request.headers.get("x-forwarded-prefix", "").rstrip("/")
    return forwarded_prefix or default_prefix


def render_portal_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={
            "base_path": get_base_path(request),
        },
    )


@app.get("/", response_class=RedirectResponse, include_in_schema=False)
async def portal_root() -> RedirectResponse:
    return RedirectResponse(url="/portal", status_code=307)


@app.get("/portal", response_class=HTMLResponse)
@app.get("/portal/", response_class=HTMLResponse, include_in_schema=False)
async def portal_index(request: Request) -> HTMLResponse:
    return render_portal_page(request)


@app.get("/api/navigation", response_class=JSONResponse)
@app.get("/portal/api/navigation", response_class=JSONResponse)
async def portal_navigation() -> JSONResponse:
    return JSONResponse({"items": PORTAL_LINKS})


@app.get("/api/health", response_class=JSONResponse)
@app.get("/portal/api/health", response_class=JSONResponse)
async def portal_health() -> JSONResponse:
    return JSONResponse({"service": "portal", "status": "ok"})
