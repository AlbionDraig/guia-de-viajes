"""
Migración de un solo uso: agrega `fuente` y `verificado` (los campos nuevos y
opcionales de CostoCiudad/EntradaPais en esquema.py) a cada fila de
data/costos.yml y data/entradas.yml que todavía no los tenga.

No inventa una cita puntual que no exista: para entradas.yml reutiliza la
misma fuente que ya se muestra en el Footer del sitio ("Cancillería de
Colombia y fuentes consulares"); para costos.yml deja constancia honesta de
que no había fuente puntual registrada antes de esta migración. De aquí en
adelante, cada edición real a una fila debe traer su propia fecha/fuente.

Transforma el texto línea por línea (no yaml.safe_load + yaml.dump) para no
perder los comentarios del encabezado ni el formato "flow style" de una línea
por ciudad/país que ya tienen estos archivos.

No se ejecuta como parte del pipeline diario. Se corre una vez.

Uso: python scripts/migrar_procedencia.py
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HOY = "2026-10-03"

FUENTE_COSTOS = "revisión manual, sin fuente puntual registrada antes de esta fecha"
FUENTE_ENTRADAS = "Cancillería de Colombia y fuentes consulares"

# clave: {campo: valor, ...}  — con o sin espacio de alineación antes de '{'.
PATRON_FILA = re.compile(r"^(?P<clave>[^:\n]+):(?P<espacio>\s*)\{(?P<cuerpo>.+)\}\s*$")


def migrar(ruta: Path, fuente: str) -> int:
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    tocadas = 0
    for i, linea in enumerate(lineas):
        m = PATRON_FILA.match(linea)
        if not m or "fuente:" in m["cuerpo"]:
            continue  # comentario, línea vacía, o ya migrada
        lineas[i] = (
            f"{m['clave']}:{m['espacio']}{{{m['cuerpo']}, "
            f'fuente: "{fuente}", verificado: {HOY}}}'
        )
        tocadas += 1
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return tocadas


def main():
    n_costos = migrar(RAIZ / "data" / "costos.yml", FUENTE_COSTOS)
    n_entradas = migrar(RAIZ / "data" / "entradas.yml", FUENTE_ENTRADAS)
    print(f"OK · costos.yml: {n_costos} filas migradas · entradas.yml: {n_entradas} filas migradas")


if __name__ == "__main__":
    main()
