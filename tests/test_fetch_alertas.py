import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import fetch_alertas  # noqa: E402
from fetch_alertas import (  # noqa: E402
    iso3_con_niveles_distintos,
    iso3_desde_url,
    nivel_desde_titulo,
    resolver_iso3,
)

BASE = "https://travel.state.gov/content/tsg_aem/us/en/home/international-travel/travel-advisories"
VIEJA = "https://travel.state.gov/content/travel/en/traveladvisories/traveladvisories"


def test_titulo_valido_con_guion_simple():
    pais, nivel = nivel_desde_titulo("Mexico - Level 2: Exercise Increased Caution")
    assert pais == "Mexico"
    assert nivel == 2


def test_titulo_valido_con_en_dash():
    pais, nivel = nivel_desde_titulo("France – Level 2: Exercise Increased Caution")
    assert pais == "France"
    assert nivel == 2


def test_titulo_valido_minusculas_en_level():
    pais, nivel = nivel_desde_titulo("Japan - level 1: Exercise Normal Precautions")
    assert pais == "Japan"
    assert nivel == 1


def test_titulo_sin_nivel_devuelve_none():
    pais, nivel = nivel_desde_titulo("Bulletin: Worldwide Caution")
    assert pais is None
    assert nivel is None


def test_titulo_con_espacios_extra():
    pais, nivel = nivel_desde_titulo("  Peru   -   Level 2: Exercise Increased Caution  ")
    assert pais == "Peru"
    assert nivel == 2


# --- ISO3 desde la URL del aviso -------------------------------------------------


def test_iso3_desde_url_nueva_valida():
    assert iso3_desde_url(f"{BASE}/destination.civ.html") == "CIV"


def test_iso3_desde_url_ignora_mayusculas_y_espacios():
    assert iso3_desde_url(f"  {BASE}/destination.DnK.html  ") == "DNK"
    assert iso3_desde_url(f"{BASE.upper()}/DESTINATION.CHN.HTML") == "CHN"


def test_iso3_desde_url_descarta_codigos_x_del_departamento_de_estado():
    for codigo in ("xgz", "xwb", "xks", "xqx", "XKS"):
        assert iso3_desde_url(f"{BASE}/destination.{codigo}.html") is None


def test_iso3_desde_url_vieja_o_vacia_devuelve_none():
    assert iso3_desde_url(f"{VIEJA}/tonga-travel-advisory.html") is None
    assert iso3_desde_url("") is None


def test_iso3_desde_url_rechaza_codigos_que_no_tienen_tres_letras():
    assert iso3_desde_url(f"{BASE}/destination.co.html") is None
    assert iso3_desde_url(f"{BASE}/destination.colo.html") is None
    assert iso3_desde_url(f"{BASE}/destination.c1v.html") is None
    assert iso3_desde_url(f"{BASE}/destination.civ.html?x=1") is None


def test_resolver_iso3_prefiere_la_url_sobre_el_nombre():
    fila = {"pais": "Côte d’Ivoire", "url": f"{BASE}/destination.civ.html"}
    assert resolver_iso3(fila, {"Côte d’Ivoire": "ZZZ"}) == ("CIV", "url")


def test_resolver_iso3_con_codigo_x_cae_al_nombre_o_queda_sin_iso3():
    fila = {"pais": "Kosovo", "url": f"{BASE}/destination.xks.html"}
    assert resolver_iso3(fila, {"Kosovo": "XKX"}) == ("XKX", "nombre")
    assert resolver_iso3(fila, {}) == (None, None)


def test_resolver_iso3_con_url_vieja_o_ausente_usa_el_nombre():
    vieja = {"pais": "Tonga", "url": f"{VIEJA}/tonga-travel-advisory.html"}
    assert resolver_iso3(vieja, {"Tonga": "TON"}) == ("TON", "nombre")
    assert resolver_iso3({"pais": "Tonga"}, {"Tonga": "TON"}) == ("TON", "nombre")


def test_resolver_iso3_no_pinta_antartida_ni_por_url_ni_por_nombre():
    por_url = {"pais": "Antarctica", "url": f"{BASE}/destination.ata.html"}
    por_nombre = {"pais": "Antarctica", "url": ""}
    assert resolver_iso3(por_url, {}) == (None, None)
    assert resolver_iso3(por_nombre, {"Antarctica": "ATA"}) == (None, None)


def test_bonaire_resuelve_a_bes_sin_colisionar_con_saba_y_sint_eustatius():
    bonaire = {"pais": "Bonaire", "url": f"{BASE}/destination.bes.html"}
    saba = {"pais": "Saba and Sint Eustatius", "url": f"{BASE}/destination.xqx.html"}
    assert resolver_iso3(bonaire, {}) == ("BES", "url")
    assert resolver_iso3(saba, {}) == (None, None)


def test_iso3_con_niveles_distintos_ignora_duplicados_con_el_mismo_nivel():
    filas = [
        {"pais": "Tonga", "nivel": 1, "iso3": "TON"},
        {"pais": "Tonga", "nivel": 1, "iso3": "TON"},
        {"pais": "Gaza", "nivel": 4, "iso3": None},
        {"pais": "Otro Gaza", "nivel": 3, "iso3": None},
    ]
    assert iso3_con_niveles_distintos(filas) == {}


def test_iso3_con_niveles_distintos_detecta_el_conflicto():
    filas = [
        {"pais": "Tonga", "nivel": 3, "iso3": "TON"},
        {"pais": "Tonga", "nivel": 1, "iso3": "TON"},
        {"pais": "Peru", "nivel": 2, "iso3": "PER"},
    ]
    assert iso3_con_niveles_distintos(filas) == {"TON": [1, 3]}


def test_main_resuelve_iso3_y_registra_el_origen(monkeypatch, tmp_path, capsys):
    filas = [
        {"pais": "Denmark", "nivel": 2, "fecha": "", "url": f"{BASE}/destination.dnk.html"},
        {"pais": "Gaza", "nivel": 4, "fecha": "", "url": f"{BASE}/destination.xgz.html"},
        {"pais": "Antarctica", "nivel": 2, "fecha": "", "url": f"{BASE}/destination.ata.html"},
        {"pais": "Tonga", "nivel": 1, "fecha": "", "url": f"{BASE}/destination.ton.html"},
        {"pais": "Tonga", "nivel": 3, "fecha": "", "url": f"{VIEJA}/tonga-travel-advisory.html"},
    ] + [
        {"pais": f"Pais {i}", "nivel": 1, "fecha": "", "url": f"{VIEJA}/p{i}-travel-advisory.html"}
        for i in range(100)
    ]
    mapa = tmp_path / "paises_iso.yml"
    mapa.write_text("Pais 0: AAA\nTonga: TON\n", encoding="utf-8")
    salida = tmp_path / "alertas.json"
    monkeypatch.setattr(fetch_alertas, "desde_api", MagicMock(return_value=filas))
    monkeypatch.setattr(fetch_alertas, "MAPA_ISO", mapa)
    monkeypatch.setattr(fetch_alertas, "SALIDA", salida)

    fetch_alertas.main()

    doc = json.loads(salida.read_text(encoding="utf-8"))
    por_pais = {a["pais"]: a for a in doc["alertas"]}
    assert (por_pais["Denmark"]["iso3"], por_pais["Denmark"]["iso3_origen"]) == ("DNK", "url")
    assert (por_pais["Pais 0"]["iso3"], por_pais["Pais 0"]["iso3_origen"]) == ("AAA", "nombre")
    assert por_pais["Gaza"]["iso3"] is None
    assert por_pais["Gaza"]["iso3_origen"] is None
    assert "Gaza" in doc["sin_iso"]
    assert por_pais["Antarctica"]["iso3"] is None
    assert "Antarctica" in doc["sin_iso"]
    assert "Denmark" not in doc["sin_iso"]
    assert "[aviso] varios avisos resuelven a TON con niveles [1, 3]" in capsys.readouterr().err
