"""Escritura compartida por los scripts que generan data/generado/*.json y web/datos.json."""

import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def ahora() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def guardar_json(ruta: Path, doc: dict[str, Any]) -> None:
    """Escribe `doc` en `ruta` de forma atómica.

    Se escribe a un temporal en el mismo directorio y se renombra con
    `os.replace`: si el proceso muere a mitad, el destino conserva el último
    dato bueno en vez de quedar un JSON truncado que el cron commitearía.
    """
    texto = json.dumps(doc, ensure_ascii=False, indent=1)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=ruta.parent, prefix=f".{ruta.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texto)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, ruta)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
