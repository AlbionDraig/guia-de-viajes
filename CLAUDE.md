# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A static site (map + comparator of travel destinations from Bogotá) with cost estimates and
security-alert levels. The core architectural decision: **the browser never calls external
APIs**. A daily GitHub Actions cron fetches data, commits it as JSON into the repo, and GitHub
Pages serves a static site that only reads those committed files. This avoids CORS issues,
keeps API keys server-side (GitHub Secrets), degrades gracefully to last-known-good data on
fetch failure, and makes every data change auditable via `git log`. Don't suggest moving fetches
to the client or adding a backend server without understanding this trade-off first — see the
"La decisión de diseño que importa" section of [README.md](README.md) for the full reasoning,
including a table of why Kubernetes/a traditional backend is deliberately not used at this scale.

## Commands

Local run without Docker:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r scripts/requirements-dev.txt
python scripts/fetch_alertas.py      # -> data/generado/alertas.json
python scripts/fetch_trm.py          # -> data/generado/trm.json
python scripts/build.py              # -> web/public/datos.json

cd web && npm install
npm run dev                          # Vite dev server with hot reload
# or: npm run build && npm run preview   (serves the production build as-is)
```

Local run with Docker (no local Python or Node needed):
```bash
docker compose run --rm pipeline scripts/fetch_alertas.py
docker compose run --rm pipeline scripts/fetch_trm.py
docker compose run --rm pipeline scripts/build.py
docker compose run --rm web npm run build   # -> web/dist/
docker compose up sitio                     # serves web/dist/ at http://localhost:8000
```
`data/` and `web/` are mounted as volumes, not baked into the image — they're versioned state in
git, and the pipeline writes back into the checkout. `web/dist/` is generated, gitignored.

Before any commit/PR (this is exactly what `.github/workflows/ci.yml` runs):
```bash
ruff check scripts/ tests/
pytest tests/
pip-audit -r scripts/requirements.txt

cd web && npm test && npm run build
```

Run a single Python test: `pytest tests/test_build.py::test_nivel_manual_gana_siempre`

## Architecture

### Data precedence (the core logic, in `scripts/build.py`)

`build.py` merges hand-curated YAML with auto-fetched JSON into the single file the frontend
reads (`web/public/datos.json`). For a city's alert level, precedence is:

1. `nivel_manual` in `data/ciudades.yml` — always wins (e.g. lets Mérida be level 1 and Mazatlán
   level 4 even though the national feed rates all of Mexico as level 2).
2. The auto-fetched value, matched by ISO3 country code.
3. `nivel_respaldo` (curated fallback), if the source didn't respond and there's no override.

Every city in the output JSON carries a `nivel_origen` field (`manual` / `state_dept` /
`respaldo`) recording which tier resolved it. The same manual > auto > fallback pattern applies
to flight prices (`vuelo_origen`: `amadeus` / `curado`).

`datos.json` also carries `niveles_pais`, the full ISO3 → level map for every country the State
Department feed covers (not just the ~191 that have a city in the catalog) — this is what colors
the base world map in `Mapa.jsx`. It's the same `por_iso` dict `resolver_ciudad()` already builds
for cities, just not discarded afterwards. Coverage depends on `data/paises_iso.yml` (name → ISO3)
staying in sync with the names the feed actually uses; run `scripts/completar_paises_iso.py` when
`fetch_alertas.py` reports new entries in `alertas.json`'s `sin_iso` list.

### Data flow

```
data/*.yml (hand-curated, pydantic-validated by scripts/esquema.py)
        +
data/generado/*.json (auto-fetched by scripts/fetch_*.py, gitignored-in-spirit but committed)
        ↓ scripts/build.py
web/public/datos.json (single file the frontend fetches — never bundled, Vite copies it as-is)
        ↓
App.jsx's data-loading effect (fetch("./datos.json") on mount, renders map/table/comparator)
```

- `scripts/esquema.py` validates every hand-curated YAML file against a pydantic model at load
  time — a typo fails loudly here instead of silently reaching `datos.json` or the page.
- `scripts/fetch_*.py` are independent and order-independent: each writes its own file under
  `data/generado/`, and `.github/workflows/actualizar-datos.yml` runs them with `if: always()` so
  one source failing doesn't block the others or the build step.
- `scripts/sesion.py` provides a shared `requests` session with retry/backoff, used by all three
  fetchers.
- `scripts/fetch_vuelos.py` (Amadeus flight prices) degrades cleanly — with no
  `AMADEUS_CLIENT_ID`/`AMADEUS_CLIENT_SECRET` set, or if the HTTP call fails, it skips the update
  and `build.py` falls back to curated prices in `data/costos.yml`. As of 2026-10, that fallback
  is permanent in practice: Amadeus decomisioned the Self-Service portal this script targets on
  2026-07-17, so every city's flight price currently comes from `costos.yml`, not just the ones
  without an `iata` code. Restoring automation here means integrating a different provider, not
  just rotating credentials.
- `scripts/migrar_catalogo.py` is a one-shot migration already run (moved a hardcoded `RAW` array
  out of `index.html` into `data/ciudades.yml`); kept only as a historical reference, not part of
  the regular pipeline.

### Frontend (`web/`)

React + Vite, with a build step (`npm run build` → `web/dist/`). This was a deliberate, later
reversal of an earlier "zero build step" static-HTML version — don't assume this project avoids
build tooling; it doesn't, for the frontend specifically (the data *pipeline* still has none, see
above).

- **`web/src/calc.js`, `filtros.js`, `mundo-geo.js`** are plain, framework-free modules: pure cost
  math, pure filter-config data, pure map-geometry data. None of them import React or touch the
  DOM — that's what makes them unit-testable in Vitest's default `node` environment (no jsdom) and
  what made the React migration itself low-risk: the business logic didn't need to change, only
  the rendering layer around it.
- **`web/src/App.jsx`** owns all shared state (`ciudades`, filter `estado`, `seleccion`, the
  `ppl`/`trm`/`bud` input values, search text) via plain `useState` — no Redux/Context, the app is
  small enough that prop-drilling through `web/src/components/*.jsx` is fine. A `motor` object
  bundling the `calc.js`-wrapping accessor functions (`flyTot`, `dayTot`, `t30`, `nday`, `usd`,
  `sh`, etc.) is passed down to components that need to display costs.
- **`web/src/components/Mapa.jsx`** is the one component with real imperative logic: pan/zoom/drag
  math lives in a `useEffect`-attached `pointerdown`/`pointermove`/`wheel` listener set (kept
  imperative on purpose — the `wheel` handler specifically cannot be a JSX `onWheel` prop, since
  React attaches those passively and `preventDefault()` would silently no-op), and marker radius
  (`r`) is owned exclusively by a `useLayoutEffect` keyed on the filtered city list — never set via
  a JSX prop, so an unrelated re-render (e.g. typing in the search box) can't clobber it.
- **`web/src/components/Comparador.jsx`** wraps Chart.js (`chart.js/auto`, an npm dependency, not a
  CDN script) the same way: imperative `new Chart(canvasRef.current, {...})` inside a `useEffect`
  with no dependency array (recreates the chart on every render of this component — cheap at this
  scale, max 4 cities), with an explicit `if (!canvasRef.current) return` guard for the render
  where the `<canvas>` conditionally unmounts (selection drops to zero).
- Tests: `calc.test.js`/`filtros.test.js` run in Vitest's default `node` environment (fast, no
  DOM). Component tests, if added, need `// @vitest-environment jsdom` per-file — don't flip the
  global default, it would slow down the pure-logic tests for no reason.

### CI/CD

- `.github/workflows/ci.yml`: two parallel jobs on every PR — `validar` (Python: lint + tests +
  `pip-audit` + a dry `build.py` run) and `web` (JS: `npm test` + a dry `npm run build`).
- `.github/workflows/actualizar-datos.yml`: the daily cron (06:00 Colombia time). The `actualizar`
  job runs each `fetch_*.py` and `build.py` inside the same Docker image used locally/in CI, so
  behavior is identical everywhere; commits changes back to `main` with a bot identity,
  opens/updates a GitHub Issue (`pipeline-fallido` label) if the run fails, and opens a separate
  Issue (`alertas` label) if any city's alert level changed, using `scripts/vigilar_cambios.py` to
  diff against the previous commit. The `publicar` job (needs `actualizar`) then does
  `setup-node` + `npm ci` + `npm run build` inside `web/` and uploads `web/dist/` (not `web/`) as
  the Pages artifact.
- The Docker base image and `node:24-slim` (used by the `web` Docker Compose service) are both
  pinned by digest (not a floating tag) and tracked by Dependabot's `docker`/`npm` ecosystem
  entries, so they update via PR rather than silently.

### Tests (`tests/`)

Cover three things deliberately: the precedence rules in `build.py`
(`test_build.py`), the pydantic schema validation (`test_esquema.py`), and title-parsing for the
State Department feed (`test_fetch_alertas.py`). Several tests in `test_build.py` and
`test_esquema.py` run against the *real* `data/` catalog (not fixtures) — e.g.
`test_catalogo_real_ids_unicos`, `test_catalogo_real_niveles_en_rango_0_a_4` — so a bad hand-edit
to the YAML files fails CI directly, not just in `build.py` at runtime.
