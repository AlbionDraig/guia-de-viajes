"""
Auditoría de la base de datos del proyecto: qué tan respaldado, oficial y fresco
está cada dominio de datos. Solo lee archivos; no llama a ninguna API.

Uso:
    python .claude/skills/auditar-datos/auditar.py              # working tree
    python .claude/skills/auditar-datos/auditar.py --ref HEAD   # versión commiteada
    python .claude/skills/auditar-datos/auditar.py --hoy 2026-11-28

Salida: Markdown en stdout. Es la fuente de las cifras de docs/datos/diagnostico.md.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml

RAIZ = Path(__file__).resolve().parents[3]

# Fecha que scripts/migrar_procedencia.py estampó en todas las filas: no es una
# verificación real, es la fecha de la migración.
FECHA_MIGRACION = date(2026, 10, 3)
TEXTO_SIN_FUENTE = "sin fuente puntual"
TEXTO_GENERICO = "Cancillería de Colombia y fuentes consulares"

# Heurística de "fuente oficial": dominios de gobierno, tratados o una mención
# explícita de portal/tarifa oficial. "oficial" suelto no cuenta (p. ej. "ADR
# oficial de la mesa de turismo" en un blog); "no oficial" nunca cuenta.
OFICIAL = re.compile(
    r"\.gov\b|\.govt\.|\.gob\.|\.go\.[a-z]{2}\b|gov\.uk|canada\.ca|europa\.eu|canciller[ií]a|"
    r"\b(portal|tarifas?|tabla) oficial|\bacuerdos?\b",
    re.IGNORECASE,
)
# Siglas sensibles a mayúsculas: con IGNORECASE, "CAN" encajaría con "can" en inglés.
OFICIAL_SIGLAS = re.compile(r"\bIRCC\b|\bMercosur\b|\bCAN\b")
NO_OFICIAL = re.compile(r"\bno oficial\b", re.IGNORECASE)


def es_oficial(fuente: str) -> bool:
    if NO_OFICIAL.search(fuente):
        return False
    return bool(OFICIAL.search(fuente) or OFICIAL_SIGLAS.search(fuente))


def slug_aviso(url: str) -> str:
    """'.../macau-travel-advisory1.html' -> 'macau'."""
    base = url.rstrip("/").rsplit("/", 1)[-1].lower()
    return re.split(r"-(travel-)?advisory", base)[0].replace("-", "")


LIMITE_DIAS_MANUAL = 180
LIMITE_HORAS_AUTO = 36


def leer(ruta: str, ref: str | None) -> str | None:
    if ref:
        try:
            return subprocess.check_output(
                ["git", "show", f"{ref}:{ruta}"],
                cwd=RAIZ,
                text=True,
                encoding="utf-8",
                stderr=subprocess.DEVNULL,
            )
        except subprocess.CalledProcessError:
            return None
    p = RAIZ / ruta
    return p.read_text(encoding="utf-8") if p.exists() else None


def yml(ruta: str, ref: str | None) -> Any:
    texto = leer(ruta, ref)
    return yaml.safe_load(texto) if texto else None


def js(ruta: str, ref: str | None) -> Any:
    texto = leer(ruta, ref)
    return json.loads(texto) if texto else None


def pct(n: int, total: int) -> str:
    return f"{n}/{total} ({(100 * n / total):.0f} %)" if total else "0/0"


def edad_dias(iso: str | None, hoy: date) -> str:
    if not iso:
        return "sin fecha"
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00")).date()
    except ValueError:
        return f"fecha ilegible ({iso})"
    return f"{(hoy - d).days} días ({d.isoformat()})"


def clasificar_fuentes(filas: dict[str, Any], hoy: date) -> dict[str, int]:
    total = len(filas)
    sin_fuente = genericas = oficiales = estampadas = 0
    fechas: Counter[str] = Counter()
    vencidas = 0
    for fila in filas.values():
        fuente = (fila.get("fuente") or "").strip()
        verificado = fila.get("verificado")
        fechas[str(verificado)] += 1
        sin_respaldo = not fuente or TEXTO_SIN_FUENTE in fuente or TEXTO_GENERICO in fuente
        if not fuente or TEXTO_SIN_FUENTE in fuente:
            sin_fuente += 1
        elif TEXTO_GENERICO in fuente:
            genericas += 1
        elif es_oficial(fuente):
            oficiales += 1
        # Fecha que dice "verificado" en una fila que no tiene fuente: la puso la
        # migración, nadie verificó nada. El vigilante de vencidos la cree fresca.
        if sin_respaldo and verificado == FECHA_MIGRACION:
            estampadas += 1
        if verificado is None or (hoy - verificado).days > LIMITE_DIAS_MANUAL:
            vencidas += 1
    terceros = total - sin_fuente - genericas - oficiales
    return {
        "total": total,
        "sin_fuente": sin_fuente,
        "genericas": genericas,
        "oficiales": oficiales,
        "terceros": terceros,
        "estampadas": estampadas,
        "vencidas": vencidas,
        "fechas_distintas": len(fechas),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", help="ref de git a auditar (por defecto, el working tree)")
    ap.add_argument("--hoy", help="fecha de referencia AAAA-MM-DD (por defecto, hoy)")
    args = ap.parse_args()
    hoy = date.fromisoformat(args.hoy) if args.hoy else date.today()
    ref = args.ref

    ciudades = yml("data/ciudades.yml", ref) or []
    costos = yml("data/costos.yml", ref) or {}
    entradas = yml("data/entradas.yml", ref) or {}
    paises_iso = yml("data/paises_iso.yml", ref) or {}
    alertas = js("data/generado/alertas.json", ref) or {}
    trm = js("data/generado/trm.json", ref) or {}
    datos = js("web/public/datos.json", ref) or {}

    n = len(ciudades)
    paises = {c["pais"] for c in ciudades}
    con_iata = sum(1 for c in ciudades if c.get("iata"))
    manuales = [c for c in ciudades if c.get("nivel_manual") is not None]
    manuales_con_fuente = sum(1 for c in manuales if c.get("fuente_nivel") or c.get("fuente"))
    manuales_con_fecha = sum(1 for c in manuales if c.get("verificado_nivel"))

    cc = clasificar_fuentes(costos, hoy)
    ce = clasificar_fuentes(entradas, hoy)

    lista_alertas = alertas.get("alertas", [])
    nombres_distintos = len({a["pais"] for a in lista_alertas})
    sin_iso = alertas.get("sin_iso", [])
    sin_iso_ya_mapeados = [p for p in sin_iso if p in paises_iso]

    # Se evalúa cada aviso sin ISO3 por separado, no agrupado por nombre: un título
    # agregado ("Mainland China, Hong Kong & Macau - See Summaries") trae varios
    # avisos, y alguno puede corresponder a un territorio que ya se pinta por su
    # propia entrada (se reconoce por el slug de la URL, p. ej. "macau").
    pintados = set(datos.get("niveles_pais", {}))
    slug_a_iso = {re.sub(r"[^a-z]", "", k.lower()): v for k, v in paises_iso.items()}
    sin_pintar_altos = []
    for a in lista_alertas:
        if a.get("iso3") or a["nivel"] < 3:
            continue
        iso_por_slug = slug_a_iso.get(slug_aviso(a.get("url", "")))
        if iso_por_slug in pintados:
            continue  # ya se pinta por otra entrada del feed
        sin_pintar_altos.append(f"{a['pais']} ({a['nivel']})")
    fecha_vacia = sum(1 for a in lista_alertas if not a.get("fecha"))

    origen_nivel = Counter(c.get("nivel_origen") for c in datos.get("ciudades", []))
    origen_vuelo = Counter(c.get("vuelo_origen") for c in datos.get("ciudades", []))

    out = sys.stdout
    titulo = f"`{ref}`" if ref else "working tree"
    print(f"# Auditoría de datos · {titulo} · referencia {hoy.isoformat()}\n", file=out)

    print("## Catálogo\n", file=out)
    print(f"- Ciudades: **{n}** en **{len(paises)}** países", file=out)
    print(f"- Con código IATA: {pct(con_iata, n)}", file=out)
    print(
        f"- Con `nivel_manual` (override subnacional): {len(manuales)}; "
        f"con fuente registrada: {pct(manuales_con_fuente, len(manuales))}; "
        f"con fecha (`verificado_nivel`): {pct(manuales_con_fecha, len(manuales))}",
        file=out,
    )
    print(f"- Mapeo nombre→ISO3 (`paises_iso.yml`): {len(paises_iso)} entradas\n", file=out)

    print("## Procedencia de datos manuales\n", file=out)
    print(
        "| Archivo | Filas | Sin fuente | Fuente genérica | Oficial | Terceros (blogs/prensa) "
        f"| Fecha `verificado` sin respaldo | Vencidas (> {LIMITE_DIAS_MANUAL} d) |",
        file=out,
    )
    print("|---|---|---|---|---|---|---|---|", file=out)
    for nombre, c in (("costos.yml", cc), ("entradas.yml", ce)):
        t = c["total"]
        print(
            f"| {nombre} | {t} | {pct(c['sin_fuente'], t)} | {pct(c['genericas'], t)} | "
            f"{pct(c['oficiales'], t)} | {pct(c['terceros'], t)} | {pct(c['estampadas'], t)} | "
            f"{pct(c['vencidas'], t)} |",
            file=out,
        )
    print(
        '\n> "Oficial" es una heurística por texto de la fuente (dominios de gobierno, '
        "acuerdos). Revisar a mano antes de citar la cifra.",
        file=out,
    )
    print(
        f'> "Fecha sin respaldo": fila sin fuente (o con la genérica) cuyo `verificado` es '
        f"{FECHA_MIGRACION}, la fecha que estampó `scripts/migrar_procedencia.py`.\n",
        file=out,
    )

    print("## Frescura de datos automáticos\n", file=out)
    print(
        f"- Alertas (`{alertas.get('fuente', '?')}`, {alertas.get('total', 0)} avisos, "
        f"{nombres_distintos} nombres distintos): "
        f"{edad_dias(alertas.get('actualizado'), hoy)} — límite {LIMITE_HORAS_AUTO} h",
        file=out,
    )
    print(f"- Alertas sin fecha de publicación: {pct(fecha_vacia, alertas.get('total', 0))}", file=out)
    print(
        f"- TRM {trm.get('trm', '?')} vigente desde {trm.get('vigencia_desde', '?')}: "
        f"descargada hace {edad_dias(trm.get('actualizado'), hoy)}",
        file=out,
    )
    print(f"- `datos.json` generado hace {edad_dias(datos.get('generado'), hoy)}\n", file=out)

    print("## Cobertura del mapa\n", file=out)
    print(f"- Países del feed sin ISO3 (`sin_iso`): **{len(sin_iso)}**", file=out)
    print(
        f"  - Ya mapeados en `paises_iso.yml` (se arreglan volviendo a correr "
        f"`fetch_alertas.py`): {', '.join(sin_iso_ya_mapeados) or 'ninguno'}",
        file=out,
    )
    print(
        f"  - Avisos de nivel ≥ 3 que el mapa base no pinta: **{len(sin_pintar_altos)}** — "
        f"{', '.join(sin_pintar_altos) or 'ninguno'}",
        file=out,
    )
    print(f"- `niveles_pais` en `datos.json`: {len(datos.get('niveles_pais', {}))} países\n", file=out)

    print("## Origen efectivo en `datos.json`\n", file=out)
    print(f"- Nivel: {dict(origen_nivel)}", file=out)
    print(f"- Vuelo: {dict(origen_vuelo)}", file=out)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
