from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="graph-agents-service")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.mount(
    "/graph-agents/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="graph-agents-static",
)


class AgentRequest(BaseModel):
    agent: str = "default"
    message: str


def get_base_path(request: Request, default_prefix: str = "/graph-agents") -> str:
    forwarded_prefix = request.headers.get("x-forwarded-prefix", "").rstrip("/")
    return forwarded_prefix or default_prefix


def build_agent_plan(agent: str, message: str) -> dict:
    normalized = " ".join(message.split())
    return {
        "agent": agent,
        "input": normalized,
        "steps": [
            "Receive API request",
            "Load LangGraph agent definition",
            "Build graph state from request message",
            "Execute graph workflow",
            "Return structured response payload",
        ],
        "status": "stub",
    }


def render_graph_agents_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={
            "base_path": get_base_path(request),
        },
    )


@app.get("/", response_class=RedirectResponse, include_in_schema=False)
async def graph_agents_root() -> RedirectResponse:
    return RedirectResponse(url="/graph-agents", status_code=307)


@app.get("/graph-agents", response_class=HTMLResponse)
@app.get("/graph-agents/", response_class=HTMLResponse, include_in_schema=False)
async def graph_agents_index(request: Request) -> HTMLResponse:
    return render_graph_agents_page(request)


@app.post("/api/agents/invoke", response_class=JSONResponse)
@app.post("/graph-agents/api/agents/invoke", response_class=JSONResponse)
async def invoke_agent(agent_request: AgentRequest) -> JSONResponse:
    plan = build_agent_plan(agent_request.agent, agent_request.message)
    return JSONResponse(
        {
            "agent": plan["agent"],
            "message": plan["input"],
            "status": plan["status"],
            "plan": plan["steps"],
            "output": (
                "Graph agent execution is scaffolded. "
                "Connect a LangGraph workflow to replace this stub response."
            ),
        }
    )


@app.get("/api/health", response_class=JSONResponse)
@app.get("/graph-agents/api/health", response_class=JSONResponse)
async def graph_agents_health() -> JSONResponse:
    return JSONResponse({"service": "graph_agents", "status": "ok"})
