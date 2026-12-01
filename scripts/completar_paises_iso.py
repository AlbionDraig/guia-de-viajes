"""
Completa data/paises_iso.yml con los países que el feed real del Departamento
de Estado ya trae (ver data/generado/alertas.json -> sin_iso) pero que todavía
no tienen mapeo a ISO3. Antes de este script, el mapa solo cubría 79 de los
213 países del feed; el resto nunca llegaba a datos.json porque fetch_alertas.py
no podía resolver su ISO3 (ver build.py:resolver_ciudad y el nuevo campo
niveles_pais).

No se ejecuta como parte del pipeline diario. Se corre cuando `sin_iso` crece
(por ejemplo si el feed agrega un país nuevo) y el resultado se revisa antes de
dejarlo — mismo espíritu que migrar_catalogo.py.

Uso: python scripts/completar_paises_iso.py
"""

import json
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
ALERTAS = RAIZ / "data" / "generado" / "alertas.json"
MAPA = RAIZ / "data" / "paises_iso.yml"

HOY = "2026-10-03"

CABECERA = f"""# Nombre del país como lo escribe el Departamento de Estado -> ISO3.
# Se completa iterando: fetch_alertas.py reporta los que le faltan en el campo sin_iso.
# Verificado contra una descarga real de la RSS el 2026-08-09 (214 países, 79 resueltos).
# Completado contra scripts/completar_paises_iso.py el {HOY} (ISO 3166-1 alpha-3 estándar,
# 124 países más). Los pendientes en EXCLUIDOS de ese script no están aquí a propósito.
"""

# Nombres de sin_iso resueltos contra ISO 3166-1 alpha-3 estándar.
RESOLUCION = {
    "Afghanistan": "AFG",
    "Algeria": "DZA",
    "Andorra": "AND",
    "Angola": "AGO",
    "Anguilla": "AIA",
    "Armenia": "ARM",
    "Azerbaijan": "AZE",
    "Bahrain": "BHR",
    "Bangladesh": "BGD",
    "Belarus": "BLR",
    "Belgium": "BEL",
    "Belize": "BLZ",
    "Benin": "BEN",
    "Bermuda": "BMU",
    "Bhutan": "BTN",
    "Bosnia and Herzegovina": "BIH",
    "Botswana": "BWA",
    "British Virgin Islands": "VGB",
    "Brunei": "BRN",
    "Burkina Faso": "BFA",
    "Burma": "MMR",
    "Burundi": "BDI",
    "Cabo Verde": "CPV",
    "Cambodia": "KHM",
    "Cameroon": "CMR",
    "Cayman Islands": "CYM",
    "Central African Republic": "CAF",
    "Chad": "TCD",
    "Comoros": "COM",
    "Cote d Ivoire": "CIV",
    "Cyprus": "CYP",
    "Democratic Republic of the Congo": "COD",
    "Djibouti": "DJI",
    "Dominica": "DMA",
    "Equatorial Guinea": "GNQ",
    "Eritrea": "ERI",
    "Eswatini": "SWZ",
    "Ethiopia": "ETH",
    "Federated States of Micronesia": "FSM",
    "Finland": "FIN",
    "French Guiana": "GUF",
    "French Polynesia": "PYF",
    "Gabon": "GAB",
    "Ghana": "GHA",
    "Greenland": "GRL",
    "Grenada": "GRD",
    "Guinea": "GIN",
    "Guinea-Bissau": "GNB",
    "Guyana": "GUY",
    "Haiti": "HTI",
    "Hong Kong": "HKG",
    "Iran": "IRN",
    "Iraq": "IRQ",
    "Jordan": "JOR",
    "Kazakhstan": "KAZ",
    "Kenya": "KEN",
    "Kingdom of Denmark": "DNK",
    "Kiribati": "KIR",
    "Kuwait": "KWT",
    "Laos": "LAO",
    "Lebanon": "LBN",
    "Lesotho": "LSO",
    "Liberia": "LBR",
    "Libya": "LBY",
    "Liechtenstein": "LIE",
    "Luxembourg": "LUX",
    "Macau": "MAC",
    "Madagascar": "MDG",
    "Malawi": "MWI",
    "Marshall Islands": "MHL",
    "Mauritania": "MRT",
    "Mauritius": "MUS",
    "Moldova": "MDA",
    "Montserrat": "MSR",
    "Mozambique": "MOZ",
    "Namibia": "NAM",
    "Nauru": "NRU",
    "Nepal": "NPL",
    "New Caledonia": "NCL",
    "Nicaragua": "NIC",
    "Niger": "NER",
    "Nigeria": "NGA",
    "North Korea": "PRK",
    "Oman": "OMN",
    "Pakistan": "PAK",
    "Palau": "PLW",
    "Papua New Guinea": "PNG",
    "Qatar": "QAT",
    "Republic of the Congo": "COG",
    "Russia": "RUS",
    "Rwanda": "RWA",
    "Saint Kitts and Nevis": "KNA",
    "Saint Vincent and the Grenadines": "VCT",
    "Samoa": "WSM",
    "Sao Tome and Principe": "STP",
    "Saudi Arabia": "SAU",
    "Sierra Leone": "SLE",
    "Slovakia": "SVK",
    "Solomon Islands": "SLB",
    "Somalia": "SOM",
    "South Sudan": "SSD",
    "Sudan": "SDN",
    "Suriname": "SUR",
    "Sweden": "SWE",
    "Syria": "SYR",
    "Tajikistan": "TJK",
    "The Bahamas": "BHS",
    "The Gambia": "GMB",
    "The Kyrgyz Republic": "KGZ",
    "Timor-Leste": "TLS",
    "Togo": "TGO",
    "Tonga": "TON",
    "Trinidad and Tobago": "TTO",
    "Tunisia": "TUN",
    "Turkmenistan": "TKM",
    "Turks and Caicos Islands": "TCA",
    "Tuvalu": "TUV",
    "Uganda": "UGA",
    "Ukraine": "UKR",
    "Vanuatu": "VUT",
    "Venezuela": "VEN",
    "Yemen": "YEM",
    "Zambia": "ZMB",
    "Zimbabwe": "ZWE",
    # Agregados tras correr contra el feed en vivo el 2026-10-03 (217 alertas,
    # algunos títulos nuevos desde el snapshot de 2026-08-13 usado arriba).
    "Mali": "MLI",
    "Israel": "ISR",
    "Guadeloupe": "GLP",
    "Saint Barthelemy": "BLM",
}

# Deliberadamente sin ISO3 — no son un país mapeable 1:1, no al revés.
# Estas exclusiones aplican a la resolución POR NOMBRE (paises_iso.yml). Desde 2026-11,
# fetch_alertas.py toma primero el ISO3 de la URL del aviso (destination.<iso3>.html), así
# que algunas entradas ya no deciden nada:
#   - Bonaire llega por URL como BES y ya no colisiona: el feed usa el código propio 'xqx'
#     para Saba y Sint Eustatius, que no pasa como ISO3.
#   - Antártida llega por URL como ATA; se excluye en fetch_alertas.NO_PINTAR, que aplica
#     venga el código de la URL o del nombre.
EXCLUIDOS = {
    "Antarctica": "no es un país con viajeros/ciudades reales; se deja gris en el mapa "
    "(la exclusión efectiva está en fetch_alertas.NO_PINTAR)",
    "Bonaire": "comparte el ISO3 'BES' con Saba y Sint Eustatius en el estándar, pero el "
    "feed les da niveles independientes — mapear cualquiera de los tres a BES "
    "pisaría el nivel de los otros dos en el diccionario de build.py (hoy Bonaire "
    "resuelve por URL a BES sin colisión: Saba y Sint Eustatius usa 'xqx')",
    "Saba": "ver Bonaire",
    "Sint Eustatius": "ver Bonaire",
    "French West Indies": "agregado de varios territorios franceses (Guadalupe, Martinica, "
    "San Martín...), sin un ISO3 único al que mapear",
    "Kosovo": "estatus en disputa, sin código ISO 3166-1 oficial acordado",
    "Mainland China, Hong Kong & Macau - See Summaries": "título agregado del boletín para "
    "China continental; Hong Kong y Macau ya tienen su propia entrada separada en el "
    "feed (sí mapeadas), pero China continental sola no tiene un título propio que "
    "parsear sin leer el cuerpo del boletín",
    "Saba and Sint Eustatius": "el feed fusionó estos dos títulos en uno (2026-10); mismo "
    "problema de ISO3 compartido que Bonaire",
    "Gaza": "comparte el ISO3 'PSE' (Territorios Palestinos) con West Bank, y el feed les da "
    "niveles independientes — mismo problema de colisión que Bonaire/Saba",
    "West Bank": "ver Gaza",
}


def main():
    if not ALERTAS.exists():
        raise SystemExit(f"falta {ALERTAS}; corre fetch_alertas.py primero")

    doc = json.loads(ALERTAS.read_text(encoding="utf-8"))
    sin_iso = doc.get("sin_iso", [])

    existentes = yaml.safe_load(MAPA.read_text(encoding="utf-8")) or {} if MAPA.exists() else {}

    nuevos = {n: RESOLUCION[n] for n in sin_iso if n in RESOLUCION}
    excluidos_presentes = [n for n in sin_iso if n in EXCLUIDOS]
    sin_resolver = [n for n in sin_iso if n not in RESOLUCION and n not in EXCLUIDOS]

    fusion = {**existentes, **nuevos}

    MAPA.write_text(
        CABECERA + "\n" + yaml.dump(fusion, allow_unicode=True, sort_keys=True, width=100),
        encoding="utf-8",
    )

    print(f"OK · {len(existentes)} ya existían · {len(nuevos)} agregados · {len(fusion)} en total")
    if excluidos_presentes:
        print(f"\n--- excluidos a propósito ({len(excluidos_presentes)}), ver EXCLUIDOS ---")
        for n in excluidos_presentes:
            print(f" - {n}: {EXCLUIDOS[n]}")
    if sin_resolver:
        print(f"\n--- sin resolver, el feed trajo nombres nuevos ({len(sin_resolver)}) ---")
        for n in sin_resolver:
            print(f" - {n}")


if __name__ == "__main__":
    main()
