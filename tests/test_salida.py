import json
import os
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import salida  # noqa: E402


def test_guardar_json_escribe_el_documento_sin_dejar_temporales(tmp_path):
    destino = tmp_path / "sub" / "trm.json"
    salida.guardar_json(destino, {"trm": 4100.5, "fuente": "Banco de la República"})
    assert json.loads(destino.read_text(encoding="utf-8")) == {
        "trm": 4100.5,
        "fuente": "Banco de la República",
    }
    assert [p.name for p in destino.parent.iterdir()] == ["trm.json"]


def test_guardar_json_reemplaza_un_archivo_existente(tmp_path):
    destino = tmp_path / "trm.json"
    salida.guardar_json(destino, {"trm": 1.0})
    salida.guardar_json(destino, {"trm": 2.0})
    assert json.loads(destino.read_text(encoding="utf-8")) == {"trm": 2.0}
    assert [p.name for p in tmp_path.iterdir()] == ["trm.json"]


def test_guardar_json_fallido_conserva_el_dato_anterior_y_no_deja_temporales(tmp_path, monkeypatch):
    # Simula que el proceso muere justo antes del renombrado: el temporal ya
    # tiene el contenido nuevo, pero el destino debe seguir con el último
    # dato bueno (no truncado) y el temporal no debe quedar suelto.
    destino = tmp_path / "alertas.json"
    salida.guardar_json(destino, {"alertas": [1, 2, 3]})
    anterior = destino.read_text(encoding="utf-8")

    def replace_que_falla(origen: str, dest: Path) -> None:
        raise OSError("disco lleno")

    monkeypatch.setattr("salida.os.replace", replace_que_falla)
    with pytest.raises(OSError, match="disco lleno"):
        salida.guardar_json(destino, {"alertas": [9]})

    assert destino.read_text(encoding="utf-8") == anterior
    assert [p.name for p in tmp_path.iterdir()] == ["alertas.json"]


def test_guardar_json_fallido_a_mitad_de_escritura_no_crea_el_destino(tmp_path, monkeypatch):
    destino = tmp_path / "trm.json"

    def fsync_que_falla(fd: int) -> None:
        raise OSError("interrumpido")

    monkeypatch.setattr("salida.os.fsync", fsync_que_falla)
    with pytest.raises(OSError, match="interrumpido"):
        salida.guardar_json(destino, {"trm": 4100.5})

    assert list(tmp_path.iterdir()) == []


def test_guardar_json_no_serializable_no_toca_el_disco(tmp_path):
    destino = tmp_path / "trm.json"
    with pytest.raises(TypeError):
        salida.guardar_json(destino, {"trm": object()})
    assert list(tmp_path.iterdir()) == []


def test_ahora_es_iso_con_zona_utc():
    assert salida.ahora().endswith("+00:00")


solo_posix = pytest.mark.skipif(os.name == "nt", reason="los modos POSIX no aplican en Windows")


@pytest.fixture
def umask_022():
    previo = os.umask(0o022)
    yield
    os.umask(previo)


@solo_posix
@pytest.mark.usefixtures("umask_022")
def test_guardar_json_archivo_nuevo_respeta_el_umask(tmp_path):
    # mkstemp crea 0600; en el cron el fetch corre como root en Docker y el
    # paso siguiente como runner, que no podría leerlo ni hacer git add.
    destino = tmp_path / "alertas.json"
    salida.guardar_json(destino, {"alertas": []})
    assert destino.stat().st_mode & 0o777 == 0o644


@solo_posix
@pytest.mark.usefixtures("umask_022")
def test_guardar_json_conserva_el_modo_del_destino(tmp_path):
    destino = tmp_path / "datos.json"
    destino.write_text("{}", encoding="utf-8")
    destino.chmod(0o644)
    salida.guardar_json(destino, {"ciudades": []})
    assert destino.stat().st_mode & 0o777 == 0o644

    destino.chmod(0o664)
    salida.guardar_json(destino, {"ciudades": [1]})
    assert destino.stat().st_mode & 0o777 == 0o664
