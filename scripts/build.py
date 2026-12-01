"""
Une los datos curados a mano con los descargados automáticamente
y produce un único archivo que consume la página: web/public/datos.json

Regla de precedencia:
  1. override manual en ciudades.yml  (gana siempre, para casos como Tailandia)
  2. dato descargado automáticamente
  3. valor curado como respaldo
"""

import json
from pathlib import Path
from typing import Any

from esquema import cargar_ciudades, cargar_costos, cargar_entradas
from pydantic import BaseModel, ValidationError
from salida import ahora, guardar_json

RAIZ = Path(__file__).resolve().parents[1]
GEN = RAIZ / "data" / "generado"
# web/public/: Vite copia este directorio tal cual a dist/ sin procesarlo —
# datos.json se sigue descargando en runtime (fetch), nunca se empaqueta.
SALIDA = RAIZ / "web" / "public" / "datos.json"


# Formas mínimas de los JSON que ya vienen de scripts/fetch_*.py — solo los
# campos que resolver_ciudad()/main() de verdad leen más abajo, no un espejo
# completo de cada fetcher. Si el archivo no calza (ej. JSON corrupto pero
# sintácticamente válido, o una corrida a medias), se trata igual que un
# archivo ausente: cae al respaldo curado en vez de reventar o de colar un
# dato con una forma inesperada.
class _AlertaItem(BaseModel):
    pais: str
    nivel: int
    iso3: str | None = None


class _AlertasDoc(BaseModel):
    actualizado: str | None = None
    alertas: list[_AlertaItem] = []


class _TrmDoc(BaseModel):
    trm: float
    vigencia_desde: str | None = None
    actualizado: str | None = None


class _VuelosDoc(BaseModel):
    actualizado: str | None = None
    precios: dict[str, float] = {}


def cargar(
    nombre: str, defecto: dict[str, Any] | None = None, modelo: type[BaseModel] | None = None
) -> dict[str, Any]:
    defecto = {} if defecto is None else defecto
    p = GEN / nombre
    if not p.exists():
        print(f"[aviso] falta {nombre}, se usa el respaldo curado")
        return defecto
    try:
        crudo: dict[str, Any] = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        # Un JSON truncado (p. ej. una escritura interrumpida) degrada igual
        # que un archivo ausente o con forma inválida.
        print(f"[aviso] {nombre} no es JSON válido ({e}); se usa el respaldo curado")
        return defecto
    if modelo is not None:
        try:
            modelo(**crudo)
        except ValidationError as e:
            print(f"[aviso] {nombre} no tiene la forma esperada ({e}); se usa el respaldo curado")
            return defecto
    return crudo


def resolver_ciudad(
    c: dict[str, Any],
    por_iso: dict[str, int],
    precios: dict[str, float],
    costos: dict[str, dict[str, Any]],
    entradas: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Aplica la precedencia de datos a una ciudad y arma su entrada de salida.

    Precedencia del nivel: nivel_manual > dato automático (por iso3) > nivel_respaldo.
    """
    cid = c["id"]

    if "nivel_manual" in c:
        nivel, origen = c["nivel_manual"], "manual"  # estados de México, zonas con excepción
    elif c.get("iso3") in por_iso:
        nivel, origen = por_iso[c["iso3"]], "state_dept"
    else:
        nivel, origen = c.get("nivel_respaldo", 0), "respaldo"

    cst = costos.get(cid, {})
    if cid in precios:
        vuelo, origen_vuelo = precios[cid], "amadeus"
    else:
        vuelo, origen_vuelo = cst.get("vuelo", 0), "curado"

    ent = entradas.get(c["pais"], {})
    return {
        "id": cid,
        "ciudad": c["ciudad"],
        "zona": c["zona"],
        "pais": c["pais"],
        "region": c["region"],
        "iso3": c.get("iso3"),
        "iata": c.get("iata"),
        "lat": c["lat"],
        "lon": c["lon"],
        "nota": c.get("nota", ""),
        "nivel": nivel,
        "nivel_origen": origen,
        "vuelo": vuelo,
        "vuelo_origen": origen_vuelo,
        "aloj_eco": cst.get("aloj_eco"),
        "pers_eco": cst.get("pers_eco"),
        "aloj_med": cst.get("aloj_med"),
        "pers_med": cst.get("pers_med"),
        "visa": ent.get("tipo", "verificar"),
        "visa_texto": ent.get("texto", "Verificar"),
        "estadia": ent.get("estadia", "—"),
        "tarifa": ent.get("tarifa", 0),
    }


def main() -> None:
    ciudades = cargar_ciudades(RAIZ)
    costos = cargar_costos(RAIZ)
    entradas = cargar_entradas(RAIZ)

    alertas = cargar("alertas.json", modelo=_AlertasDoc)
    trm = cargar("trm.json", {"trm": 3144.0, "vigencia_desde": "respaldo"}, modelo=_TrmDoc)
    vuelos = cargar("vuelos.json", {"precios": {}}, modelo=_VuelosDoc)

    por_iso = {a["iso3"]: a["nivel"] for a in alertas.get("alertas", []) if a.get("iso3")}
    precios = vuelos.get("precios", {})

    salida = [resolver_ciudad(c, por_iso, precios, costos, entradas) for c in ciudades]
    avisos = [f"{c['id']}: sin alerta automática" for c in salida if c["nivel_origen"] == "respaldo"]

    doc = {
        "generado": ahora(),
        "trm": trm["trm"],
        "trm_vigencia": trm.get("vigencia_desde"),
        "fuentes": {
            "alertas": alertas.get("actualizado", "respaldo"),
            "trm": trm.get("actualizado", "respaldo"),
            "vuelos": vuelos.get("actualizado", "curado"),
        },
        "avisos": avisos,
        "ciudades": salida,
        # Nivel por país (no solo por ciudad), para pintar el mapa base completo
        # en Mapa.jsx — incluye países sin ninguna ciudad en el catálogo. Antes
        # vivía hardcodeado en web/src/mundo-geo.js (objeto LV), desacoplado de
        # este mismo por_iso que build.py ya calculaba y descartaba.
        "niveles_pais": por_iso,
    }
    guardar_json(SALIDA, doc)
    print(f"OK · {len(salida)} ciudades · TRM {doc['trm']} · {len(avisos)} avisos")


if __name__ == "__main__":
    main()
