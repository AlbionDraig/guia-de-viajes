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


def segmentos(comando: str) -> list[str]:
    """Parte una cadena (`a && b; c || d`, o varias líneas) en segmentos y les quita
    los comentarios de shell (`# ...` hasta el fin de línea), que son texto y no se
    ejecutan. Es heurística, con un escáner simple de comillas: un `#`, `;` o `&&`
    entre comillas simples o dobles es parte del argumento, así que
    `echo "a # b" > data/generado/x.json` sigue contando como redirección. Un `#`
    solo abre comentario al inicio de una palabra y seguido de espacio."""
    partes: list[str] = []
    actual: list[str] = []
    comilla: str | None = None
    en_comentario = False
    i, n = 0, len(comando)

    def cortar() -> None:
        partes.append("".join(actual))
        actual.clear()

    while i < n:
        c = comando[i]
        if en_comentario:
            if c == "\n":
                en_comentario = False
                cortar()
        elif comilla is not None:
            actual.append(c)
            if c == comilla:
                comilla = None
            elif c == "\\" and comilla == '"' and i + 1 < n:
                actual.append(comando[i + 1])  # `\"` no cierra la comilla doble
                i += 1
        elif c == "\\" and i + 1 < n:
            actual.append(comando[i : i + 2])  # `\#`, `\'`... escapados: literales
            i += 1
        elif c in "'\"":
            comilla = c
            actual.append(c)
        elif c == "#" and (i == 0 or comando[i - 1].isspace()) and (i + 1 == n or comando[i + 1].isspace()):
            en_comentario = True
        elif comando.startswith(("&&", "||"), i):
            cortar()
            i += 1
        elif c in ";\n":
            cortar()
        else:
            actual.append(c)
        i += 1
    cortar()
    return partes


def revisar_comando(comando: str) -> None:
    # Cada segmento de una cadena (`a && b; c | d`) se evalúa por separado.
    for segmento in segmentos(comando):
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
