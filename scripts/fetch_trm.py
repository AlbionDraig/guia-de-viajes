"""
TRM oficial (pesos por dólar) desde Datos Abiertos Colombia.
Dataset 32sa-8pi3, publicado por la Superintendencia Financiera.
Salida: data/generado/trm.json
"""

from datetime import UTC, datetime, timedelta
from pathlib import Path

from salida import ahora, guardar_json
from sesion import sesion_con_reintentos

SALIDA = Path(__file__).resolve().parents[1] / "data" / "generado" / "trm.json"
URL = "https://www.datos.gov.co/resource/32sa-8pi3.json"
SESION = sesion_con_reintentos()


def main() -> None:
    desde = (datetime.now(UTC) - timedelta(days=10)).strftime("%Y-%m-%dT00:00:00.000")
    params: dict[str, str | int] = {
        "$where": f"vigenciadesde >= '{desde}'",
        "$order": "vigenciadesde DESC",
        "$limit": 30,
    }
    r = SESION.get(
        URL,
        params=params,
        timeout=30,
    )
    r.raise_for_status()
    filas = r.json()
    if not filas:
        raise SystemExit("[error] el dataset de TRM no devolvió filas")

    hoy = filas[0]
    doc = {
        "actualizado": ahora(),
        "trm": float(hoy["valor"]),
        "vigencia_desde": hoy["vigenciadesde"][:10],
        "vigencia_hasta": hoy.get("vigenciahasta", "")[:10],
        "serie": [{"fecha": f["vigenciadesde"][:10], "valor": float(f["valor"])} for f in filas],
    }
    guardar_json(SALIDA, doc)
    print(f"OK · TRM {doc['trm']:,.2f} vigente desde {doc['vigencia_desde']}")


if __name__ == "__main__":
    main()
