"""PostToolUse (Edit|Write|MultiEdit): valida el YAML curado recién editado con
los mismos modelos pydantic que usa el pipeline (scripts/esquema.py), y le
devuelve al agente el error exacto si algo quedó mal escrito.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import RAIZ, avisar, como_posix, fallar, leer_evento, rutas_tocadas  # noqa: E402

ARCHIVOS = {"data/ciudades.yml", "data/costos.yml", "data/entradas.yml", "data/paises_iso.yml"}
ISO3 = re.compile(r"^[A-Z]{3}$")


def validar(ruta: str) -> None:
    try:
        import yaml

        sys.path.insert(0, str(RAIZ / "scripts"))
        import esquema
    except ImportError as e:
        # Sin dependencias instaladas no se puede validar: avisar (visible) sin bloquear.
        avisar(
            f"[validar-datos] omitido: falta una dependencia ({e}); `{ruta}` NO se validó. "
            "Instala con `pip install -r scripts/requirements-dev.txt`."
        )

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
    for ruta in rutas_tocadas(leer_evento()):
        r = como_posix(ruta)
        if r in ARCHIVOS:
            validar(r)


if __name__ == "__main__":
    main()
