"""Utilidades compartidas por los hooks de Claude Code de este repo.

Los hooks reciben por stdin el JSON del evento (tool_name, tool_input, ...).
Convención de salida (ver docs de hooks de Claude Code):
  - exit 0  -> continúa normal
  - exit 2  -> bloquea (PreToolUse) o le devuelve el mensaje de stderr al agente (PostToolUse)
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
# Ruta estilo MSYS/Git Bash ("/c/Users/...") que Python en Windows no reconoce como absoluta.
_MSYS = re.compile(r"^/([a-zA-Z])/(.*)$")

# Claude Code lee la salida del hook como UTF-8. En Windows la salida por defecto es
# cp1252 y los acentos llegaban como "�"; se fuerza UTF-8 (la entrada también se lee
# como UTF-8, en leer_evento).
for _flujo in (sys.stdout, sys.stderr):
    if hasattr(_flujo, "reconfigure"):
        _flujo.reconfigure(encoding="utf-8", errors="replace")


def _normalizar(cruda: str) -> Path:
    if os.name == "nt":
        m = _MSYS.match(cruda)
        if m:
            cruda = f"{m.group(1)}:/{m.group(2)}"
    return Path(cruda)


def leer_evento() -> dict[str, Any]:
    # El JSON llega en UTF-8; se leen bytes para no depender de la codificación del sistema.
    try:
        evento = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except (json.JSONDecodeError, ValueError):
        return {}
    return evento if isinstance(evento, dict) else {}


def rutas_tocadas(evento: dict[str, Any]) -> list[Path]:
    """Rutas de archivo que el tool va a tocar (o tocó), relativas a la raíz del repo."""
    entrada = evento.get("tool_input") or {}
    crudas = [entrada.get("file_path"), entrada.get("notebook_path")]
    rutas = []
    for cruda in filter(None, crudas):
        p = _normalizar(cruda)
        if not p.is_absolute():
            p = RAIZ / p
        try:
            rutas.append(p.resolve().relative_to(RAIZ.resolve()))
        except ValueError:
            continue  # fuera del repo: no es asunto de estos hooks
    return rutas


def python_del_proyecto() -> Path | None:
    """El Python del entorno de uv (.venv), que sí tiene las dependencias del pipeline."""
    for rel in (".venv/Scripts/python.exe", ".venv/bin/python"):
        p = RAIZ / rel
        if p.exists():
            return p
    return None


def como_posix(p: Path) -> str:
    return p.as_posix()


def fallar(mensaje: str) -> None:
    print(mensaje, file=sys.stderr)
    sys.exit(2)


def avisar(mensaje: str) -> None:
    """Aviso visible que no bloquea. Con exit 0, Claude Code ignora el stderr, así que
    el aviso va como `systemMessage` en el JSON de salida."""
    print(json.dumps({"systemMessage": mensaje}, ensure_ascii=False))
    sys.exit(0)
