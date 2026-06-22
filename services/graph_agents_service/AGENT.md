# AGENT.md

## Module role

`services/graph_agents_service/` is the active Graph Agents service.

It is intended to host LangGraph-based agents behind a FastAPI API surface.
For current graph-agents work, this folder is the source of truth.

## Runtime summary

- framework: FastAPI
- templating: Jinja2
- client behavior: Vue runtime in browser
- agent runtime target: LangGraph
- static files: served by FastAPI from `static/`
- main entrypoint: `services/graph_agents_service/main.py`
- container dependency file: `requirements/graph_agents.txt`
- local dev port: `8040`

## Route contract

Current supported routes:

- `/`
  - redirects to `/graph-agents`
- `/graph-agents`
  - landing page
- `/api/agents/invoke`
- `/graph-agents/api/agents/invoke`
  - agent invocation API
- `/api/health`
- `/graph-agents/api/health`
  - health API

The duplicated API paths exist to keep local/direct usage and reverse-proxy-prefixed usage flexible.

## Static/runtime requirements

Graph Agents depends on a local Vue runtime file:

- `services/graph_agents_service/static/vendor/vue/vue.global.prod.js`

Do not replace this with a CDN URL.
This project targets closed-network deployment.

## Template rules

Template file:

- `services/graph_agents_service/templates/index.html`

Important rule:

- Vue bindings inside the Jinja template must use `[[ ... ]]`, not `{{ ... }}`.

## Agent direction

This service is currently scaffolded for LangGraph integration.

Expected future responsibilities:

- register multiple named agents
- translate HTTP requests into graph state
- execute LangGraph workflows safely
- return structured outputs for upstream callers or UI clients

## Prefix handling

Graph Agents is prefix-aware.

Current rule:

- page and static asset generation should keep working when accessed via `/graph-agents`
- reverse proxies should not strip the prefix unless the app is updated accordingly

The template receives `base_path` from the server and uses it for:

- static Vue script loading
- API fetch target construction

## Quick validation

```powershell
uvicorn services.graph_agents_service.main:app --host 127.0.0.1 --port 8040 --reload
```

Check:

- `http://127.0.0.1:8040/graph-agents`
- `http://127.0.0.1:8040/graph-agents/api/health`
