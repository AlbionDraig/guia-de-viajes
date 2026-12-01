# AGENTS.md

Instrucciones canónicas para agentes de IA que trabajan en este repositorio (Claude Code, Codex
y otros). `CLAUDE.md` importa este archivo: edita aquí, no allá.

## Qué es

Sitio estático (mapa + comparador de destinos de viaje desde Bogotá) con costos estimados,
requisitos de entrada para colombianos y niveles de alerta de seguridad. La decisión central:
**el navegador nunca llama APIs externas**. Un cron diario de GitHub Actions descarga los datos,
los commitea como JSON y GitHub Pages sirve un sitio que solo lee esos archivos. Así se evita
CORS, las llaves quedan en GitHub Secrets, ante una caída se sirve el último dato bueno y cada
cambio queda auditado en `git log`. No propongas mover descargas al cliente ni agregar un backend
sin leer la sección "La decisión de diseño que importa" del [README](README.md) y
[ADR 0001](docs/adr/0001-datos-como-codigo.md).

**Estado y rumbo:** el proyecto está en modernización por fases
([docs/plan-modernizacion.md](docs/plan-modernizacion.md)). La base técnica de datos es sólida,
pero el contenido todavía es de prototipo ([docs/datos/diagnostico.md](docs/datos/diagnostico.md)):
85 % de los costos sin fuente, vuelos como número fijo, alertas sin refrescar. La prioridad es la
calidad de los datos antes que las funciones nuevas.

## Reglas para agentes

1. **Datos con procedencia.** Ninguna cifra sin fuente. En `data/costos.yml` y `data/entradas.yml`, toda fila nueva o cambiada lleva `fuente` específica y `verificado` con la fecha real de la verificación. No reestampes `verificado` en filas que no revisaste. Si no encuentras fuente, no inventes: repórtalo.
2. **Fuentes oficiales primero, nunca agregadores comerciales opacos** ([docs/datos/fuentes.md](docs/datos/fuentes.md)).
3. **No edites archivos generados:** `data/generado/**`, `web/public/datos.json`, `web/dist/**`. Se regeneran con los scripts.
4. **No cambies la precedencia ni la forma de `datos.json` sin seguir el proceso:** [referencia del contrato](docs/referencia/datos-json.md) y, si no es un cambio aditivo, un ADR.
5. **Evidencia antes de afirmar.** Corre la puerta de calidad y reporta la salida real.
6. **Commits y pushes solo cuando la persona lo pida.** Trabaja en una rama, no en `main`.
7. Decisión de arquitectura nueva → ADR en `docs/adr/` (plantilla `0000-plantilla.md`).
8. **Cambios pequeños** ([política](docs/guias/politica-de-commits.md)): un commit = un cambio lógico que deja `mise run check` verde; PRs de hasta ~400 líneas y un propósito, o PRs apilados. Formato automático, lockfiles y `data/*.yml` siempre en commits propios.

## Comandos

Herramientas fijadas en `mise.toml` (uv, Node) y `.python-version` (Python 3.12). Con
[mise](https://mise.jdx.dev) instalado:
```bash
mise install                 # uv y Node en las versiones del repo
mise run instalar            # uv sync (Python, desde uv.lock) + npm ci (web)
mise run check               # puerta de calidad completa: lo mismo que el CI
mise run formatear           # ruff + Prettier sobre todo el repo
mise run datos               # descarga fuentes y regenera web/public/datos.json
mise run auditar             # procedencia y frescura de los datos (solo lee)
mise run dev                 # Vite con recarga en caliente
```

Sin mise, los mismos comandos a mano (con `uv` y Node 24):
```bash
uv sync && npm ci --prefix web
uv run python scripts/build.py                                      # regenera datos.json
uv run pytest tests/test_build.py::test_nivel_manual_gana_siempre   # un test
cd web && npm run dev
```
Las tareas `check:py`, `check:audit` y `check:web` de `mise.toml` listan cada comando de la
puerta (ruff, ruff format, mypy, pytest con cobertura, pip-audit, ESLint, Prettier, Vitest con
cobertura, build). Las dependencias de Python se cambian con `uv add` / `uv remove`, que
actualizan `pyproject.toml` y `uv.lock`; nunca a mano.

Con Docker (en Git Bash de Windows, antepón `MSYS_NO_PATHCONV=1`):
```bash
docker compose run --rm pipeline scripts/fetch_alertas.py
docker compose run --rm pipeline scripts/fetch_trm.py
docker compose run --rm pipeline scripts/build.py
docker compose run --rm web                  # npm ci + npm test
docker compose up dev                        # Vite con recarga en caliente en :5173
docker compose up prd                        # sirve web/dist/ en http://localhost:8000 (requiere npm run build antes)
```
`data/`, `web/` y `scripts/` se montan como volúmenes, no se hornean en la imagen: son estado
versionado en git y el pipeline escribe de vuelta en el checkout. La imagen instala las
dependencias desde `uv.lock`, igual que en local y en CI.

Windows: `npm test` pasa por `web/scripts/vitest.mjs`, que normaliza la letra de unidad; sin
eso, Vitest no recoge ningún test si la terminal abre el repo como `c:\...` (minúscula).

## Arquitectura

### Precedencia (núcleo de `scripts/build.py`, función `resolver_ciudad`)

Nivel de alerta de una ciudad:
1. `nivel_manual` en `data/ciudades.yml`: gana siempre (p. ej. Mérida en nivel 1 y Mazatlán en nivel 4, aunque el feed califique a todo México con nivel 2).
2. El valor descargado, por código ISO3 del país.
3. `nivel_respaldo` curado, si la fuente no respondió y no hay override.

Cada ciudad lleva `nivel_origen` (`manual` / `state_dept` / `respaldo`). Lo mismo para el vuelo
con `vuelo_origen` (`amadeus` / `curado`).

`datos.json` también trae `niveles_pais`, el mapa ISO3 → nivel de todos los países del feed (no
solo los que tienen ciudad), que pinta el mapa base en `Mapa.jsx`. `fetch_alertas.py` resuelve
el ISO3 de cada aviso primero desde la URL (`destination.<iso3>.html`), lo que lo hace inmune a los
renombres del feed; descarta los códigos propios que empiezan por X (Gaza, Cisjordania, Kosovo,
Saba y San Eustaquio). Si la URL no trae código válido, usa el nombre con `data/paises_iso.yml`
como respaldo. Cada aviso registra `iso3_origen` (`url` / `nombre`). `NO_PINTAR` en
`fetch_alertas.py` deja grises a propósito ISO3 válidos (hoy solo la Antártida). Corre
`scripts/completar_paises_iso.py` cuando `alertas.json` reporte nombres nuevos en `sin_iso` que no
traen código en la URL; las exclusiones por nombre están en `EXCLUIDOS` de ese script, con la razón.

### Flujo de datos

```
data/*.yml (curado a mano, validado con pydantic en scripts/esquema.py)
        +
data/generado/*.json (descargado por scripts/fetch_*.py y commiteado)
        ↓ scripts/build.py
web/public/datos.json (único archivo que lee el frontend; Vite lo copia tal cual)
        ↓
App.jsx: fetch("./datos.json") al montar → mapa, tabla, comparador
```

- `scripts/esquema.py` valida cada YAML curado al cargarlo: un error de tipeo falla ahí, no en el sitio.
- `scripts/fetch_*.py` son independientes. Cada uno escribe su archivo en `data/generado/`, y el workflow los corre con `if: always()` y `continue-on-error` para que la caída de una fuente no bloquee las demás ni la publicación del sitio. `fetch_alertas.py` aborta sin escribir si recibe menos de 100 países.
- `scripts/sesion.py`: sesión de `requests` con reintentos y backoff. `scripts/salida.py`: marca de tiempo y escritura de JSON.
- `scripts/vigilar_cambios.py` (cambios de nivel frente al commit anterior) y `scripts/vigilar_datos_vencidos.py` (filas manuales con `verificado` de más de 6 meses, y ciudades con `nivel_manual` sin `verificado_nivel` o con más de 6 meses) producen el Markdown de los issues `alertas` y `datos-vencidos`.
- `scripts/fetch_vuelos.py` (Amadeus) está inactivo: Amadeus cerró su portal Self-Service el 2026-07-17. Todos los vuelos salen de `data/costos.yml`. Restaurar la automatización exige otro proveedor, no rotar credenciales; la decisión propuesta es no hacerlo ([ADR 0007](docs/adr/0007-vuelos-curados-como-rango.md)).
- `scripts/migrar_catalogo.py` y `scripts/migrar_procedencia.py` son migraciones de un solo uso que ya se corrieron. Se conservan como referencia histórica. `migrar_procedencia.py` estampó `verificado: 2026-10-03` en filas sin fuente: esa fecha no es una verificación.

### Frontend (`web/`)

React + Vite, con build (`npm run build` → `web/dist/`). Fue una reversión deliberada de una
versión anterior sin build: el *frontend* tiene build; el *pipeline* no.

- `web/src/calc.js`, `filtros.js`, `mundo-geo.js`, `textos.js` (textos derivados: versión corta del trámite, salvedades, explicación del nivel 0) y `posicion.js` (ubicación de la tarjeta del mapa) son módulos puros, sin React ni DOM. Por eso se prueban en el entorno `node` de Vitest y la migración a React fue de bajo riesgo. Lógica nueva va ahí, con su test.
- `web/src/App.jsx` tiene todo el estado compartido con `useState` (sin Redux ni Context; el prop-drilling alcanza a esta escala). Un objeto `motor` con los accesores de `calc.js` (`flyTot`, `dayTot`, `t30`, `nday`, `usd`, `sh`, …) se pasa a los componentes que muestran costos.
- `Mapa.jsx`: pan, zoom y arrastre con listeners imperativos en un `useEffect`, a propósito: el `wheel` de React es pasivo y `preventDefault()` no funcionaría. El radio de los marcadores (`r`) lo controla solo un `useLayoutEffect` con la lista filtrada como dependencia; nunca como prop de JSX, para que un re-render ajeno (escribir en la búsqueda) no lo pise.
- `Comparador.jsx`: Chart.js (`chart.js/auto`, por npm) imperativo con `new Chart(...)` dentro de un `useEffect` sin dependencias (se recrea en cada render; barato con máximo 4 ciudades) y con la guarda `if (!canvasRef.current) return` para cuando el `<canvas>` se desmonta.
- Tests: `calc.test.js`, `filtros.test.js`, `textos.test.js` y `posicion.test.js` en el entorno `node`. Los tests de componentes llevan `// @vitest-environment jsdom` por archivo; no cambies el entorno global.
- `nivel_origen` y `vuelo_origen` llegan en `datos.json`, pero ningún componente los muestra todavía.

### CI/CD

- `.github/workflows/ci.yml`: en cada PR y push a `main`, cuatro jobs en paralelo: `validar` (`mise run check:py` + `check:audit` + build en seco), `web` (`mise run check:web`), `imagen` (construye la imagen del cron) y `secretos` (gitleaks). Además: `codeql.yml` (Python, JS y Actions), `scorecard.yml` (OpenSSF), `pr.yml` (título del PR con Conventional Commits) y `release-please.yml` (apagado hasta habilitarlo; ver el workflow).
- Todas las actions están fijadas por SHA, con la versión en comentario, y cada job declara sus permisos mínimos.
- `.github/workflows/actualizar-datos.yml`: cron diario (06:00 Colombia). El job `actualizar` corre cada `fetch_*.py` y `build.py` en la misma imagen Docker que en local, commitea a `main` con identidad de bot y abre issues `pipeline-fallido`, `alertas` o `datos-vencidos` según el caso. Los pasos `fetch_*` y `vigilar_*` llevan `continue-on-error`: una fuente caída no impide publicar (el sitio sale con su último dato bueno) y el issue `pipeline-fallido` lista qué pasos fallaron. `build.py` no: si falla, el job falla y no se publica. El job `publicar` hace `npm ci` + `npm run build` en `web/` y publica `web/dist/` en Pages.
- La imagen base de Docker y `node:24-slim` están fijadas por digest. Dependabot revisa una vez al mes (las de seguridad no esperan), agrupa las menores, mantiene juntos `react`+`react-dom` y `vitest`+`@vitest/*` (por separado `npm ci` falla), espera 14 días antes de proponer una versión nueva e ignora ESLint 10 mientras `eslint-plugin-jsx-a11y` no lo soporte.
- El repositorio está en `github.com/AlbionDraig/guia-de-viajes` y el sitio se publica en `albiondraig.github.io/guia-de-viajes/`.

### Tests (`tests/`)

`test_build.py` (precedencia), `test_esquema.py` (validación pydantic), `test_fetch_alertas.py`
(parseo de títulos del Departamento de Estado), `test_fetch_trm.py`, `test_fetch_vuelos.py` y
`test_hooks_claude.py` (hooks de `.claude/` y heurística de la auditoría). `pytest` mide cobertura
y falla por debajo del piso de `pyproject.toml`; mypy es estricto en `scripts/` y `.claude/`.
Varios tests corren contra el catálogo *real* de `data/` (p. ej.
`test_catalogo_real_ids_unicos`, `test_catalogo_real_niveles_en_rango_0_a_4`): un YAML mal editado
rompe el CI directamente. No los cambies a fixtures.

## Documentación

| Qué | Dónde |
|---|---|
| Plan por fases y criterios de salida | [docs/plan-modernizacion.md](docs/plan-modernizacion.md) |
| Arquitectura actual y objetivo | [docs/arquitectura.md](docs/arquitectura.md) |
| Estado de los datos y fuentes | [docs/datos/](docs/datos/) |
| Decisiones (ADR) | [docs/adr/](docs/adr/README.md) |
| Contrato de `datos.json` | [docs/referencia/datos-json.md](docs/referencia/datos-json.md) |
| Guías (curaduría, operación, agentes) | [docs/guias/](docs/guias/) |

## Capa de IA (`.claude/`)

Agentes en `.claude/agents/` (`curador-datos`, `revisor-alertas`, `ingeniero-pipeline`,
`ingeniero-frontend`, `revisor-calidad`, `documentador`), skills en `.claude/skills/`
(`verificar`, `auditar-datos`, `agregar-destino`, `revisar-costos`, `triage-alertas`,
`depurar-pipeline`, `cambiar-contrato`, `nuevo-adr`) y hooks en `.claude/hooks/`. Detalle en
[docs/guias/trabajar-con-agentes.md](docs/guias/trabajar-con-agentes.md). Los agentes proponen;
las personas aprueban ([ADR 0009](docs/adr/0009-agentes-proponen-humanos-aprueban.md)).
