# Plan de acción y modernización tecnológica

**Versión:** 2026-11-28 · **Responsable de mantenerlo:** agente `documentador` + dueño del proyecto

## Objetivo

Llevar "Viajes desde Bogotá" de prototipo funcional a producto: datos que se puedan defender,
código tipado y probado, operación observable, buena documentación y una capa de agentes de IA
que sostenga la calidad sin quitarle el control a las personas.

## Punto de partida

| Área | Estado | Detalle |
|---|---|---|
| Base técnica de datos | ✅ nivel producto | esquema, precedencia, vigilancia, auditoría por git |
| Contenido de datos | ⚠️ prototipo | 85 % de costos sin fuente; vuelos fijos; alertas con 55 días ([diagnóstico](datos/diagnostico.md)) |
| Pipeline | ⚠️ scripts sueltos | 12 scripts planos, sin tipos estáticos, sin lock de dependencias |
| Frontend | ⚠️ SPA en JS | una sola página, sin SEO por destino, mapa SVG propio, sin linter ni e2e |
| CI/CD | ⚠️ básico | ruff + pytest + vitest; Actions sin pinear por SHA; sin análisis de seguridad; el cron nunca ha corrido (sin remote) |
| Documentación | ⚠️ duplicada | `AGENTS.md` = copia de `CLAUDE.md`; comandos desactualizados (`docker compose up sitio` no existe) |
| Capa de IA | ❌ inexistente | sin agentes, skills ni hooks |

## Principios

1. **Los datos primero.** No se construye el frontend de producto sobre datos sin respaldo. La Fase 2 tiene un criterio de paso explícito.
2. **Datos como código** ([ADR 0001](adr/0001-datos-como-codigo.md)): el contenido se descarga en CI y vive en git; el navegador no llama APIs de datos.
3. **Fuentes oficiales o curaduría honesta** ([fuentes](datos/fuentes.md)): nunca agregadores comerciales opacos.
4. **Los agentes proponen, las personas aprueban** ([ADR 0009](adr/0009-agentes-proponen-humanos-aprueban.md)).
5. **Las reglas críticas se aplican con código** (hooks, tests, esquemas), no solo con texto.
6. **Un PR por fase o subfase**, con su criterio de salida verificado.

## Arquitectura objetivo

Ver [arquitectura.md](arquitectura.md). En resumen: `mise` + `uv` (y monorepo con `pnpm` en la Fase 3), pipeline
Python tipado con adaptadores por fuente y QA de datos, contrato pydantic → JSON Schema → TS,
Astro con islas React, MapLibre + PMTiles, Cloudflare Pages y Supabase solo para estado de
usuario.

## Fases

| Fase | Nombre | Estado | Depende de |
|---|---|---|---|
| 0 | Documentación, diagnóstico y capa de IA | ✅ hecha (PR #1) | — |
| 1 | Tooling y calidad base | ✅ hecha, salvo lo marcado abajo | 0 |
| 2 | Base de datos y pipeline | pendiente, **prioritaria** | 1 |
| 3 | Frontend de producto | bloqueada por el criterio de paso de la Fase 2 | 2 |
| 4 | Hosting y operación | pendiente | 3 |
| 5 | Cuentas, favoritos y alertas por correo | pendiente | 4 |
| 6 | Agentes en el ciclo de entrega | pendiente | 1 (se puede adelantar) |

### Fase 0 · Documentación, diagnóstico y capa de IA

- `docs/` con plan, arquitectura, diagnóstico y catálogo de fuentes, ADRs 0001–0011, guías y referencia del contrato.
- `AGENTS.md` canónico; `CLAUDE.md` lo importa.
- `.claude/agents/` (6), `.claude/skills/` (8), `.claude/hooks/` (3) y `.claude/settings.json` compartido.
- `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`.

**Criterio de salida:** hooks probados con casos válidos e inválidos en `tests/test_hooks_claude.py` (corre en CI); `/auditar-datos` reproduce
las cifras del diagnóstico; la puerta de calidad existente sigue verde.

### Fase 1 · Tooling y calidad base

Hecho:

- Repositorio publicado (`github.com/AlbionDraig/guia-de-viajes`), GitHub Pages activo y primera corrida del cron (2026-11-28): alertas y TRM al día.
- `mise.toml`: uv 0.13.8 y Node 24.22.3 fijados; tareas `instalar`, `check` (`check:py`, `check:audit`, `check:web`), `formatear`, `datos`, `auditar`, `dev`.
- Python con `uv`: `pyproject.toml` (rangos) + `uv.lock` (hashes); Dockerfile instala desde el lock; se eliminan `requirements*.txt`.
- `ruff format` de todo el repo (commit aparte) y exigido en CI; `mypy --strict` en `scripts/` y `.claude/`, gradual en `tests/`.
- ESLint 9 flat config (react, react-hooks, jsx-a11y; 0 avisos) + Prettier (commit aparte); `.gitattributes` fija LF.
- Cobertura con piso: Python 54 % (línea base medida), lógica pura del frontend 95 % (hoy 100 %).
- Cadena de suministro: todas las Actions por SHA, permisos mínimos por job, CodeQL, gitleaks, OpenSSF Scorecard; Dependabot con grupos y 14 días de espera.
- Proceso: títulos de PR con Conventional Commits, release-please (apagado hasta habilitarlo), CODEOWNERS.

Desviaciones respecto de lo planeado, con su razón:

| Planeado | Hecho | Por qué |
|---|---|---|
| Python 3.13 | Python 3.12 | es la versión de la imagen de Docker fijada por digest; subirla es un PR aparte de Dependabot |
| `pnpm` workspaces | sigue npm | `pnpm` solo aporta cuando haya monorepo (`apps/web` + `packages/contracts`, Fase 3) |
| typescript-eslint | ESLint para JS | el código aún es JS; typescript-eslint llega con la migración a TS (Fase 3) |
| ESLint 10 | ESLint 9 | `eslint-plugin-jsx-a11y` todavía no soporta ESLint 10 |
| Renovate | Dependabot con grupos | Renovate exige instalar una GitHub App; Dependabot ya agrupa y soporta `uv` y cooldown |
| `ruff format` en el hook | lint sin `--fix` en el hook; formato en CI | reescribir el archivo tras cada edición rompe el siguiente `old_string` del agente |
| protección de `main` | pendiente (acción tuya) | la cambia la configuración del repositorio; ver abajo |

Pendiente, requiere acción en la configuración de GitHub:

- **Protección de `main`**: un ruleset que bloquee force-push y borrado. No exigir PR ni checks en `main` todavía: el cron hace push directo y quedaría bloqueado (la Fase 2 lo cambia a PR cuando el QA de datos detecte anomalías).
- **release-please**: activar "Allow GitHub Actions to create and approve pull requests" y crear la variable `RELEASES_HABILITADO=true`.

Hallazgo para la Fase 2: el feed del Departamento de Estado renombró países ("Côte d'Ivoire", "Denmark", "Republic of Congo", "São Tomé and Príncipe", "Naoero") y separó a China, así que dejaron de pintarse aunque estaban mapeados. Las URLs de cada aviso ya traen el ISO3 (`destination.civ.html`): derivarlo de ahí hace al pipeline inmune a los renombres.

**Criterio de salida:** `mise run check` verde en CI y sus comandos verdes en local (Windows); el cron corre a diario.

### Fase 2 · Base de datos y pipeline (prioritaria)

1. **Honestidad inmediata:**
   - ~~`verificado: null` en las 162 filas de costos sin fuente, para que el vigilante las marque~~. Hecho (2026-12-01): las 162 filas pasan a `verificado: null` con la fuente uniforme "sin fuente puntual: estimado heredado del catálogo original, pendiente de verificar"; `vigilar_datos_vencidos.py` las lista y la auditoría marca 0 fechas sin respaldo. `test_esquema.py` exige que `verificado` sea nulo si y solo si la fuente empieza por "sin fuente".
   - `fuente_nivel`/`verificado_nivel` obligatorios con `nivel_manual` (34 ciudades). Avance parcial (2026-12-01): los campos existen en `Ciudad` pero son opcionales; `vigilar_datos_vencidos.py` lista los `nivel_manual` sin `verificado_nivel` y la auditoría cuenta fuente y fecha. Pasarán a obligatorios cuando se curen las 34 (desviación temporal de [ADR 0010](adr/0010-modelo-de-observacion-y-procedencia.md)). Curadas 15/34 (2026-12-01): las 14 de EE. UU. y Guayaquil. Faltan las 18 de México (sin niveles por estado verificables en el texto oficial accesible) y Galápagos (el aviso no le da nivel propio; discrepancia 1 curado frente a 2 del país, por decidir).
   - ~~Derivar el ISO3 de la URL de cada aviso (`destination.<iso3>.html`) en vez del nombre~~. Hecho: la URL tiene prioridad y el nombre queda de respaldo (`iso3_origen`); recuperó 9 países (203 → 212 avisos con ISO3). Pendiente: diseñar la cobertura de Gaza (`xgz`), Cisjordania (`xwb`) y Kosovo (`xks`), que usan códigos propios, y de French West Indies (agregado de varios territorios).
   - Poblar `fecha` de cada alerta (hoy vacía en el 100 %).
   - Fallar el build si un país de nivel ≥ 3 queda sin pintar.
2. **Modelo de observación** ([ADR 0010](adr/0010-modelo-de-observacion-y-procedencia.md)) con histórico en `data/observaciones/` y DuckDB para el QA.
3. **Paquete** `pipeline/src/viajes/`, reutilizando la lógica existente (`resolver_ciudad` de `scripts/build.py`, modelos de `scripts/esquema.py`, `scripts/sesion.py`, `vigilar_cambios.py`, `vigilar_datos_vencidos.py`, `completar_paises_iso.py`). CLI `viajes {validar,fetch,qa,build,vigilar}` con `typer`; `httpx` + `tenacity`; `structlog`. Se retiran `fetch_vuelos.py` ([ADR 0007](adr/0007-vuelos-curados-como-rango.md)) y los `migrar_*.py` (a `docs/historia.md`).
4. **Spike y adaptadores de fuentes oficiales**, en orden de impacto: FCDO + Canadá (alertas, [ADR 0011](adr/0011-alertas-de-varios-gobiernos.md)) → Cancillería (visas) → viáticos del Departamento de Estado (anclas de costo) → OurAirports (IATA) → Aerocivil (rutas) → Banco Mundial ICP (atípicos) → CDC/OMS (fiebre amarilla).
5. **QA de datos como puerta:** frescura, porcentaje de países que cambian en un día, cifras atípicas frente a ICP o viáticos. Si se supera un umbral, el cron abre un PR en lugar de hacer push a `main`.
6. **Tests:** `respx` para HTTP, `hypothesis` sobre la precedencia, snapshot de `datos.json`, export del JSON Schema ([ADR 0003](adr/0003-contrato-de-datos-tipado.md)).

**Criterio de paso a la Fase 3 (go/no-go):**

| Criterio | Hoy (2026-11-28) | Meta |
|---|---|---|
| Filas curadas con fuente | costos 15 %, entradas 100 % | 100 % |
| Costos anclados a fuente oficial o verificación real | 15 % | ≥ 80 % |
| `nivel_manual` con fuente | 0 % | 100 % |
| Antigüedad de alertas | 0 días (el cron corre desde el 2026-11-28) | < 36 h |
| Gobiernos en alertas | 1 | ≥ 2 |
| Países de nivel ≥ 3 sin pintar | 2 (Gaza, Cisjordania) | 0 |
| Entradas con fuente oficial | 66 % | ≥ 90 %, con la Cancillería como primaria |
| Cron estable | 1 corrida (2026-11-28) | 14 días seguidos |
| Cobertura de tests Python | 76 % | ≥ 90 % |

Medición: `mise run auditar`.

### Fase 3 · Frontend de producto

- Astro + islas React + TypeScript `strict` ([ADR 0004](adr/0004-astro-con-islas-react.md)); tipos desde `packages/contracts`.
- Portar `calc.js` y `filtros.js` (y sus tests) a TS casi sin cambios.
- Rutas `/destinos/{id}`, `/paises/{iso3}`, `/comparar?c=…`; metadatos, imágenes OG y sitemap.
- **Mostrar procedencia y antigüedad de cada cifra; costos y vuelos como rango.**
- MapLibre + PMTiles con carga diferida; la tabla como alternativa accesible ([ADR 0005](adr/0005-maplibre-y-pmtiles.md)).
- Design tokens + Tailwind v4, modo oscuro; i18n es/en; PWA con uso sin conexión.
- Tests: Vitest + Testing Library + Playwright (e2e, axe, regresión visual); Lighthouse CI; `size-limit`.

**Criterio de salida:** Lighthouse ≥ 95 en las 4 categorías; 0 violaciones de axe; JS inicial < 100 KB gz.

### Fase 4 · Hosting y operación

- Cloudflare Pages con vistas previas por PR y `_headers` (CSP, HSTS, Permissions-Policy) ([ADR 0006](adr/0006-cloudflare-pages.md)); dominio propio.
- Analítica sin cookies; Sentry para errores del frontend.
- Chequeo de frescura: si `generado` de `datos.json` tiene más de 36 h, se abre un issue.
- Runbooks en `docs/runbooks/` (cron caído, fuente caída, dato incorrecto publicado, rollback).

**Criterio de salida:** SLO de frescura medido durante 30 días; rollback probado.

### Fase 5 · Cuentas, favoritos y alertas por correo

- Supabase: Auth por magic link, tablas `favoritos` y `suscripciones` con RLS, migraciones en `supabase/`, tipos generados ([ADR 0008](adr/0008-supabase-para-estado-de-usuario.md)).
- `viajes notificar` en el cron: cruza los cambios de nivel con las suscripciones y envía con Resend.
- Política de privacidad y autorización de tratamiento conforme a la Ley 1581 de 2012.

**Criterio de salida:** flujo e2e (suscribirse → cambio de nivel simulado → correo en el entorno de prueba); tests de RLS verdes.

### Fase 6 · Agentes en el ciclo de entrega

- `anthropics/claude-code-action` sobre los issues `alertas` y `datos-vencidos`: `revisor-alertas` y `curador-datos` abren **PRs en borrador** con fuentes citadas. Modelos: `claude-sonnet-5-5` para triage y curaduría, `claude-opus-5-5` para revisión de PRs.
- Revisión automática de PRs con el checklist de `revisor-calidad`.
- Métrica: tasa de PRs de agentes aceptados sin cambios.

**Criterio de salida:** 4 semanas de triage automático con al menos 70 % de propuestas aceptadas sin cambios.

## KPIs del producto final

| Dimensión | Indicador | Meta |
|---|---|---|
| Datos | filas con fuente y fecha real | 100 % |
| Datos | costos anclados oficialmente | ≥ 80 % |
| Datos | antigüedad de alertas | < 36 h |
| Datos | verificación manual | < 180 días |
| Código | cobertura Python / lógica TS | ≥ 90 % / ≥ 85 % |
| Web | Lighthouse (4 categorías) | ≥ 95 |
| Web | violaciones de axe | 0 |
| Web | JS inicial | < 100 KB gz (hoy: 156 KB gz en un solo bundle, medido con `npm run build` el 2026-11-28) |
| Seguridad | secretos en el cliente | 0 |
| Seguridad | Actions pineadas por SHA | 100 % |

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Una fuente candidata no es viable (formato, términos) | spike antes de cada adaptador; se documenta en [fuentes.md](datos/fuentes.md) y se pasa a la siguiente |
| La curaduría manual no avanza | revisión por muestras estratificadas + `curador-datos` + PRs automáticos de la Fase 6 |
| Las migraciones grandes (Astro, monorepo) rompen el sitio | un PR por paso, la lógica pura se porta primero con sus tests, vistas previas por PR |
| Sesgo de una sola fuente de alertas | triangulación ([ADR 0011](adr/0011-alertas-de-varios-gobiernos.md)) |
| Datos personales en la Fase 5 | mínimo de datos, RLS, cumplimiento de la Ley 1581 |
