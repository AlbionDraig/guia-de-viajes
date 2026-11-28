"""
Precios de vuelo desde BOG con la API Self-Service de Amadeus (capa gratuita).

Requiere dos secretos en GitHub: AMADEUS_CLIENT_ID y AMADEUS_CLIENT_SECRET.
Si no están definidos, el script no falla: deja los precios curados a mano intactos.

AVISO (2026-10): Amadeus decomisionó el portal Self-Service (incluido este
entorno de prueba) el 2026-07-17 — las claves existentes ya no autentican
contra ningún endpoint. Esto no es un problema transitorio de credenciales
vencidas; el servicio en sí fue retirado. token() degrada igual que la rama
"sin credenciales" ante cualquier fallo HTTP, así que el pipeline sigue
publicando con los precios curados de data/costos.yml mientras no haya un
reemplazo (candidatos sin explorar todavía: Tripgic, Duffel).

Salida: data/generado/vuelos.json
"""
import os
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml
from salida import ahora, guardar_json
from sesion import sesion_con_reintentos

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "data" / "generado" / "vuelos.json"
CIUDADES = RAIZ / "data" / "ciudades.yml"
BASE = "https://test.api.amadeus.com"   # produccion: https://api.amadeus.com
SESION = sesion_con_reintentos()


def token() -> str | None:
    cid, secret = os.getenv("AMADEUS_CLIENT_ID"), os.getenv("AMADEUS_CLIENT_SECRET")
    if not (cid and secret):
        print("[aviso] sin credenciales de Amadeus; se omite la actualización de vuelos", file=sys.stderr)
        return None
    try:
        r = SESION.post(
            f"{BASE}/v1/security/oauth2/token",
            data={"grant_type": "client_credentials", "client_id": cid, "client_secret": secret},
            timeout=30,
        )
        r.raise_for_status()
        tk: str = r.json()["access_token"]
        return tk
    except Exception as e:                        # noqa: BLE001
        print(f"[aviso] token de Amadeus no disponible ({e}); se omite la actualización de vuelos",
              file=sys.stderr)
        return None


def buscar(tk: str, iata: str, salida: str, regreso: str) -> float | None:
    params: dict[str, str | int] = {
        "originLocationCode": "BOG",
        "destinationLocationCode": iata,
        "departureDate": salida,
        "returnDate": regreso,
        "adults": 1,
        "currencyCode": "USD",
        "max": 5,
        "nonStop": "false",
    }
    r = SESION.get(
        f"{BASE}/v2/shopping/flight-offers",
        headers={"Authorization": f"Bearer {tk}"},
        params=params,
        timeout=40,
    )
    if r.status_code != 200:
        return None
    ofertas = r.json().get("data", [])
    if not ofertas:
        return None
    return min(float(o["price"]["grandTotal"]) for o in ofertas)


def main() -> None:
    tk = token()
    if not tk:
        return
    ciudades = yaml.safe_load(CIUDADES.read_text(encoding="utf-8"))
    # ventana de referencia: salida a 60 días, regreso a 74
    salida = (datetime.now(UTC) + timedelta(days=60)).strftime("%Y-%m-%d")
    regreso = (datetime.now(UTC) + timedelta(days=74)).strftime("%Y-%m-%d")

    precios: dict[str, int] = {}
    fallidos: list[str] = []
    for c in ciudades:
        iata = c.get("iata")
        if not iata:
            continue
        try:
            p = buscar(tk, iata, salida, regreso)
            if p:
                precios[c["id"]] = round(p)
            else:
                fallidos.append(c["id"])
        except Exception as e:                   # noqa: BLE001
            fallidos.append(f"{c['id']}: {e}")
        time.sleep(0.4)                          # respeta el límite de la capa gratuita

    doc = {
        "actualizado": ahora(),
        "ventana": {"salida": salida, "regreso": regreso, "adultos": 1, "moneda": "USD"},
        "precios": precios,
        "sin_resultado": fallidos,
    }
    guardar_json(SALIDA, doc)
    print(f"OK · {len(precios)} rutas con precio · {len(fallidos)} sin resultado")


if __name__ == "__main__":
    main()
