"""
Revisa data/costos.yml y data/entradas.yml por filas cuyo `verificado` (ver
scripts/esquema.py) tiene más de MESES_LIMITE meses, y las ciudades de
data/ciudades.yml con `nivel_manual` cuyo `verificado_nivel` falta o venció.
Escribe un resumen en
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


def _vencida(clave: str, valor: object, hoy: date) -> Vencida | None:
    """Vencida si `valor` falta, es ilegible o tiene más de DIAS_LIMITE días."""
    fecha = como_fecha(valor)
    if fecha is None:
        # Sin fecha o ilegible: se reporta como no verificada, sin reventar.
        invalido = None if valor is None else str(valor)
        return Vencida(clave, None, invalido)
    if (hoy - fecha).days > DIAS_LIMITE:
        return Vencida(clave, fecha)
    return None


def _ordenar(vencidas: list[Vencida], hoy: date) -> list[Vencida]:
    return sorted(vencidas, key=lambda v: (v.verificado is not None, v.verificado or hoy))


def filas_vencidas(ruta: Path, hoy: date) -> list[Vencida]:
    crudo = yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}
    candidatas = (_vencida(clave, fila.get("verificado"), hoy) for clave, fila in crudo.items())
    return _ordenar([v for v in candidatas if v is not None], hoy)


def niveles_manuales_vencidos(ruta: Path, hoy: date) -> list[Vencida]:
    """Ciudades de ciudades.yml (una lista, no un dict) con `nivel_manual` cuyo
    `verificado_nivel` falta o venció. Las que no tienen override no se miran."""
    crudo = yaml.safe_load(ruta.read_text(encoding="utf-8")) or []
    candidatas = (
        _vencida(c["id"], c.get("verificado_nivel"), hoy) for c in crudo if c.get("nivel_manual") is not None
    )
    return _ordenar([v for v in candidatas if v is not None], hoy)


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
        "data/ciudades.yml (nivel_manual)": niveles_manuales_vencidos(RAIZ / "data" / "ciudades.yml", hoy),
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
