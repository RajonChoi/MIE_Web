# AGENT.md

## Module role

`services/portal_service/` is the active portal service.
For current portal work, this folder is the source of truth.

## Runtime summary

- framework: FastAPI
- templating: Jinja2
- client behavior: Vue runtime in browser
- static files: served by FastAPI from `static/`
- main entrypoint: `services/portal_service/main.py`
- container dependency file: `requirements/portal.txt`
- local dev port: `8101`

## Route contract

Current supported routes:

- `/`
  - redirects to `/portal`
- `/portal`
  - main page
- `/api/navigation`
- `/portal/api/navigation`
  - navigation payload
- `/api/health`
- `/portal/api/health`
  - health payload

The duplicated API paths exist to keep local/direct usage and reverse-proxy-prefixed usage flexible.

## Static/runtime requirements

Portal depends on a local Vue runtime file:

- `services/portal_service/static/vendor/vue/vue.global.prod.js`

Do not replace this with a CDN URL.
This project targets closed-network deployment.

## Template rules

Template file:

- `services/portal_service/templates/index.html`

Important rule:

- Vue bindings inside the Jinja template must use `[[ ... ]]`, not `{{ ... }}`.

## Data model

Portal UI content currently comes from `PORTAL_LINKS` in `main.py`.

Each link entry includes:

- `tag`
- `title`
- `description`
- `href`
- `footer`
- `card_class`

## Prefix handling

Portal is prefix-aware.

Current rule:

- page and static asset generation should keep working when the service is accessed via `/portal`
- reverse proxies should not strip the prefix unless the app is updated accordingly

The template receives `base_path` from the server and uses it for:

- static Vue script loading
- API fetch target construction

## Editing guidance

- preserve `/portal` as the primary user-facing route
- keep offline-safe frontend assumptions
- keep the current dark terminal-like visual language unless a redesign is requested
- avoid moving new portal work into legacy `src/portal/`

## Quick validation

```powershell
uvicorn services.portal_service.main:app --host 127.0.0.1 --port 8101 --reload
```

Check:

- `http://127.0.0.1:8101/portal`
- `http://127.0.0.1:8101/portal/api/health`

If interactivity does not render, first verify:

- `services/portal_service/static/vendor/vue/vue.global.prod.js`
