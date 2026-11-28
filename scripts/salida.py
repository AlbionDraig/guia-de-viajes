"""Escritura compartida por los scripts que generan data/generado/*.json y web/datos.json."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def ahora() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def guardar_json(ruta: Path, doc: dict[str, Any]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
