import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import vigilar_datos_vencidos as vdv  # noqa: E402

HOY = date(2026, 11, 28)


def _yaml(tmp_path: Path, contenido: str, nombre: str = "costos.yml") -> Path:
    ruta = tmp_path / nombre
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


def test_fecha_como_date_vigente_no_se_reporta(tmp_path: Path) -> None:
    ruta = _yaml(tmp_path, "bogota:\n  verificado: 2026-10-01\n")
    assert vdv.filas_vencidas(ruta, HOY) == []


def test_fecha_como_texto_iso_se_interpreta(tmp_path: Path) -> None:
    # Entre comillas: YAML la entrega como str. Antes reventaba con TypeError.
    ruta = _yaml(tmp_path, 'vigente:\n  verificado: "2026-10-01"\nvieja:\n  verificado: "2025-01-15"\n')
    assert vdv.filas_vencidas(ruta, HOY) == [vdv.Vencida("vieja", date(2025, 1, 15))]


def test_vencida_vs_vigente_en_el_limite(tmp_path: Path) -> None:
    justo = HOY - timedelta(days=vdv.DIAS_LIMITE)
    pasada = HOY - timedelta(days=vdv.DIAS_LIMITE + 1)
    ruta = _yaml(tmp_path, f"justo:\n  verificado: {justo}\npasada:\n  verificado: {pasada}\n")
    assert vdv.filas_vencidas(ruta, HOY) == [vdv.Vencida("pasada", pasada)]


def test_texto_invalido_se_reporta_sin_reventar(tmp_path: Path) -> None:
    ruta = _yaml(tmp_path, 'lima:\n  verificado: "ayer"\n')
    assert vdv.filas_vencidas(ruta, HOY) == [vdv.Vencida("lima", None, "ayer")]
    assert "ilegible" in vdv.describir(vdv.Vencida("lima", None, "ayer"))


def test_sin_fecha_se_reporta(tmp_path: Path) -> None:
    ruta = _yaml(tmp_path, "quito:\n  precio: 10\n")
    vencidas = vdv.filas_vencidas(ruta, HOY)
    assert vencidas == [vdv.Vencida("quito", None)]
    assert vdv.describir(vencidas[0]) == "sin fecha de verificación"


def test_sin_fecha_va_primero_y_luego_por_antiguedad(tmp_path: Path) -> None:
    ruta = _yaml(
        tmp_path,
        "b:\n  verificado: 2025-03-01\nsin:\n  precio: 1\na:\n  verificado: 2024-01-01\n",
    )
    assert [v.clave for v in vdv.filas_vencidas(ruta, HOY)] == ["sin", "a", "b"]


def test_como_fecha_tipos() -> None:
    from datetime import datetime

    assert vdv.como_fecha(date(2026, 1, 2)) == date(2026, 1, 2)
    assert vdv.como_fecha(datetime(2026, 1, 2, 3, 4)) == date(2026, 1, 2)
    assert vdv.como_fecha(" 2026-01-02 ") == date(2026, 1, 2)
    assert vdv.como_fecha("2026-13-40") is None
    assert vdv.como_fecha(20260102) is None
    assert vdv.como_fecha(None) is None


def _catalogo(tmp_path: Path, costos: str, entradas: str) -> None:
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "costos.yml").write_text(costos, encoding="utf-8")
    (tmp_path / "data" / "entradas.yml").write_text(entradas, encoding="utf-8")


def test_main_no_imprime_nada_sin_vencidas(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    reciente = date.today().isoformat()
    _catalogo(tmp_path, f"a:\n  verificado: {reciente}\n", f'b:\n  verificado: "{reciente}"\n')
    monkeypatch.setattr(vdv, "RAIZ", tmp_path)
    vdv.main()
    assert capsys.readouterr().out == ""


def test_main_reporta_por_archivo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    reciente = date.today().isoformat()
    _catalogo(tmp_path, f"a:\n  verificado: {reciente}\n", 'b:\n  verificado: "nope"\n')
    monkeypatch.setattr(vdv, "RAIZ", tmp_path)
    vdv.main()
    salida = capsys.readouterr().out
    assert "data/costos.yml" not in salida
    assert "### data/entradas.yml" in salida
    assert "- **b**: fecha de verificación ilegible ('nope')" in salida
