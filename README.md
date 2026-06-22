## webapp

This repository currently focuses on two active FastAPI services:

- `portal` on `http://127.0.0.1:8101/portal`
- `cmdb` on `http://127.0.0.1:8102/cmdb`
- `graph_agents` on `http://127.0.0.1:8040/graph-agents`

Service boundaries are intentionally split for container builds:

- `requirements/portal.txt` for the portal image
- `requirements/cmdb.txt` for the cmdb image
- `requirements/graph_agents.txt` for the graph-agents image
- root `requirements.txt` as the aggregate local-development set

### Local run

```powershell
uvicorn services.portal_service.main:app --host 127.0.0.1 --port 8101 --reload
uvicorn services.cmdb_service.main:app --host 127.0.0.1 --port 8102 --reload
uvicorn services.graph_agents_service.main:app --host 127.0.0.1 --port 8040 --reload
```

### Container build notes

Each service Dockerfile installs only its own dependency file and copies only its own service directory:

- `deploy/docker/portal.Dockerfile`
- `deploy/docker/cmdb.Dockerfile`

### Closed network frontend runtime

All active services expect a local Vue runtime file:

- `services/portal_service/static/vendor/vue/vue.global.prod.js`
- `services/cmdb_service/static/vendor/vue/vue.global.prod.js`
- `services/graph_agents_service/static/vendor/vue/vue.global.prod.js`

For local development PCs, use the same local file placement as production-style offline setups. The service pages will not render Vue bindings until these files exist.

Use:

```bash
./deploy/scripts/setup_vue_offline.sh --vue-js /path/to/vue.global.prod.js
```

or:

```bash
./deploy/scripts/setup_vue_offline.sh --vue-tar /path/to/vue-package.tgz
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\deploy\scripts\setup_vue_offline.ps1 -VueJs C:\path\to\vue.global.prod.js
```

### CMDB notes

- first page load shows only column headers
- search loads the full dataset into pandas and filters in memory
- the UI shows the generated pandas-style query trace
- the right-side assistant panel derives safe pandas plans from natural-language requests
