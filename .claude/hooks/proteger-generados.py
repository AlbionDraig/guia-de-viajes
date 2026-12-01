"""PreToolUse: bloquea la edición a mano de archivos generados por el pipeline.
Editarlos a mano rompe la auditoría por git (el diff ya no refleja lo que dijo la
fuente) y se pisa en la siguiente corrida.

- Edit|Write|MultiEdit|NotebookEdit: por la ruta del archivo. Es exacto.
- Bash|PowerShell: heurística sobre el texto del comando. Bloquea un comando que
  nombra una ruta generada junto a una operación de escritura (redirección, sed -i,
  tee, cp/mv/rm, Set-Content, write_text, open(..., "w")...). No ve escrituras
  indirectas: un script que escribe la ruta por dentro pasa. Por eso los scripts
  legítimos (`python scripts/build.py`, los fetch_*.py) siguen funcionando, y los
  comandos de git (restaurar, ver diffs) también, salvo que el segmento redirija a una
  ruta generada: la redirección es del shell, no de git. Eso incluye
  `git show HEAD:<ruta> > <ruta>`; para restaurar un generado a la versión commiteada
  está `git checkout -- <ruta>`, que no redirige y sí pasa.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, NamedTuple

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
# Cubre `>`, `>>`, `>|`, `&>`, `>&archivo` (bash: stdout y stderr al archivo) y los
# `*>`/`2>` de PowerShell; `2>&1` y `>&2` no nombran una ruta y no cuentan.
# (?<![-=]): una flecha en texto ("build.py -> web/public/datos.json") no es redirección.
REDIRECCION = re.compile(r"(?<![-=])>{1,2}\|?&?\s*['\"]?[^\s'\"|;&]*(" + _RUTA + ")", re.IGNORECASE)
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


def _es_separador(comando: str, i: int) -> bool:
    """`|` o `&` suelto (fuera de comillas) que separa comandos. No lo es si forma parte
    de una redirección: `2>&1`, `>&2`, `<&3`, `&>archivo` o `>|archivo`."""
    if i > 0 and comando[i - 1] in "<>":
        return False
    return not (comando[i] == "&" and comando[i + 1 : i + 2] == ">")


class Segmento(NamedTuple):
    texto: str
    # Una sola línea física y con las comillas cerradas: solo entonces el escáner
    # sabe con certeza dónde empieza y termina el segmento.
    limpio: bool


def segmentos(comando: str, powershell: bool = False) -> list[Segmento]:
    """Parte una cadena (`a && b; c || d`, o varias líneas) en segmentos y les quita
    los comentarios de shell (`# ...` hasta el fin de línea), que son texto y no se
    ejecutan. Es heurística, con un escáner simple de comillas: un `#`, `;` o `&&`
    entre comillas simples o dobles es parte del argumento, así que
    `echo "a # b" > data/generado/x.json` sigue contando como redirección. Un `#`
    solo abre comentario al inicio de una palabra y seguido de espacio.

    El carácter de escape es `\\` en bash y la comilla invertida en PowerShell (donde
    `\\` es separador de ruta: `"C:\\repo\\"` cierra la comilla). No modela `$'...'`
    de bash, heredocs ni subshells: una comilla que el escáner cree abierta se traga
    el resto del comando, y por eso ese segmento sale con `limpio=False`."""
    trozos, comilla_abierta = _escanear(comando, powershell)
    partes: list[Segmento] = []
    actual: list[str] = []

    def cortar(abierta: bool = False) -> None:
        texto = "".join(actual)
        partes.append(Segmento(texto, not abierta and "\n" not in texto))
        actual.clear()

    saltar = -1
    for trozo in trozos:
        i, texto, tipo = trozo
        if i <= saltar or tipo == "comentario":
            continue
        if tipo != "codigo":
            actual.append(texto)  # entre comillas o escapado: literal
        elif comando.startswith(("&&", "||"), i):
            cortar()
            saltar = i + 1
        elif texto in ";\n":
            cortar()
        elif texto in "|&" and _es_separador(comando, i):
            cortar()  # tubería o segundo plano: `git status | tee x`, `git status & echo x > y`
        else:
            actual.append(texto)
    cortar(comilla_abierta)
    return partes


class _Trozo(NamedTuple):
    inicio: int
    texto: str
    # "codigo", "comilla" (dentro de comillas, delimitadores incluidos), "escapado"
    # (`\#`, `\'`... literales fuera de comillas) o "comentario" (`# ...`, se descarta).
    tipo: str


def _escanear(comando: str, powershell: bool) -> tuple[list[_Trozo], bool]:
    """El escáner de comillas, escapes y comentarios que comparten `segmentos()` y
    `_redirige_a_generado()`: así los dos ven las mismas comillas. Devuelve los trozos y
    si quedó una comilla abierta al final."""
    escape = "`" if powershell else "\\"
    trozos: list[_Trozo] = []
    comilla: str | None = None
    en_comentario = False
    i, n = 0, len(comando)
    while i < n:
        c = comando[i]
        if en_comentario:
            en_comentario = c != "\n"
            trozos.append(_Trozo(i, c, "comentario" if en_comentario else "codigo"))
        elif comilla is not None:
            if c == comilla:
                comilla = None
            elif c == escape and comilla == '"' and i + 1 < n:
                c = comando[i : i + 2]  # `\"` no cierra la comilla doble
            trozos.append(_Trozo(i, c, "comilla"))
            i += len(c) - 1
        elif c == escape and i + 1 < n:
            trozos.append(_Trozo(i, comando[i : i + 2], "escapado"))
            i += 1
        elif c in "'\"":
            comilla = c
            trozos.append(_Trozo(i, c, "comilla"))
        elif c == "#" and (i == 0 or comando[i - 1].isspace()) and (i + 1 == n or comando[i + 1].isspace()):
            en_comentario = True
            trozos.append(_Trozo(i, c, "comentario"))
        else:
            trozos.append(_Trozo(i, c, "codigo"))
        i += 1
    return trozos, comilla is not None


def _redirige_a_generado(segmento: str, powershell: bool = False) -> bool:
    """Si el segmento redirige a una ruta generada, sin contar el texto entre comillas
    de los argumentos: en `git commit -m "build.py > web/public/datos.json"` el `>` es
    texto del mensaje. Un destino entre comillas (`> "web/public/datos.json"`) sí cuenta:
    lo que va justo después de un operador de redirección se conserva. Las comillas las
    decide el mismo escáner que `segmentos()`, con los escapes de cada shell."""
    salida: list[str] = []
    citado: list[str] = []

    def volcar() -> None:
        if citado:
            destino = "".join(salida).rstrip().endswith((">", "|", "&"))
            salida.append("".join(citado) if destino else "''")
            citado.clear()

    for _i, texto, tipo in _escanear(segmento, powershell)[0]:
        if tipo == "comilla":
            citado.append(texto)
        else:
            volcar()
            salida.append(texto)
    volcar()
    return REDIRECCION.search("".join(salida)) is not None


def revisar_comando(comando: str, powershell: bool = False) -> None:
    # Cada segmento de una cadena (`a && b || c; d | e & f`, o varias líneas) se evalúa
    # por separado; `segmentos()` no corta en las redirecciones `2>&1`, `&>` ni `>|`.
    for segmento, limpio in segmentos(comando, powershell):
        # La exención de git solo vale si el segmento es de verdad un comando git:
        # uno multilínea o con una comilla sin cerrar puede arrastrar comandos que
        # vinieron después (`git log --format='%h" && echo x > data/generado/a.json`).
        # Coste aceptado: un `git commit -m` multilínea que nombra una ruta generada y
        # una palabra como `rm` se bloquea (falso positivo que ya existía).
        # Tampoco vale si el segmento redirige a una ruta generada (`git log > x`,
        # `git show HEAD:<ruta> > <ruta>`): quien escribe es el shell, no git.
        es_git = limpio and SOLO_GIT.match(segmento) is not None
        if es_git and not _redirige_a_generado(segmento, powershell):
            continue
        if REDIRECCION.search(segmento) or (RUTA_GENERADA.search(segmento) and ESCRITURA.search(segmento)):
            restaurar = " Para restaurarlo a lo commiteado: `git checkout -- <ruta>`." if es_git else ""
            fallar(
                "Bloqueado: el comando parece escribir en un archivo generado "
                f"(`{segmento.strip()[:120]}`). Esos archivos no se editan a mano. {MENSAJE}{restaurar}"
            )


def main() -> None:
    evento = leer_evento()
    tool = evento.get("tool_name")
    if tool in ("Bash", "PowerShell"):
        revisar_comando((evento.get("tool_input") or {}).get("command") or "", tool == "PowerShell")
    else:
        revisar_rutas(evento)


if __name__ == "__main__":
    main()
