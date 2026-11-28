import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from esquema import (  # noqa: E402
    Ciudad,
    CostoCiudad,
    EntradaPais,
    cargar_ciudades,
    cargar_costos,
    cargar_entradas,
)


def test_ciudad_valida():
    Ciudad(id="x", ciudad="X", zona="Z", pais="P", region="R", lat=1.0, lon=2.0)


def test_ciudad_sin_lat_falla():
    with pytest.raises(ValidationError):
        Ciudad(ciudad="X", zona="Z", pais="P", region="R", lon=2.0)  # type: ignore[call-arg]  # inválido a propósito


def test_ciudad_lat_fuera_de_rango_falla():
    with pytest.raises(ValidationError):
        Ciudad(id="x", ciudad="X", zona="Z", pais="P", region="R", lat=200.0, lon=2.0)


def test_ciudad_nivel_manual_fuera_de_0_a_4_falla():
    with pytest.raises(ValidationError):
        Ciudad(id="x", ciudad="X", zona="Z", pais="P", region="R", lat=1.0, lon=2.0, nivel_manual=9)


def test_costo_negativo_falla():
    with pytest.raises(ValidationError):
        CostoCiudad(vuelo=-10, aloj_eco=1, pers_eco=1, aloj_med=1, pers_med=1)


def test_entrada_pais_valida():
    EntradaPais(tipo="free", texto="Sin visa", estadia="90 días", tarifa=0)


def test_costo_sin_fuente_ni_verificado_sigue_siendo_valido():
    # Opcionales a propósito: no deben romper filas viejas que aún no migraron.
    CostoCiudad(vuelo=1, aloj_eco=1, pers_eco=1, aloj_med=1, pers_med=1)


def test_costo_con_fuente_y_verificado():
    # Como lo carga esquema.py desde el YAML: un dict; pydantic convierte el texto a date.
    c = CostoCiudad.model_validate(
        {
            "vuelo": 1,
            "aloj_eco": 1,
            "pers_eco": 1,
            "aloj_med": 1,
            "pers_med": 1,
            "fuente": "Numbeo",
            "verificado": "2026-10-03",
        }
    )
    assert c.fuente == "Numbeo"
    assert str(c.verificado) == "2026-10-03"


def test_catalogo_real_costos_y_entradas_tienen_procedencia():
    # Tras scripts/migrar_procedencia.py, ninguna fila manual debería quedar
    # sin al menos una fuente/fecha declarada (aunque sea el placeholder
    # honesto de la migración) — así no vuelve a quedar un dato "quemado"
    # sin ninguna etiqueta de procedencia.
    costos = cargar_costos(RAIZ)
    entradas = cargar_entradas(RAIZ)
    for cid, fila in costos.items():
        assert fila.get("verificado") is not None, f"{cid} sin fecha de verificación"
    for pais, fila in entradas.items():
        assert fila.get("verificado") is not None, f"{pais} sin fecha de verificación"


def test_catalogo_real_carga_y_valida_sin_errores():
    ciudades = cargar_ciudades(RAIZ)
    costos = cargar_costos(RAIZ)
    entradas = cargar_entradas(RAIZ)
    assert len(ciudades) > 0
    assert len(costos) > 0
    assert len(entradas) > 0
