"""PreToolUse: bloquea la edición a mano de archivos generados por el pipeline.
Editarlos a mano rompe la auditoría por git (el diff ya no refleja lo que dijo la
fuente) y se pisa en la siguiente corrida.

- Edit|Write|MultiEdit|NotebookEdit: por la ruta del archivo. Es exacto.
- Bash|PowerShell: heurística sobre el texto del comando. Bloquea un comando que
  nombra una ruta generada junto a una operación de escritura (redirección, sed -i,
  tee, cp/mv/rm, Set-Content, write_text, open(..., "w")...). No ve escrituras
  indirectas: un script que escribe la ruta por dentro pasa. Por eso los scripts
  legítimos (`python scripts/build.py`, los fetch_*.py) siguen funcionando, y los
  comandos de git (restaurar, ver diffs) también.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import como_posix, fallar, leer_evento, rutas_tocadas  # noqa: E402

GENERADOS = {
    "data/generado/": "lo escriben scripts/fetch_*.py",
    "web/public/datos.json": "lo escribe scripts/build.py",
    "web/dist/": "lo escribe `npm run build`",
}
MENSAJE = (
    "Cambia la fuente (data/*.yml o el script) y regenera con `python scripts/build.py` "
    "(o el fetch_*.py correspondiente)."
)

_RUTA = r"data[\\/]+generado|web[\\/]+public[\\/]+datos\.json|web[\\/]+dist\b"
RUTA_GENERADA = re.compile(_RUTA, re.IGNORECASE)
# Redirección cuyo destino es una ruta generada (`> data/generado/x.json`). Una
# redirección a otro lado (`2>/dev/null`) no cuenta aunque el comando lea una.
# (?<![-=]): una flecha en texto ("build.py -> web/public/datos.json") no es redirección.
REDIRECCION = re.compile(r"(?<![-=])>{1,2}\s*['\"]?[^\s'\"|;&]*(" + _RUTA + ")", re.IGNORECASE)
# Comentario de shell al final de una línea: es texto, no algo que se ejecute.
COMENTARIO = re.compile(r"(^|\s)#\s.*$")
ESCRITURA = re.compile(
    # (?<![-\w]): `rm` como comando, no como flag (`docker compose run --rm`).
    r"\bsed\b[^|;&]*\s-i|\btee\b|(?<![-\w])(cp|mv|rm|truncate|touch|dd)\b|"
    r"\b(Set-Content|Add-Content|Out-File|Remove-Item|Move-Item|Copy-Item|New-Item|Clear-Content)\b|"
    r"write_text|write_bytes|\.write\(|open\([^)]*['\"][wax]\+?['\"]",
    re.IGNORECASE,
)
SOLO_GIT = re.compile(r"^\s*git\s", re.IGNORECASE)


def revisar_rutas(evento: dict[str, Any]) -> None:
    for ruta in rutas_tocadas(evento):
        r = como_posix(ruta)
        for prefijo, quien in GENERADOS.items():
            if r.lower() == prefijo.rstrip("/") or r.lower().startswith(prefijo):
                fallar(f"Bloqueado: `{r}` es un archivo generado ({quien}). No se edita a mano. {MENSAJE}")


def revisar_comando(comando: str) -> None:
    # Cada segmento de una cadena (`a && b; c | d`) se evalúa por separado.
    for crudo in re.split(r"&&|\|\||;|\n", comando):
        segmento = COMENTARIO.sub("", crudo)
        if SOLO_GIT.match(segmento):
            continue
        if REDIRECCION.search(segmento) or (RUTA_GENERADA.search(segmento) and ESCRITURA.search(segmento)):
            fallar(
                "Bloqueado: el comando parece escribir en un archivo generado "
                f"(`{segmento.strip()[:120]}`). Esos archivos no se editan a mano. {MENSAJE}"
            )


def main() -> None:
    evento = leer_evento()
    if evento.get("tool_name") in ("Bash", "PowerShell"):
        revisar_comando((evento.get("tool_input") or {}).get("command") or "")
    else:
        revisar_rutas(evento)


if __name__ == "__main__":
    main()
