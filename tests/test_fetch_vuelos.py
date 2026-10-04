import sys
from pathlib import Path
from unittest.mock import MagicMock

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import fetch_vuelos  # noqa: E402


def _respuesta(status_code=200, payload=None):
    r = MagicMock()
    r.status_code = status_code
    r.raise_for_status = MagicMock()
    r.json.return_value = payload or {}
    return r


def test_token_sin_credenciales_devuelve_none(monkeypatch):
    monkeypatch.delenv("AMADEUS_CLIENT_ID", raising=False)
    monkeypatch.delenv("AMADEUS_CLIENT_SECRET", raising=False)
    post = MagicMock()
    monkeypatch.setattr(fetch_vuelos.SESION, "post", post)
    assert fetch_vuelos.token() is None
    post.assert_not_called()


def test_token_degrada_si_amadeus_no_responde(monkeypatch):
    # Regresión directa del bug de Fase 0: Amadeus Self-Service está
    # decomisionado desde 2026-07-17, así que esta llamada falla en la
    # práctica siempre — token() debe devolver None, no reventar sin capturar.
    monkeypatch.setenv("AMADEUS_CLIENT_ID", "x")
    monkeypatch.setenv("AMADEUS_CLIENT_SECRET", "y")
    monkeypatch.setattr(fetch_vuelos.SESION, "post", MagicMock(side_effect=ConnectionError("caído")))
    assert fetch_vuelos.token() is None


def test_token_exitoso_devuelve_access_token(monkeypatch):
    monkeypatch.setenv("AMADEUS_CLIENT_ID", "x")
    monkeypatch.setenv("AMADEUS_CLIENT_SECRET", "y")
    r = _respuesta(payload={"access_token": "abc123"})
    monkeypatch.setattr(fetch_vuelos.SESION, "post", MagicMock(return_value=r))
    assert fetch_vuelos.token() == "abc123"


def test_buscar_devuelve_none_si_status_no_es_200(monkeypatch):
    monkeypatch.setattr(fetch_vuelos.SESION, "get", MagicMock(return_value=_respuesta(status_code=404)))
    assert fetch_vuelos.buscar("tk", "MID", "2026-12-01", "2026-12-15") is None


def test_buscar_devuelve_el_precio_minimo(monkeypatch):
    payload = {"data": [{"price": {"grandTotal": "450.00"}}, {"price": {"grandTotal": "380.50"}}]}
    monkeypatch.setattr(fetch_vuelos.SESION, "get", MagicMock(return_value=_respuesta(payload=payload)))
    assert fetch_vuelos.buscar("tk", "MID", "2026-12-01", "2026-12-15") == 380.5


def test_main_sin_token_no_guarda_nada(monkeypatch):
    monkeypatch.setattr(fetch_vuelos, "token", lambda: None)
    guardar = MagicMock()
    monkeypatch.setattr(fetch_vuelos, "guardar_json", guardar)
    fetch_vuelos.main()
    guardar.assert_not_called()
