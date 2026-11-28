"""
Descarga los niveles de alerta del Departamento de Estado de EE. UU.

Fuente primaria : https://cadataapi.state.gov/api/TravelAdvisories   (JSON oficial)
Fuente de respaldo: https://travel.state.gov/_res/rss/TAsTWs.xml      (RSS oficial)

Salida: data/generado/alertas.json
"""

import re
import sys
from pathlib import Path
from typing import Any

import yaml
from salida import ahora, guardar_json
from sesion import sesion_con_reintentos

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "data" / "generado" / "alertas.json"
MAPA_ISO = RAIZ / "data" / "paises_iso.yml"

API = "https://cadataapi.state.gov/api/TravelAdvisories"
RSS = "https://travel.state.gov/_res/rss/TAsTWs.xml"
UA = {"User-Agent": "viajes-desde-bogota/1.0 (proyecto personal)"}
SESION = sesion_con_reintentos()

# "Mexico - Level 2: Exercise Increased Caution"
PATRON = re.compile(r"^(.*?)\s*[-–]\s*Level\s*(\d)", re.I)

# ".../travel-advisories/destination.civ.html" -> "civ"
PATRON_URL = re.compile(r"/destination\.([a-z]{3})\.html$", re.I)

# ISO3 válidos que a propósito no llegan al mapa, vengan de la URL o del nombre: el aviso
# queda con iso3=None y en sin_iso. (Las exclusiones por nombre viven en
# EXCLUIDOS de scripts/completar_paises_iso.py.)
NO_PINTAR = {
    "ATA": "Antártida no es un destino con viajeros ni ciudades; pintarla teñiría toda la "
    "franja inferior del mapa con su nivel. Se deja gris.",
}


def nivel_desde_titulo(titulo: str) -> tuple[str | None, int | None]:
    m = PATRON.match(titulo.strip())
    if not m:
        return None, None
    return m.group(1).strip(), int(m.group(2))


def iso3_desde_url(url: str) -> str | None:
    """ISO3 del código en la URL nueva del aviso (``destination.<xxx>.html``).

    Los códigos que empiezan por X (``xgz`` Gaza, ``xwb`` Cisjordania, ``xks`` Kosovo,
    ``xqx`` Saba y San Eustaquio) son propios del Departamento de Estado y no ISO 3166-1:
    se descartan para que no lleguen al mapa como si lo fueran.
    """
    m = PATRON_URL.search(url.strip())
    if not m:
        return None
    codigo = m.group(1).upper()
    if codigo.startswith("X"):
        return None
    return codigo


def resolver_iso3(fila: dict[str, Any], por_nombre: dict[str, str]) -> tuple[str | None, str | None]:
    """ISO3 de un aviso y el método que lo resolvió: primero la URL, luego el nombre.

    Un ISO3 de NO_PINTAR se descarta venga de donde venga: (None, None).
    """
    iso3: str | None = iso3_desde_url(fila.get("url") or "")
    origen = "url"
    if not iso3:
        iso3, origen = por_nombre.get(fila.get("pais") or ""), "nombre"
    if not iso3 or iso3 in NO_PINTAR:
        return None, None
    return iso3, origen


def iso3_con_niveles_distintos(filas: list[dict[str, Any]]) -> dict[str, list[int]]:
    """ISO3 al que llegan dos o más avisos con niveles distintos -> esos niveles, ordenados.

    build.py se queda con el último sin avisar; aquí solo se detecta para reportarlo.
    """
    niveles: dict[str, set[int]] = {}
    for f in filas:
        if f.get("iso3"):
            niveles.setdefault(f["iso3"], set()).add(f["nivel"])
    return {iso3: sorted(n) for iso3, n in sorted(niveles.items()) if len(n) > 1}


def desde_api() -> list[dict[str, Any]]:
    r = SESION.get(API, headers=UA, timeout=30)
    r.raise_for_status()
    datos = r.json()
    filas = datos if isinstance(datos, list) else datos.get("value", datos.get("data", []))
    salida = []
    for it in filas:
        titulo = it.get("Title") or it.get("title") or ""
        pais, nivel = nivel_desde_titulo(titulo)
        if not nivel:
            continue
        salida.append(
            {
                "pais": pais,
                "nivel": nivel,
                "fecha": it.get("PubDate") or it.get("pubDate") or "",
                "url": it.get("Link") or it.get("link") or "",
            }
        )
    return salida


def desde_rss() -> list[dict[str, Any]]:
    import xml.etree.ElementTree as ET

    r = SESION.get(RSS, headers=UA, timeout=30)
    r.raise_for_status()
    raiz = ET.fromstring(r.content)
    salida = []
    for item in raiz.iter("item"):
        titulo = (item.findtext("title") or "").strip()
        pais, nivel = nivel_desde_titulo(titulo)
        if not nivel:
            continue
        salida.append(
            {
                "pais": pais,
                "nivel": nivel,
                "fecha": (item.findtext("pubDate") or "").strip(),
                "url": (item.findtext("link") or "").strip(),
            }
        )
    return salida


def main() -> None:
    try:
        filas = desde_api()
        fuente = "cadataapi"
        if len(filas) < 100:
            raise ValueError(f"la API devolvió solo {len(filas)} registros")
    except Exception as e:  # noqa: BLE001
        print(f"[aviso] API no disponible ({e}); usando el RSS", file=sys.stderr)
        filas = desde_rss()
        fuente = "rss"

    if len(filas) < 100:
        sys.exit(
            f"[error] solo se obtuvieron {len(filas)} alertas; se esperaban 200+. Se aborta "
            f"para no sobrescribir datos buenos con datos incompletos."
        )

    # ISO3 para poder pintar el mapa: código de la URL o, si no, nombre en inglés -> ISO3
    iso = yaml.safe_load(MAPA_ISO.read_text(encoding="utf-8")) if MAPA_ISO.exists() else {}
    sin_iso = []
    for f in filas:
        f["iso3"], f["iso3_origen"] = resolver_iso3(f, iso)
        if not f["iso3"]:
            sin_iso.append(f["pais"])
    for iso3, niveles in iso3_con_niveles_distintos(filas).items():
        print(f"[aviso] varios avisos resuelven a {iso3} con niveles {niveles}", file=sys.stderr)

    doc = {
        "actualizado": ahora(),
        "fuente": fuente,
        "total": len(filas),
        "sin_iso": sorted(set(sin_iso)),
        "alertas": sorted(filas, key=lambda x: x["pais"]),
    }
    guardar_json(SALIDA, doc)
    print(f"OK · {len(filas)} alertas desde {fuente} · {len(set(sin_iso))} países sin ISO3")


if __name__ == "__main__":
    main()
