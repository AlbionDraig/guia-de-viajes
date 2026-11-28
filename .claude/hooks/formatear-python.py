"""PostToolUse (Edit|Write|MultiEdit): pasa `ruff check` sobre el .py recién
editado y le devuelve al agente los problemas encontrados. Solo reporta: no
modifica el archivo.

Por qué no `--fix`: un agente suele agregar un import en una edición y su uso en
la siguiente. Con `--fix`, ruff borraría el import "sin usar" en medio (F401) y
el reordenamiento de imports (I) cambiaría el archivo bajo los pies del agente,
rompiendo el siguiente `old_string`. Por la misma razón se ignoran F401 e I,
que son transitorios en una edición a medias; el CI los sigue revisando.

Por qué no `ruff format`: reescribiría el archivo después de cada edición y el
siguiente `old_string` del agente dejaría de coincidir. El formato lo exige el
CI (`ruff format --check`) y se aplica con `mise run formatear`.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import RAIZ, avisar, como_posix, fallar, leer_evento, rutas_tocadas  # noqa: E402

IGNORAR = "F401,I"


def comando_ruff() -> list[str] | None:
    if shutil.which("ruff"):
        return ["ruff"]
    try:
        subprocess.run([sys.executable, "-m", "ruff", "--version"], capture_output=True, check=True)
        return [sys.executable, "-m", "ruff"]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def main() -> None:
    rutas = [r for r in rutas_tocadas(leer_evento()) if r.suffix == ".py"]
    if not rutas:
        return
    ruff = comando_ruff()
    if ruff is None:
        avisar(
            "[formatear-python] ruff no está instalado; se omite el lint. "
            "Corre `mise run instalar` (o `uv sync`)."
        )
        return
    for ruta in rutas:
        r = como_posix(ruta)
        res = subprocess.run(
            [*ruff, "check", "--no-fix", "--ignore", IGNORAR, "--output-format", "concise", r],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            fallar(
                f"ruff encontró problemas en `{r}` (si son de una edición a medias, "
                f"ignóralos hasta terminar):\n{res.stdout}{res.stderr}"
            )


if __name__ == "__main__":
    main()
