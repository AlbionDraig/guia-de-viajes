# Arquitectura

## Hoy

```text
data/ciudades.yml, costos.yml, entradas.yml, paises_iso.yml   (curado a mano)
        │  validado por scripts/esquema.py (pydantic)
        │
cron diario (.github/workflows/actualizar-datos.yml, 06:00 COL, en Docker)
        ├─ scripts/fetch_alertas.py ─► data/generado/alertas.json   (Departamento de Estado)
        ├─ scripts/fetch_trm.py     ─► data/generado/trm.json       (datos.gov.co)
        ├─ scripts/fetch_vuelos.py  ─► (inactivo: Amadeus cerró)
        └─ scripts/build.py         ─► web/public/datos.json
                 │  precedencia manual > automático > respaldo
        ├─ scripts/vigilar_cambios.py         ─► issue "alertas"
        ├─ scripts/vigilar_datos_vencidos.py  ─► issue "datos-vencidos"
        └─ commit del bot a main ─► job publicar: npm ci + vite build ─► GitHub Pages
                                                                          │
navegador: React (web/src/App.jsx) hace fetch("./datos.json") y nada más ◄┘
```

### Precedencia (`resolver_ciudad` en `scripts/build.py`)

| Dato | 1.º | 2.º | 3.º | Campo de origen |
|---|---|---|---|---|
| Nivel de alerta | `nivel_manual` (ciudades.yml) | feed por ISO3 | `nivel_respaldo` (o 0) | `nivel_origen`: `manual` / `state_dept` / `respaldo` |
| Vuelo | precio descargado (`vuelos.json`) | `vuelo` de costos.yml | 0 | `vuelo_origen`: `amadeus` / `curado` |

`niveles_pais` (ISO3 → nivel de todos los países del feed) pinta el mapa base, incluidos los
países sin ciudad en el catálogo.

### Garantías actuales

- Cada fetcher es independiente (`if: always()` y `continue-on-error` en el workflow): si una fuente cae, las demás siguen y el sitio se publica con el último dato bueno de esa fuente.
- `fetch_alertas.py` aborta sin escribir si recibe menos de 100 países.
- `build.py` cae al respaldo si un JSON generado falta o no tiene la forma esperada.
- Los tests corren contra el catálogo real de `data/`, así que un YAML mal editado rompe el CI.

## Objetivo

```text
┌──────────────── Contenido (git, auditable) ─────────────────┐   ┌──── Usuario (Fase 5) ─────┐
│ data/ curado (YAML) + data/observaciones/*.csv (histórico)  │   │ Supabase                   │
│                                                             │   │  Auth (magic link)         │
│ pipeline/ (Python 3.12+, uv, typer, mypy strict)            │   │  favoritos, suscripciones  │
│   adaptadores: State Dept · FCDO · Canadá · Cancillería ·   │   │  RLS + migraciones         │
│   viáticos · OurAirports · Aerocivil · ICP · CDC/OMS · TRM  │   └───────────▲────────────────┘
│   validar → fetch → QA de datos → build                     │               │
│   └─► datos.json + JSON Schema   (DuckDB para el QA)        │               │
└──────────────────────────────┬──────────────────────────────┘               │
                               ▼                                              │
              packages/contracts (JSON Schema → tipos TS)                     │
                               ▼                                              │
   apps/web: Astro SSG + islas React (TS strict) ─────────────────── supabase-js
     /destinos/{id} · /paises/{iso3} · /comparar?c=…
     MapLibre + PMTiles (diferido) · tabla accesible · PWA · es/en
                               ▼
   Cloudflare Pages (vistas previas por PR, CSP/HSTS) · analítica sin cookies · Sentry

cron → si el QA de datos detecta anomalías: PR en lugar de push a main
issues "alertas" / "datos-vencidos" → agentes (Fase 6) → PR en borrador → revisión humana
```

| Capa | Hoy | Objetivo | ADR |
|---|---|---|---|
| Datos | escalar por campo, procedencia opcional | observación con rango, moneda, fecha y fuente obligatoria | [0010](adr/0010-modelo-de-observacion-y-procedencia.md) |
| Alertas | 1 gobierno | 2–4 gobiernos; se muestra el máximo y la dispersión | [0011](adr/0011-alertas-de-varios-gobiernos.md) |
| Vuelos | número fijo | rango con fecha de observación | [0007](adr/0007-vuelos-curados-como-rango.md) |
| Repo y herramientas | `mise` + `uv` (hecho en la Fase 1) | monorepo con `pnpm` (Fase 3) | [0002](adr/0002-monorepo-y-toolchain.md) |
| Contrato | implícito | pydantic → JSON Schema → TS | [0003](adr/0003-contrato-de-datos-tipado.md) |
| Frontend | SPA Vite | Astro + islas React | [0004](adr/0004-astro-con-islas-react.md) |
| Mapa | SVG propio | MapLibre + PMTiles | [0005](adr/0005-maplibre-y-pmtiles.md) |
| Hosting | GitHub Pages | Cloudflare Pages | [0006](adr/0006-cloudflare-pages.md) |
| Estado de usuario | — | Supabase | [0008](adr/0008-supabase-para-estado-de-usuario.md) |
| IA | — | agentes proponen, humanos aprueban | [0009](adr/0009-agentes-proponen-humanos-aprueban.md) |

Lo que **no** cambia: el contenido se descarga en CI y vive en git
([0001](adr/0001-datos-como-codigo.md)). Kubernetes y un backend propio siguen sin hacer falta a
esta escala (ver la sección "Docker, ¿y Kubernetes?" del [README](../README.md)).
