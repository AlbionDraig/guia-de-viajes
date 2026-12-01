"""Escritura compartida por los scripts que generan data/generado/*.json y web/datos.json."""

import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def ahora() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _modo_final(ruta: Path) -> int:
    """Modo que debe tener `ruta` tras escribirla: el actual o el del umask.

    `mkstemp` crea el temporal con 0600 y `os.replace` lo conserva. En el cron
    los fetch corren como root dentro de Docker y los pasos siguientes como
    `runner`: un 0600 les impediría leer el archivo y hacer `git add`.
    """
    try:
        return os.stat(ruta).st_mode & 0o777
    except FileNotFoundError:
        previo = os.umask(0)
        os.umask(previo)
        return 0o666 & ~previo


def guardar_json(ruta: Path, doc: dict[str, Any]) -> None:
    """Escribe `doc` en `ruta` de forma atómica.

    Se escribe a un temporal en el mismo directorio y se renombra con
    `os.replace`: si el proceso muere a mitad, el destino conserva el último
    dato bueno en vez de quedar un JSON truncado que el cron commitearía.
    El archivo final conserva el modo del anterior (o 0666 & ~umask si es
    nuevo), como hacía `write_text`.
    """
    texto = json.dumps(doc, ensure_ascii=False, indent=1)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    modo = _modo_final(ruta)
    fd, tmp = tempfile.mkstemp(dir=ruta.parent, prefix=f".{ruta.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texto)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
