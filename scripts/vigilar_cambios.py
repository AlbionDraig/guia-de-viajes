"""
Compara las alertas nuevas contra las de la ejecución anterior y escribe
un resumen en formato Markdown. El flujo de GitHub Actions lo usa para
abrir un issue solo cuando algo cambió de verdad.

Uso: python scripts/vigilar_cambios.py > cambios.md
"""
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
ACTUAL = RAIZ / "data" / "generado" / "alertas.json"
RUTA = "data/generado/alertas.json"


def version_anterior() -> dict[str, Any] | None:
    try:
        crudo = subprocess.check_output(["git", "show", f"HEAD:{RUTA}"], cwd=RAIZ, text=True)
        doc: dict[str, Any] = json.loads(crudo)
        return doc
    except Exception:                            # noqa: BLE001
        return None


def main() -> None:
    if not ACTUAL.exists():
        sys.exit(0)
    nuevo = json.loads(ACTUAL.read_text(encoding="utf-8"))
    viejo = version_anterior()
    if not viejo:
        print("Primera ejecución: no hay con qué comparar.")
        return

    a = {x["pais"]: x["nivel"] for x in viejo["alertas"]}
    b = {x["pais"]: x["nivel"] for x in nuevo["alertas"]}

    subidas = [(p, a[p], b[p]) for p in b if p in a and b[p] > a[p]]
    bajadas = [(p, a[p], b[p]) for p in b if p in a and b[p] < a[p]]
    nuevos = [p for p in b if p not in a]

    if not (subidas or bajadas or nuevos):
        return                                   # sin salida = sin issue

    print("## Cambios en niveles de alerta\n")
    if subidas:
        print("### Subieron de nivel\n")
        for p, x, y in sorted(subidas):
            print(f"- **{p}**: nivel {x} → **{y}**")
        print()
    if bajadas:
        print("### Bajaron de nivel\n")
        for p, x, y in sorted(bajadas):
            print(f"- {p}: nivel {x} → {y}")
        print()
    if nuevos:
        print("### Países nuevos en el feed\n")
        for p in sorted(nuevos):
            print(f"- {p} (nivel {b[p]})")


if __name__ == "__main__":
    main()
