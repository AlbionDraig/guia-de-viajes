import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from fetch_alertas import nivel_desde_titulo  # noqa: E402


def test_titulo_valido_con_guion_simple():
    pais, nivel = nivel_desde_titulo("Mexico - Level 2: Exercise Increased Caution")
    assert pais == "Mexico"
    assert nivel == 2


def test_titulo_valido_con_en_dash():
    pais, nivel = nivel_desde_titulo("France – Level 2: Exercise Increased Caution")
    assert pais == "France"
    assert nivel == 2


def test_titulo_valido_minusculas_en_level():
    pais, nivel = nivel_desde_titulo("Japan - level 1: Exercise Normal Precautions")
    assert pais == "Japan"
    assert nivel == 1


def test_titulo_sin_nivel_devuelve_none():
    pais, nivel = nivel_desde_titulo("Bulletin: Worldwide Caution")
    assert pais is None
    assert nivel is None


def test_titulo_con_espacios_extra():
    pais, nivel = nivel_desde_titulo("  Peru   -   Level 2: Exercise Increased Caution  ")
    assert pais == "Peru"
    assert nivel == 2
