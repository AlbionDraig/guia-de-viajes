# CLAUDE.md

Las instrucciones del proyecto están en `AGENTS.md`, compartidas con cualquier agente de IA.
Edítalas allí.

@AGENTS.md

## Específico de Claude Code

- **Hooks activos** (`.claude/settings.json`): editar `data/generado/**`, `web/public/datos.json` o `web/dist/**` queda bloqueado (de forma exacta en Edit/Write y heurística en comandos de shell); cada edición de `data/*.yml` se valida con `scripts/esquema.py`, y cada `.py` editado pasa por `ruff check` (solo reporta). Si un hook devuelve un error, corrígelo antes de seguir; no lo esquives.
- **Delega por rol:** curaduría de datos → `curador-datos`; cambios de alertas → `revisor-alertas`; antes de dar algo por terminado → skill `/verificar` y agente `revisor-calidad`.
- **Herramientas:** todo corre con `uv run …` (Python 3.12 del `.venv`) o con las tareas de `mise.toml`; sin `uv` en el PATH, `python -m uv`. En Git Bash (Windows), los comandos de Docker con rutas necesitan `MSYS_NO_PATHCONV=1`. Ojo con `&&` + `| tail`: el código de salida es el de `tail`; usa `set -o pipefail`.
- Para ver un cambio visual, levanta `npm run dev` en `web/` y revísalo en el navegador antes de darlo por hecho.
