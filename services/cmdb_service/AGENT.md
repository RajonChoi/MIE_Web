# AGENT.md

## Module role

`services/cmdb_service/` is the active CMDB service.

It replaced the earlier Flask blueprint concept that lives under `src/cmdb/`.
For current CMDB work, this folder is the source of truth.

## Runtime summary

- framework: FastAPI
- templating: Jinja2
- client behavior: Vue runtime in browser
- table/search backend: pandas
- data source: PostgreSQL when configured, sample fallback when not configured or unavailable
- static files: served by FastAPI from `static/`
- main entrypoint: `services/cmdb_service/main.py`
- container dependency file: `requirements/cmdb.txt`
- local dev port: `8102`

## Route contract

Current supported routes:

- `/`
  - redirects to `/cmdb`
- `/cmdb`
  - main page
- `/api/search`
- `/cmdb/api/search`
  - search API
- `/api/chat`
- `/cmdb/api/chat`
  - assistant API for safe natural-language-derived pandas outputs
- `/api/health`
- `/cmdb/api/health`
  - health API

The duplicated API paths exist to keep local/direct usage and reverse-proxy-prefixed usage flexible.

## Static/runtime requirements

CMDB depends on a local Vue runtime file:

- `services/cmdb_service/static/vendor/vue/vue.global.prod.js`

Do not replace this with a CDN URL.
This project targets closed-network deployment.

## Template rules

Template file:

- `services/cmdb_service/templates/index.html`

Important rule:

- Vue bindings inside the Jinja template must use `[[ ... ]]`, not `{{ ... }}`.

Reason:

- Jinja and Vue both use `{{ ... }}` by default.
- This collision already caused runtime errors for `field`, `column`, and `row`.

If you add new client-rendered bindings, keep the existing `[[ ... ]]` convention.

## Data and search behavior

Current dataset:

- loaded from PostgreSQL when environment variables are configured
- falls back to sample rows from `db.py` when PostgreSQL is unavailable

Search fields:

- `keyword`
- `hostname`
- `service`
- `owner`
- `environment`
- `status`

Filtering behavior:

- first page load shows column headers with zero loaded rows
- search loads the full dataset into pandas and then filters in memory
- `keyword` searches across the full row
- all other fields filter a specific column using case-insensitive substring matching
- the UI shows the generated pandas-style filtering steps between the filter form and the table
- API response returns:
  - `count`
  - `total`
  - `filters`
  - `columns`
  - `records`

Assistant behavior:

- user requests come from the right-side chat panel
- backend converts the message into a safe pandas operation plan
- backend executes filtered/grouped/sorted output without evaluating arbitrary code
- result table and pandas query panel are updated with the assistant output

## Prefix handling

CMDB is prefix-aware.

Current rule:

- page and static asset generation should keep working when accessed via `/cmdb`
- reverse proxies should not strip the prefix unless the app is updated accordingly

The template receives `base_path` from the server and uses it for:

- static Vue script loading
- search API fetch target construction

## Editing guidance

When changing CMDB:

- preserve the `/cmdb` route as the primary user-facing entry
- keep offline-safe frontend assumptions
- keep `count` and `total` in the template context for the initial page render
- avoid moving new CMDB work back into `src/cmdb/`

## Known history

Issues already fixed here:

- `/` not matching expected `/cmdb` access
- initial page render missing template context values
- Jinja trying to render Vue `{{ field.* }}`, `{{ column }}`, and `{{ row[...] }}` expressions
- direct-service execution needing prefix-compatible route handling
- initial UI state now preserves headers while showing zero loaded rows
- pandas query trace panel added between filters and result table

## Quick validation

Typical local run:

```powershell
uvicorn services.cmdb_service.main:app --host 127.0.0.1 --port 8102 --reload
```

Check:

- `http://127.0.0.1:8102/cmdb`
- `http://127.0.0.1:8102/cmdb/api/health`
- `http://127.0.0.1:8102/cmdb/api/search`

If the page shell loads but no interactive behavior appears, first verify that:

- `services/cmdb_service/static/vendor/vue/vue.global.prod.js` exists
