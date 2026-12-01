import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import vigilar_cambios  # noqa: E402


def _alertas(niveles: dict[str, int]) -> dict[str, Any]:
    return {"alertas": [{"pais": p, "nivel": n} for p, n in niveles.items()]}


def _preparar(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    viejo: dict[str, Any] | None,
    nuevo: dict[str, Any],
) -> None:
    actual = tmp_path / "alertas.json"
    actual.write_text(json.dumps(nuevo), encoding="utf-8")
    monkeypatch.setattr(vigilar_cambios, "ACTUAL", actual)
    monkeypatch.setattr(vigilar_cambios, "version_anterior", lambda: viejo)


def test_subidas_bajadas_y_paises_nuevos(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _preparar(
        tmp_path,
        monkeypatch,
        _alertas({"Perú": 1, "México": 3, "Chile": 2}),
        _alertas({"Perú": 2, "México": 2, "Chile": 2, "Japón": 1}),
    )
    vigilar_cambios.main()
    salida = capsys.readouterr().out
    assert "- **Perú**: nivel 1 → **2**" in salida
    assert "- México: nivel 3 → 2" in salida
    assert "- Japón (nivel 1)" in salida
    assert "Chile" not in salida


def test_sin_cambios_no_imprime_nada(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    doc = _alertas({"Perú": 1})
    _preparar(tmp_path, monkeypatch, doc, doc)
    vigilar_cambios.main()
    assert capsys.readouterr().out == ""


def test_sin_version_anterior(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _preparar(tmp_path, monkeypatch, None, _alertas({"Perú": 1}))
    vigilar_cambios.main()
    assert "Primera ejecución" in capsys.readouterr().out


def test_version_anterior_decodifica_utf8(monkeypatch: pytest.MonkeyPatch) -> None:
    llamadas: list[dict[str, Any]] = []

    def falso_check_output(*args: Any, **kwargs: Any) -> str:
        llamadas.append(kwargs)
        return json.dumps(_alertas({"Perú": 1}))

    monkeypatch.setattr(subprocess, "check_output", falso_check_output)
    assert vigilar_cambios.version_anterior() == _alertas({"Perú": 1})
    assert llamadas[0]["encoding"] == "utf-8"


def test_version_anterior_sin_git_devuelve_none(monkeypatch: pytest.MonkeyPatch) -> None:
    def falla(*args: Any, **kwargs: Any) -> str:
        raise FileNotFoundError("git")

    monkeypatch.setattr(subprocess, "check_output", falla)
    assert vigilar_cambios.version_anterior() is None
