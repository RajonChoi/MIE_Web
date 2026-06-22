# AGENTS.md

## Current focus

This repository is currently centered on two active FastAPI services:

- `portal`
  - source: `services/portal_service/`
  - canonical route: `/portal`
  - local dev port: `8101`
- `cmdb`
  - source: `services/cmdb_service/`
  - canonical route: `/cmdb`
  - local dev port: `8102`
- `graph_agents`
  - source: `services/graph_agents_service/`
  - canonical route: `/graph-agents`
  - local dev port: `8040`

`src/messenger/` may still exist as legacy reference material, but active agent work should move into `services/graph_agents_service/`.

## Source of truth

Active implementation:

- `services/portal_service/main.py`
- `services/portal_service/templates/index.html`
- `services/portal_service/AGENT.md`
- `services/cmdb_service/main.py`
- `services/cmdb_service/db.py`
- `services/cmdb_service/dataframe_service.py`
- `services/cmdb_service/templates/index.html`
- `services/cmdb_service/AGENT.md`
- `services/graph_agents_service/main.py`
- `services/graph_agents_service/templates/index.html`
- `services/graph_agents_service/AGENT.md`

Deployment/support assets currently relevant to portal/cmdb:

- `deploy/docker/portal.Dockerfile`
- `deploy/docker/cmdb.Dockerfile`
- `deploy/docker/graph_agents.Dockerfile`
- `deploy/nginx/nginx.conf`
- `deploy/k8s/portal-deployment.yaml`
- `deploy/k8s/portal-service.yaml`
- `deploy/k8s/cmdb-deployment.yaml`
- `deploy/k8s/cmdb-service.yaml`
- `deploy/k8s/graph-agents-deployment.yaml`
- `deploy/k8s/graph-agents-service.yaml`
- `deploy/k8s/ingress.yaml`
- `deploy/scripts/setup_vue_offline.sh`
- `pyproject.toml`
- `requirements.txt`
- `requirements/portal.txt`
- `requirements/cmdb.txt`
- `requirements/graph_agents.txt`

Legacy reference only:

- `src/portal/`
- `src/cmdb/`

Do not extend those legacy folders for new portal/cmdb work.

## Runtime rules

- Portal and CMDB are prefix-aware by themselves.
- Use `/portal` and `/cmdb` as the canonical user-facing paths.
- Reverse proxies should forward those prefixes without stripping them.
- Vue must be loaded from local static files only.
- Do not introduce CDN dependencies.
- In Jinja templates with Vue, Vue text bindings must use `[[ ... ]]`, not `{{ ... }}`.

## Portal summary

- FastAPI + Jinja + local Vue runtime
- navigation cards come from `PORTAL_LINKS` in `services/portal_service/main.py`
- current visual tone is dark, terminal-like, and operational
- health endpoints:
  - `/api/health`
  - `/portal/api/health`

## CMDB summary

- FastAPI + Jinja + local Vue runtime
- PostgreSQL-backed when configured
- sample fallback when DB config or driver is unavailable
- first page load shows schema headers only, with zero rows loaded
- search loads the full dataset into pandas, then filters in memory
- query trace panel shows the generated pandas-style steps
- right-side assistant panel derives safe pandas plans from natural-language requests
- health endpoints:
  - `/api/health`
  - `/cmdb/api/health`

## Graph Agents summary

- FastAPI + Jinja + local Vue runtime
- intended to host LangGraph-based agents behind HTTP APIs
- current scaffold includes a stub invoke endpoint and health endpoint
- canonical route: `/graph-agents`
- health endpoints:
  - `/api/health`
  - `/graph-agents/api/health`

## CMDB environment variables

- `CMDB_PG_HOST`
- `CMDB_PG_PORT`
- `CMDB_PG_DATABASE`
- `CMDB_PG_USER`
- `CMDB_PG_PASSWORD`
- `CMDB_PG_SCHEMA`
- `CMDB_PG_TABLE`
- optional: `CMDB_PG_SQL_QUERY`

## Local development

```powershell
uvicorn services.portal_service.main:app --host 127.0.0.1 --port 8101 --reload
uvicorn services.cmdb_service.main:app --host 127.0.0.1 --port 8102 --reload
uvicorn services.graph_agents_service.main:app --host 127.0.0.1 --port 8040 --reload
```

Expected local URLs:

- `http://127.0.0.1:8101/portal`
- `http://127.0.0.1:8102/cmdb`
- `http://127.0.0.1:8040/graph-agents`

## Offline frontend note

Before opening either service in a closed network, ensure these files exist:

- `services/portal_service/static/vendor/vue/vue.global.prod.js`
- `services/cmdb_service/static/vendor/vue/vue.global.prod.js`
- `services/graph_agents_service/static/vendor/vue/vue.global.prod.js`

Use `deploy/scripts/setup_vue_offline.sh` to copy the runtime into both locations.

## Deployment note

Portal/cmdb deployment assets are currently aligned to:

- portal container port `8101`
- cmdb container port `8102`

If ports change again, update:

- `deploy/docker/*.Dockerfile`
- `deploy/nginx/nginx.conf`
- `deploy/k8s/*deployment.yaml`
- `deploy/k8s/*service.yaml`
- service-specific AGENT docs
