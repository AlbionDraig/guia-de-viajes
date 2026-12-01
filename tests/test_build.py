import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import build  # noqa: E402
from build import resolver_ciudad  # noqa: E402

CIUDAD_BASE = {
    "id": "x",
    "ciudad": "X",
    "zona": "Z",
    "pais": "País X",
    "region": "Región",
    "lat": 1.0,
    "lon": 2.0,
}


def test_nivel_manual_gana_siempre():
    c = {**CIUDAD_BASE, "iso3": "ABC", "nivel_manual": 4}
    r = resolver_ciudad(c, por_iso={"ABC": 1}, precios={}, costos={}, entradas={})
    assert r["nivel"] == 4
    assert r["nivel_origen"] == "manual"


def test_nivel_automatico_cuando_no_hay_manual():
    c = {**CIUDAD_BASE, "iso3": "ABC"}
    r = resolver_ciudad(c, por_iso={"ABC": 2}, precios={}, costos={}, entradas={})
    assert r["nivel"] == 2
    assert r["nivel_origen"] == "state_dept"


def test_nivel_respaldo_si_no_hay_automatico_ni_manual():
    c = {**CIUDAD_BASE, "iso3": "ZZZ", "nivel_respaldo": 3}
    r = resolver_ciudad(c, por_iso={"ABC": 2}, precios={}, costos={}, entradas={})
    assert r["nivel"] == 3
    assert r["nivel_origen"] == "respaldo"


def test_sin_ninguna_fuente_cae_a_nivel_0():
    c = {**CIUDAD_BASE}
    r = resolver_ciudad(c, por_iso={}, precios={}, costos={}, entradas={})
    assert r["nivel"] == 0
    assert r["nivel_origen"] == "respaldo"


def test_vuelo_amadeus_gana_sobre_curado():
    c = {**CIUDAD_BASE, "id": "cid"}
    costos = {"cid": {"vuelo": 999}}
    r = resolver_ciudad(c, por_iso={}, precios={"cid": 111}, costos=costos, entradas={})
    assert r["vuelo"] == 111
    assert r["vuelo_origen"] == "amadeus"


def test_vuelo_curado_si_no_hay_amadeus():
    c = {**CIUDAD_BASE, "id": "cid"}
    costos = {"cid": {"vuelo": 999}}
    r = resolver_ciudad(c, por_iso={}, precios={}, costos=costos, entradas={})
    assert r["vuelo"] == 999
    assert r["vuelo_origen"] == "curado"


def test_entrada_trae_los_campos_de_visa_del_pais():
    c = {**CIUDAD_BASE, "pais": "Narnia"}
    entradas = {"Narnia": {"tipo": "visa", "texto": "T", "estadia": "30 días", "tarifa": 50}}
    r = resolver_ciudad(c, por_iso={}, precios={}, costos={}, entradas=entradas)
    assert r["visa"] == "visa"
    assert r["tarifa"] == 50


def test_catalogo_real_no_tiene_ciudades_sin_coordenadas():
    ciudades = yaml.safe_load((RAIZ / "data" / "ciudades.yml").read_text(encoding="utf-8"))
    for c in ciudades:
        assert c.get("lat") is not None, f"{c['id']} sin lat"
        assert c.get("lon") is not None, f"{c['id']} sin lon"
        assert -90 <= c["lat"] <= 90, f"{c['id']} lat fuera de rango"
        assert -180 <= c["lon"] <= 180, f"{c['id']} lon fuera de rango"


def test_catalogo_real_niveles_en_rango_0_a_4():
    ciudades = yaml.safe_load((RAIZ / "data" / "ciudades.yml").read_text(encoding="utf-8"))
    for c in ciudades:
        for campo in ("nivel_manual", "nivel_respaldo"):
            if campo in c:
                assert c[campo] in (0, 1, 2, 3, 4), f"{c['id']}.{campo}={c[campo]} fuera de 0-4"


def test_catalogo_real_ids_unicos():
    ciudades = yaml.safe_load((RAIZ / "data" / "ciudades.yml").read_text(encoding="utf-8"))
    ids = [c["id"] for c in ciudades]
    assert len(ids) == len(set(ids)), "hay ids de ciudad repetidos en ciudades.yml"


def test_catalogo_real_toda_ciudad_resuelve_sin_reventar():
    ciudades = yaml.safe_load((RAIZ / "data" / "ciudades.yml").read_text(encoding="utf-8"))
    costos = yaml.safe_load((RAIZ / "data" / "costos.yml").read_text(encoding="utf-8"))
    entradas = yaml.safe_load((RAIZ / "data" / "entradas.yml").read_text(encoding="utf-8"))
    for c in ciudades:
        r = resolver_ciudad(c, por_iso={}, precios={}, costos=costos, entradas=entradas)
        assert r["nivel"] in (0, 1, 2, 3, 4)


def test_cargar_json_con_forma_invalida_cae_al_respaldo(tmp_path, monkeypatch, capsys):
    # Un JSON sintácticamente válido pero con la forma equivocada (ej. una
    # corrida a medias, o un cambio de formato en la fuente) debe degradar
    # igual que un archivo ausente, no colar un dato con forma inesperada ni
    # reventar el build.
    monkeypatch.setattr(build, "GEN", tmp_path)
    (tmp_path / "trm.json").write_text('{"trm": "no-es-un-numero"}', encoding="utf-8")
    resultado = build.cargar("trm.json", {"trm": 3144.0, "vigencia_desde": "respaldo"}, modelo=build._TrmDoc)
    assert resultado == {"trm": 3144.0, "vigencia_desde": "respaldo"}
    assert "no tiene la forma esperada" in capsys.readouterr().out


def test_cargar_json_truncado_cae_al_respaldo(tmp_path, monkeypatch, capsys):
    # Un archivo cortado a mitad (escritura interrumpida) no debe tumbar el
    # build: degrada al respaldo como un archivo ausente, con o sin modelo.
    monkeypatch.setattr(build, "GEN", tmp_path)
    (tmp_path / "trm.json").write_text('{"trm": 4100.5, "vigencia_de', encoding="utf-8")
    respaldo = {"trm": 3144.0, "vigencia_desde": "respaldo"}
    assert build.cargar("trm.json", respaldo, modelo=build._TrmDoc) == respaldo
    assert build.cargar("trm.json", respaldo) == respaldo
    assert "no es JSON válido" in capsys.readouterr().out


def test_paises_iso_real_cubre_la_mayoria_del_feed():
    # Red de seguridad contra una regresión silenciosa: antes de completar
    # data/paises_iso.yml (ver scripts/completar_paises_iso.py), solo 79 de
    # ~213 países del feed real tenían ISO3, y niveles_pais habría cubierto
    # peor que el LV hardcodeado que reemplaza en web/src/mundo-geo.js.
    paises_iso = yaml.safe_load((RAIZ / "data" / "paises_iso.yml").read_text(encoding="utf-8"))
    assert len(paises_iso) >= 150, (
        f"paises_iso.yml solo tiene {len(paises_iso)} países; "
        "corre scripts/completar_paises_iso.py tras el próximo fetch_alertas.py"
    )


def test_procedencia_del_nivel_no_cambia_la_forma_de_la_salida():
    # fuente_nivel/verificado_nivel llegan en el dict de la ciudad, pero no son parte
    # del contrato de datos.json todavía: la salida debe ser idéntica con y sin ellos.
    base = {**CIUDAD_BASE, "nivel_manual": 1}
    con = {**base, "fuente_nivel": "travel.state.gov", "verificado_nivel": "2026-12-01"}
    r_con = resolver_ciudad(con, por_iso={}, precios={}, costos={}, entradas={})
    r_sin = resolver_ciudad(base, por_iso={}, precios={}, costos={}, entradas={})
    assert r_con == r_sin
