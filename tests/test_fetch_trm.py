import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import fetch_trm  # noqa: E402


def _respuesta(payload):
    r = MagicMock()
    r.raise_for_status = MagicMock()
    r.json.return_value = payload
    return r


def test_main_guarda_la_fila_mas_reciente(monkeypatch, tmp_path):
    filas = [
        {
            "valor": "3123.28",
            "vigenciadesde": "2026-10-01T00:00:00.000",
            "vigenciahasta": "2026-10-01T00:00:00.000",
        },
        {"valor": "3140.00", "vigenciadesde": "2026-09-30T00:00:00.000"},
    ]
    monkeypatch.setattr(fetch_trm.SESION, "get", MagicMock(return_value=_respuesta(filas)))
    salida = tmp_path / "trm.json"
    monkeypatch.setattr(fetch_trm, "SALIDA", salida)

    fetch_trm.main()

    import json

    doc = json.loads(salida.read_text(encoding="utf-8"))
    assert doc["trm"] == 3123.28
    assert doc["vigencia_desde"] == "2026-10-01"
    assert len(doc["serie"]) == 2


def test_main_aborta_si_el_dataset_no_devuelve_filas(monkeypatch):
    monkeypatch.setattr(fetch_trm.SESION, "get", MagicMock(return_value=_respuesta([])))
    with pytest.raises(SystemExit):
        fetch_trm.main()
