"""
Revisa data/costos.yml y data/entradas.yml por filas cuyo `verificado` (ver
scripts/esquema.py) tiene más de MESES_LIMITE meses, y escribe un resumen en
Markdown — mismo rol que vigilar_cambios.py pero para datos manuales
vencidos en vez de cambios de nivel de alerta. No bloquea nada: es un aviso
para revisión humana, no un fallo de CI (los datos siguen siendo válidos,
solo viejos).

Uso: python scripts/vigilar_datos_vencidos.py > vencidos.md
"""

import sys
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
MESES_LIMITE = 6
DIAS_LIMITE = MESES_LIMITE * 30


def filas_vencidas(ruta: Path, hoy: date) -> list[tuple[str, date | None]]:
    crudo = yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}
    vencidas = []
    for clave, fila in crudo.items():
        verificado = fila.get("verificado")
        if verificado is None or (hoy - verificado).days > DIAS_LIMITE:
            vencidas.append((clave, verificado))
    return sorted(vencidas, key=lambda x: (x[1] is not None, x[1] or hoy))


def main() -> None:
    hoy = date.today()
    reportes = {
        "data/costos.yml": filas_vencidas(RAIZ / "data" / "costos.yml", hoy),
        "data/entradas.yml": filas_vencidas(RAIZ / "data" / "entradas.yml", hoy),
    }

    if not any(reportes.values()):
        return  # sin salida = sin issue, igual que vigilar_cambios.py

    print(f"## Datos manuales sin verificar hace más de {MESES_LIMITE} meses\n")
    for archivo, vencidas in reportes.items():
        if not vencidas:
            continue
        print(f"### {archivo}\n")
        for clave, verificado in vencidas:
            cuando = f"verificado {verificado}" if verificado else "sin fecha de verificación"
            print(f"- **{clave}**: {cuando}")
        print()


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as e:
        sys.exit(f"[error] {e}")
