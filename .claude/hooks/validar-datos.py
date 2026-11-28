"""PostToolUse (Edit|Write|MultiEdit): valida el YAML curado recién editado con
los mismos modelos pydantic que usa el pipeline (scripts/esquema.py), y le
devuelve al agente el error exacto si algo quedó mal escrito.

Los hooks corren con el `python` del PATH, que puede no tener pydantic: las
dependencias viven en el .venv de uv. En ese caso el hook se vuelve a lanzar
con el Python de .venv; si tampoco existe, avisa (sin bloquear) que no validó.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import (  # noqa: E402
    RAIZ,
    avisar,
    como_posix,
    fallar,
    leer_evento,
    python_del_proyecto,
    rutas_tocadas,
)

ARCHIVOS = {"data/ciudades.yml", "data/costos.yml", "data/entradas.yml", "data/paises_iso.yml"}
ISO3 = re.compile(r"^[A-Z]{3}$")
_RELANZADO = "VALIDAR_DATOS_RELANZADO"


def dependencias_disponibles() -> bool:
    try:
        import pydantic  # noqa: F401
        import yaml  # noqa: F401
    except ImportError:
        return False
    return True


def validar(ruta: str) -> None:
    import yaml

    sys.path.insert(0, str(RAIZ / "scripts"))
    import esquema

    try:
        if ruta == "data/ciudades.yml":
            esquema.cargar_ciudades(RAIZ)
        elif ruta == "data/costos.yml":
            esquema.cargar_costos(RAIZ)
        elif ruta == "data/entradas.yml":
            esquema.cargar_entradas(RAIZ)
        elif ruta == "data/paises_iso.yml":
            crudo = yaml.safe_load((RAIZ / ruta).read_text(encoding="utf-8")) or {}
            malos = {k: v for k, v in crudo.items() if not (isinstance(v, str) and ISO3.match(v))}
            if malos:
                raise ValueError(f"valores que no son ISO3 en mayúsculas: {malos}")
    except Exception as e:  # noqa: BLE001 - cualquier fallo de carga es un dato inválido
        fallar(
            f"`{ruta}` no pasa la validación del esquema:\n{e}\n"
            "Corrige el archivo antes de seguir (ver scripts/esquema.py)."
        )


def main() -> None:
    evento = leer_evento()
    rutas = [como_posix(r) for r in rutas_tocadas(evento) if como_posix(r) in ARCHIVOS]
    if not rutas:
        return
    if not dependencias_disponibles():
        venv = python_del_proyecto()
        # Marca en el entorno en vez de comparar intérpretes: en Linux .venv/bin/python
        # es un enlace al Python del sistema y resolve() los daría por iguales.
        if venv is not None and not os.environ.get(_RELANZADO):
            hijo = subprocess.run(
                [str(venv), __file__],
                input=json.dumps(evento).encode(),
                capture_output=True,
                env={**os.environ, _RELANZADO: "1"},
            )
            sys.stdout.buffer.write(hijo.stdout)
            sys.stderr.buffer.write(hijo.stderr)
            sys.exit(hijo.returncode)
        avisar(
            f"[validar-datos] omitido: faltan pydantic/PyYAML; {', '.join(rutas)} NO se validó. "
            "Corre `mise run instalar` (o `uv sync`) para crear el entorno .venv."
        )
    for ruta in rutas:
        validar(ruta)


if __name__ == "__main__":
    main()
