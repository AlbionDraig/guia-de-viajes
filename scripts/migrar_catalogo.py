"""
Migración de un solo uso: mueve el catálogo hardcodeado en web/index.html
(arreglos RAW y P) hacia el pipeline real (data/ciudades.yml, costos.yml,
entradas.yml, paises_iso.yml), para que TODO pase por build.py y por la
automatización de alertas/TRM/vuelos en vez de vivir aislado en el HTML.

No se ejecuta como parte del pipeline diario. Se corre una vez, se revisan
los archivos generados, y se puede borrar después (o dejar como referencia
de cómo se hizo la migración).

Uso: python scripts/migrar_catalogo.py
"""

import json
import re
import unicodedata
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
HTML = RAIZ / "web" / "index.html"

# --- Español (como está en el HTML/P) -> inglés EXACTO como lo escribe el
# feed del Departamento de Estado -> ISO3. Verificado contra una descarga
# real de data/generado/alertas.json (214 países, fuente RSS) el 2026-08-09.
PAIS_INGLES_ISO3 = {
    "Albania": ("Albania", "ALB"),
    "Alemania": ("Germany", "DEU"),
    "Antigua y Barbuda": ("Antigua and Barbuda", "ATG"),
    "Argentina": ("Argentina", "ARG"),
    "Aruba": ("Aruba", "ABW"),
    "Australia": ("Australia", "AUS"),
    "Austria": ("Austria", "AUT"),
    "Barbados": ("Barbados", "BRB"),
    "Bolivia": ("Bolivia", "BOL"),
    "Brasil": ("Brazil", "BRA"),
    "Bulgaria": ("Bulgaria", "BGR"),
    "Canadá": ("Canada", "CAN"),
    "Chequia": ("Czechia", "CZE"),
    "Chile": ("Chile", "CHL"),
    "Colombia": ("Colombia", "COL"),
    "Corea del Sur": ("South Korea", "KOR"),
    "Costa Rica": ("Costa Rica", "CRI"),
    "Croacia": ("Croatia", "HRV"),
    "Cuba": ("Cuba", "CUB"),
    "Curazao": ("Curaçao", "CUW"),
    "E.A.U.": ("United Arab Emirates", "ARE"),
    "Ecuador": ("Ecuador", "ECU"),
    "Egipto": ("Egypt", "EGY"),
    "El Salvador": ("El Salvador", "SLV"),
    "Eslovenia": ("Slovenia", "SVN"),
    "España": ("Spain", "ESP"),
    "Estados Unidos": (None, "USA"),  # el Depto. de Estado no se autocalifica
    "Estonia": ("Estonia", "EST"),
    "Filipinas": ("Philippines", "PHL"),
    "Fiyi": ("Fiji", "FJI"),
    "Francia": ("France", "FRA"),
    "Georgia": ("Georgia", "GEO"),
    "Grecia": ("Greece", "GRC"),
    "Guatemala": ("Guatemala", "GTM"),
    "Honduras": ("Honduras", "HND"),
    "Hungría": ("Hungary", "HUN"),
    "India": ("India", "IND"),
    "Indonesia": ("Indonesia", "IDN"),
    "Irlanda": ("Ireland", "IRL"),
    "Islandia": ("Iceland", "ISL"),
    "Italia": ("Italy", "ITA"),
    "Jamaica": ("Jamaica", "JAM"),
    "Japón": ("Japan", "JPN"),
    "Letonia": ("Latvia", "LVA"),
    "Lituania": ("Lithuania", "LTU"),
    "Macedonia del Norte": ("North Macedonia", "MKD"),
    "Malasia": ("Malaysia", "MYS"),
    "Maldivas": ("Maldives", "MDV"),
    "Malta": ("Malta", "MLT"),
    "Marruecos": ("Morocco", "MAR"),
    "México": ("Mexico Travel Advisory", "MEX"),
    "Mongolia": ("Mongolia", "MNG"),
    "Montenegro": ("Montenegro", "MNE"),
    "Noruega": ("Norway", "NOR"),
    "Nueva Zelanda": ("New Zealand", "NZL"),
    "Panamá": ("Panama", "PAN"),
    "Paraguay": ("Paraguay", "PRY"),
    "Países Bajos": ("Netherlands", "NLD"),
    "Perú": ("Peru", "PER"),
    "Polonia": ("Poland", "POL"),
    "Portugal": ("Portugal", "PRT"),
    "Reino Unido": ("United Kingdom", "GBR"),
    "Rep. Dominicana": ("Dominican Republic", "DOM"),
    "Rumania": ("Romania", "ROU"),
    "Santa Lucía": ("Saint Lucia", "LCA"),
    "Senegal": ("Senegal", "SEN"),
    "Serbia": ("Serbia", "SRB"),
    "Seychelles": ("Seychelles", "SYC"),
    "Singapur": ("Singapore", "SGP"),
    "Sint Maarten": ("Sint Maarten", "SXM"),
    "Sri Lanka": ("Sri Lanka", "LKA"),
    "Sudáfrica": ("South Africa", "ZAF"),
    "Suiza": ("Switzerland", "CHE"),
    "Tailandia": ("Thailand", "THA"),
    "Taiwán": ("Taiwan", "TWN"),
    "Tanzania": ("Tanzania", "TZA"),
    "Turquía": ("Turkey", "TUR"),
    "Uruguay": ("Uruguay", "URY"),
    "Uzbekistán": ("Uzbekistan", "UZB"),
    "Vietnam": ("Vietnam", "VNM"),
}

# País -> nivel automático verificado en la misma descarga (2026-08-09), para
# detectar divergencias contra el nivel hardcodeado en RAW.
NIVEL_FEED_VERIFICADO = {
    "Ecuador": 2,
    "Thailand": 1,
    "Turkey": 2,
    "United Arab Emirates": 3,
    "Tanzania": 3,
    "Honduras": 3,
    "Guatemala": 3,
    "Indonesia": 2,
    "Philippines": 2,
    "India": 2,
    "Egypt": 2,
    "Peru": 2,
}

# id -> nivel manual, solo para las divergencias reales encontradas al
# comparar RAW contra el feed en vivo (ver migrar_catalogo.md generado).
# México entero va manual porque el feed solo da un valor agregado por país
# ("Mexico Travel Advisory"), inútil para un país con variación por estado.
NOTA_GALAPAGOS = (
    "Nivel propio: Galápagos está a 1.000 km del continente "
    "y no comparte el perfil de riesgo del resto de Ecuador"
)


def slug(nombre: str) -> str:
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower()
    return s


def cargar_raw_p():
    texto = HTML.read_text(encoding="utf-8")
    m_p = re.search(r"const P=(\{.*?\n\});", texto, re.S)
    m_raw = re.search(r"const RAW=(\[.*?\n\]);", texto, re.S)
    if not (m_p and m_raw):
        raise SystemExit("No se encontraron los bloques P/RAW en web/index.html")
    return json.loads(m_p.group(1)), json.loads(m_raw.group(1))


def main():
    P, RAW = cargar_raw_p()

    existentes = yaml.safe_load((RAIZ / "data" / "ciudades.yml").read_text(encoding="utf-8"))
    ids_existentes = {c["id"] for c in existentes}
    claves_existentes = {(c["ciudad"], c["pais"]) for c in existentes}

    ciudades_nuevas, costos_nuevos, avisos = [], {}, []
    ids_usados = set(ids_existentes)

    for fila in RAW:
        ciudad, zona, pais, region, nivel, vuelo, le, pe, lm, pm, lat, lon, nota = fila

        if (ciudad, pais) in claves_existentes:
            continue  # ya está curada a mano en ciudades.yml, no se toca

        base = slug(ciudad)
        cid = base
        i = 2
        while cid in ids_usados:
            cid = f"{base}_{i}"
            i += 1
        ids_usados.add(cid)

        ingles, iso3 = PAIS_INGLES_ISO3.get(pais, (None, None))
        if iso3 is None:
            avisos.append(f"{cid}: país '{pais}' sin mapeo ISO3, revisar a mano")

        entrada = {
            "id": cid,
            "ciudad": ciudad,
            "zona": zona,
            "pais": pais,
            "region": region,
            "lat": lat,
            "lon": lon,
        }
        if iso3:
            entrada["iso3"] = iso3
        if nota:
            entrada["nota"] = nota

        if pais == "México":
            entrada["nivel_manual"] = nivel
        elif pais == "Estados Unidos":
            entrada["nivel_manual"] = nivel
        elif ciudad == "Guayaquil":
            entrada["nivel_manual"] = nivel  # nivel 3 propio; Ecuador nacional es 2
        elif ciudad == "Galápagos":
            entrada["nivel_manual"] = nivel
            entrada["nota"] = (nota + " · " if nota else "") + NOTA_GALAPAGOS
        elif ingles in NIVEL_FEED_VERIFICADO and NIVEL_FEED_VERIFICADO[ingles] != nivel:
            avisos.append(
                f"{cid} ({pais}): RAW traía nivel {nivel}, el feed en vivo da "
                f"{NIVEL_FEED_VERIFICADO[ingles]} para {ingles} — revisar si hace falta nivel_manual"
            )
            entrada["nivel_respaldo"] = nivel
        else:
            entrada["nivel_respaldo"] = nivel

        ciudades_nuevas.append(entrada)
        costos_nuevos[cid] = {
            "vuelo": vuelo,
            "aloj_eco": le,
            "pers_eco": pe,
            "aloj_med": lm,
            "pers_med": pm,
        }

    # --- entradas.yml: mapeo directo del diccionario P (visados) ---
    entradas_nuevas = {}
    for pais, (tipo, texto, estadia, tarifa) in P.items():
        entradas_nuevas[pais] = {"tipo": tipo, "texto": texto, "estadia": estadia, "tarifa": tarifa}

    print(
        f"Ciudades nuevas a agregar: {len(ciudades_nuevas)} (ya curadas, sin tocar: {len(claves_existentes)})"
    )
    print(f"Países en entradas.yml: {len(entradas_nuevas)}")
    if avisos:
        print(f"\n--- avisos ({len(avisos)}) ---")
        for a in avisos:
            print(" -", a)

    (RAIZ / "data" / "_migracion").mkdir(exist_ok=True)
    (RAIZ / "data" / "_migracion" / "ciudades_nuevas.yml").write_text(
        yaml.dump(ciudades_nuevas, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8"
    )
    (RAIZ / "data" / "_migracion" / "costos_nuevos.yml").write_text(
        yaml.dump(costos_nuevos, allow_unicode=True, sort_keys=True, width=100), encoding="utf-8"
    )
    (RAIZ / "data" / "_migracion" / "entradas_nuevas.yml").write_text(
        yaml.dump(entradas_nuevas, allow_unicode=True, sort_keys=True, width=100), encoding="utf-8"
    )
    solo_iso = {ing: iso for ing, iso in PAIS_INGLES_ISO3.values() if ing}
    (RAIZ / "data" / "_migracion" / "paises_iso_nuevos.yml").write_text(
        yaml.dump(solo_iso, allow_unicode=True, sort_keys=True), encoding="utf-8"
    )
    print("\nEscrito en data/_migracion/ para revisión. No se tocó ningún archivo final todavía.")


if __name__ == "__main__":
    main()
