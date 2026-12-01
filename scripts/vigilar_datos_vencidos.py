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
from datetime import date, datetime
from pathlib import Path
from typing import NamedTuple

import yaml

RAIZ = Path(__file__).resolve().parents[1]
MESES_LIMITE = 6
DIAS_LIMITE = MESES_LIMITE * 30


class Vencida(NamedTuple):
    clave: str
    verificado: date | None
    invalido: str | None = None  # valor crudo si `verificado` no era una fecha


def como_fecha(valor: object) -> date | None:
    """`verificado` puede llegar como date (YAML sin comillas), datetime o
    texto ISO (YAML entre comillas; esquema.py lo acepta porque pydantic lo
    convierte). Devuelve None si no hay forma de leerlo como fecha."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str):
        try:
            return date.fromisoformat(valor.strip())
        except ValueError:
            return None
    return None


def filas_vencidas(ruta: Path, hoy: date) -> list[Vencida]:
    crudo = yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}
    vencidas = []
    for clave, fila in crudo.items():
        valor = fila.get("verificado")
        fecha = como_fecha(valor)
        if fecha is None:
            # Sin fecha o ilegible: se reporta como no verificada, sin reventar.
            invalido = None if valor is None else str(valor)
            vencidas.append(Vencida(clave, None, invalido))
        elif (hoy - fecha).days > DIAS_LIMITE:
            vencidas.append(Vencida(clave, fecha))
    return sorted(vencidas, key=lambda v: (v.verificado is not None, v.verificado or hoy))


def describir(v: Vencida) -> str:
    if v.verificado is not None:
        return f"verificado {v.verificado}"
    if v.invalido is not None:
        return f"fecha de verificación ilegible ({v.invalido!r})"
    return "sin fecha de verificación"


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
        for v in vencidas:
            print(f"- **{v.clave}**: {describir(v)}")
        print()


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as e:
        sys.exit(f"[error] {e}")
