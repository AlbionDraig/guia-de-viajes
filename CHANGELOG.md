# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). El proyecto
adoptará versiones semánticas con release-please en la Fase 1.

## [Sin publicar]

### Agregado

- Fase 1: `mise.toml` (versiones y tareas; `mise run check` es la puerta de calidad), `uv` con `uv.lock`, mypy estricto, cobertura con piso (Python 54 %, lógica del frontend 95 %), ESLint 9 con reglas de accesibilidad, Prettier, CodeQL, gitleaks, OpenSSF Scorecard, títulos de PR con Conventional Commits, release-please (apagado) y CODEOWNERS.
- Repositorio publicado en GitHub, sitio en GitHub Pages y primera corrida del cron (2026-11-28).
- `fuente_nivel` y `verificado_nivel` (opcionales) en `data/ciudades.yml` para registrar la procedencia de cada `nivel_manual`; el esquema los rechaza sin `nivel_manual`. El aviso de datos vencidos ahora lista los `nivel_manual` sin `verificado_nivel` o con más de 6 meses (hoy, los 34), y la auditoría cuenta cuántos tienen fecha. No cambia la forma de `datos.json`.

- Plan de acción y modernización por fases en `docs/plan-modernizacion.md`.
- Diagnóstico medido de la base de datos (`docs/datos/diagnostico.md`) y catálogo de fuentes oficiales candidatas (`docs/datos/fuentes.md`).
- Registro de decisiones de arquitectura: ADRs 0001–0011 en `docs/adr/`.
- Arquitectura actual y objetivo (`docs/arquitectura.md`), referencia del contrato de `datos.json` y guías de curaduría, operación y uso de agentes.
- Capa de IA en `.claude/`: 6 agentes especializados, 8 skills (incluida `auditar-datos`, con un script que reproduce el diagnóstico) y 3 hooks (bloqueo de archivos generados en ediciones y comandos de shell, validación de YAML con el esquema real, lint de Python sin modificar el archivo).
- `tests/test_hooks_claude.py`: 47 tests de los hooks y de la heurística de la auditoría; el lint del CI ahora también cubre `.claude/`.
- `CONTRIBUTING.md`, `SECURITY.md` y este changelog.

### Cambiado

- Datos: 15 de los 34 `nivel_manual` tienen procedencia (`fuente_nivel` + `verificado_nivel: 2026-12-01`): las 14 ciudades de EE. UU. (nivel 0 = decisión del catálogo; el Departamento de Estado no publica aviso para EE. UU. ni Puerto Rico) y Guayaquil (nivel 3 = Reconsider Travel al norte de la Av. Portete de Tarqui en el aviso de Ecuador del 2026-08-17). Los niveles no cambian. Pendientes: las 18 de México (el texto oficial al que se pudo acceder, del 2026-05-28, no trae niveles por estado y la página completa responde 403 a la descarga automática) y Galápagos (el aviso no le da nivel propio: hereda el 2 del país frente al 1 curado).
- Datos: las 162 filas de `data/costos.yml` sin fuente pierden la fecha `verificado: 2026-10-03` que estampó la migración (no era una verificación) y pasan a `verificado: null` con una fuente honesta; el aviso `datos-vencidos` las lista como pendientes de curaduría. Las cifras no cambian.
- Dependencias de Python en `pyproject.toml` + `uv.lock` (se eliminan `scripts/requirements*.txt`); la imagen de Docker instala desde el lock.
- Todas las GitHub Actions fijadas por SHA, con permisos mínimos por job; Dependabot agrupa y espera 14 días.
- Código formateado con ruff format y Prettier; saltos de línea LF fijados con `.gitattributes`.
- `AGENTS.md` pasa a ser la instrucción canónica para agentes de IA; `CLAUDE.md` la importa en lugar de duplicarla.
- `.gitignore` versiona `.claude/` salvo `settings.local.json`.

### Corregido

- `fetch_alertas.py` toma el ISO3 del código de la URL del aviso (`destination.<iso3>.html`) antes que del nombre, y lo registra en `iso3_origen`: el feed renombró países (Côte d’Ivoire, Denmark, Republic of Congo…) y el mapa dejaba de pintarlos. Los códigos `x..` del Departamento de Estado (Gaza, Cisjordania, Kosovo) no se aceptan como ISO3.
- En Windows, con la unidad en minúscula (`c:\`), Vitest no recogía ningún test; `web/scripts/vitest.mjs` lo evita.
- Los scripts `vigilar_*.py` del cron ya no ocultan sus fallos con `|| true`.
- Un fallo de `vigilar_*.py` ya no impide publicar el sitio (sigue abriendo el issue `pipeline-fallido`, que indica qué paso falló), y `verificado` como texto (`"2026-05-01"`) ya no rompe el aviso de datos vencidos.
- Una descarga caída (`fetch_*.py`) en el cron ya no impide publicar el sitio: antes el job quedaba en failure, los datos nuevos se commiteaban a `main` y el sitio no se republicaba hasta el día siguiente. Ahora se publica con el último dato bueno de esa fuente y el issue `pipeline-fallido` lista qué pasos fallaron. Si falla `build.py`, el job sigue fallando y no se publica.
- Hooks: salida en UTF-8 (los acentos llegaban como "�"), `validar-datos` usa el `.venv` del proyecto, y el hook de shell ya no confunde flechas `->` o comentarios con redirecciones.
- Documentación: el servicio de Docker Compose que sirve `web/dist/` se llama `prd`, no `sitio`; el de recarga en caliente es `dev`.
- Cron: los avisos de cambio de alerta y de datos vencidos se abren aunque un paso anterior haya fallado; antes, un fallo de `build.py` commiteaba el `alertas.json` nuevo sin abrir el issue `alertas` y el cambio se perdía.
- `guardar_json` escribe de forma atómica (temporal + `os.replace`): un proceso interrumpido ya no deja un JSON truncado en `data/generado/`, y `build.py` cae al respaldo si encuentra uno.

## Commit inicial · 2026-10-03 (`0c3fbca`, sin versión)

- Comparador estático de costos y alertas de viaje desde Bogotá, con pipeline de datos diario.
