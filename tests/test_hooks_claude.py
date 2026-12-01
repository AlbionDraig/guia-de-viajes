"""Tests de la capa de IA en .claude/: los hooks (que son barreras de calidad, no
sugerencias) y la heurística de la auditoría de datos. Los hooks se ejecutan
como los ejecuta Claude Code: un proceso con el JSON del evento por stdin.
"""

import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parents[1]
HOOKS = RAIZ / ".claude" / "hooks"


def correr(hook: Path, evento: dict[str, Any] | str, *flags: str) -> subprocess.CompletedProcess[str]:
    entrada = evento if isinstance(evento, str) else json.dumps(evento)
    # Sin `encoding`: se decodifica con la del sistema. El hook fuerza UTF-8 en su salida
    # (_comun.py); los mensajes que se comparan son ASCII, así que coinciden igual.
    return subprocess.run(
        [sys.executable, *flags, str(hook)], input=entrada, capture_output=True, text=True, errors="replace"
    )


def editar(ruta: str, tool: str = "Edit") -> dict[str, Any]:
    clave = "notebook_path" if tool == "NotebookEdit" else "file_path"
    return {"tool_name": tool, "tool_input": {clave: ruta}}


def comando(cmd: str, tool: str = "Bash") -> dict[str, Any]:
    return {"tool_name": tool, "tool_input": {"command": cmd}}


# ---------------------------------------------------------------- proteger-generados

PROTEGER = HOOKS / "proteger-generados.py"


@pytest.mark.parametrize(
    "ruta",
    [
        "data/generado/alertas.json",
        "data/generado/nuevo.json",
        "web/public/datos.json",
        "web/dist/index.html",
        str(RAIZ / "data" / "generado" / "trm.json"),
        (RAIZ / "web" / "public" / "datos.json").as_posix(),
    ],
)
def test_bloquea_editar_archivos_generados(ruta):
    for tool in ("Edit", "Write", "MultiEdit"):
        r = correr(PROTEGER, editar(ruta, tool))
        assert r.returncode == 2, (tool, ruta, r.stderr)
        assert "generado" in r.stderr


@pytest.mark.parametrize(
    "ruta",
    [
        "web/src/App.jsx",
        "data/ciudades.yml",
        "scripts/build.py",
        "web/distribucion/x.js",
    ],
)
def test_deja_editar_archivos_fuente(ruta):
    assert correr(PROTEGER, editar(ruta)).returncode == 0


@pytest.mark.parametrize(
    "cmd",
    [
        "echo '{}' > data/generado/alertas.json",
        "sed -i 's/a/b/' web/public/datos.json",
        "cat x | tee web/public/datos.json",
        "rm -rf web/dist",
        "python -c \"open('data/generado/trm.json','w').write('x')\"",
        "ls && echo x >> data/generado/trm.json",
        # Un `#` entre comillas no es comentario: la redirección sigue ahí.
        'echo "a # b" > data/generado/trm.json',
        "echo 'a # b' > data/generado/trm.json",
        'echo "a; # b" > data/generado/trm.json',
        "echo x > data/generado/trm.json  # comentario al final",
        "# solo un comentario\necho x > data/generado/trm.json",
        # Una comilla que el escáner ve abierta no puede colar una escritura detrás de un `git`.
        "cat <<'EOF' | wc -l\ngit isn't\nEOF\necho x > data/generado/a.json",
        'git commit -m "wip"\ngit log --format=\'%h" && echo x > data/generado/a.json',
        # `|` y `&` sueltos separan comandos: lo que va detrás de un `git` no queda exento.
        "git status | tee web/public/datos.json",
        "git status & echo x > data/generado/a.json",
        # Redirecciones con `&` y `|` que no son separadores.
        "python scripts/build.py &> data/generado/a.json",
        "echo x >| data/generado/a.json",
        "echo x 2>&1 > data/generado/a.json",
        # `>&archivo`: bash escribe stdout y stderr en el archivo.
        "echo x >& data/generado/a.json",
        "echo x >&data/generado/a.json",
        # La exención de git no cubre las redirecciones del shell.
        "git log > data/generado/a.json",
        "git log &> data/generado/a.json",
        "git log >| data/generado/a.json",
        "git log >& web/public/datos.json",
        'git log > "data/generado/a.json"',
        "git status && git log >> data/generado/a.json",
        # Restaurar con redirección también se bloquea: para eso está `git checkout -- <ruta>`.
        "git show HEAD:web/public/datos.json > web/public/datos.json",
        # `\'` es literal en bash, no abre comillas: la redirección del medio es real.
        "git log \\' > web/public/datos.json \\'",
    ],
)
def test_bloquea_comandos_que_escriben_generados(cmd):
    assert correr(PROTEGER, comando(cmd)).returncode == 2, cmd


def test_git_que_redirige_a_generado_sugiere_git_checkout():
    r = correr(PROTEGER, comando("git show HEAD:web/public/datos.json > web/public/datos.json"))
    assert r.returncode == 2
    assert "git checkout -- <ruta>" in r.stderr


def test_bloqueo_que_no_es_git_no_sugiere_git_checkout():
    r = correr(PROTEGER, comando("echo x > web/public/datos.json"))
    assert r.returncode == 2
    assert "git checkout" not in r.stderr


@pytest.mark.parametrize(
    "cmd",
    [
        "Set-Content web/public/datos.json '{}'",
        # En PowerShell `\` es separador de ruta, no escape: `"C:\repo\"` cierra la comilla.
        "git -C \"C:\\repo\\\" status; Set-Content web/public/datos.json 'x'",
        # `*>` de PowerShell (todos los flujos al archivo), también detrás de un git.
        "git log *> data/generado/a.json",
        "git log *>> data/generado/a.json",
        "python scripts/build.py *> web/public/datos.json",
        # `"C:\repo\"` cierra la comilla en PowerShell: el `>` que sigue es una redirección.
        'git log "C:\\repo\\" > web/public/datos.json "x"',
    ],
)
def test_bloquea_powershell_que_escribe_generados(cmd):
    r = correr(PROTEGER, comando(cmd, tool="PowerShell"))
    assert r.returncode == 2, cmd


@pytest.mark.parametrize(
    "cmd",
    [
        "python scripts/build.py",
        "python scripts/fetch_alertas.py",
        "git diff -- web/public/datos.json",
        "git checkout -- data/generado/alertas.json",
        "grep -c Mali data/generado/alertas.json 2>/dev/null",
        "md5sum web/public/datos.json",
        "cd web && npm run build",
        "python -m pytest tests/ > salida.txt",
        "docker compose run --rm -v ./web/dist:/srv web",
        "uv run python scripts/build.py   # -> web/public/datos.json",
        "echo 'build.py => web/public/datos.json'",
        "echo 'docs: corre docker compose run --rm pipeline para regenerar web/public/datos.json'",
        "ls  # echo x > data/generado/trm.json",
        "grep -r trm data/generado/",
        "cat web/public/datos.json | jq .",
        'git commit -m "regenera web/public/datos.json; rm viejo"',
        "python scripts/build.py > salida.txt 2>&1",
        "git log -- data/generado/ | head -5",
        "git checkout -- web/public/datos.json",
        "cmd 2>&1",
        "echo x >&2",
        "echo x >& salida.txt",
        "git log -- data/generado/ > salida.txt 2>&1",
        "git log -- web/public/datos.json >&2",
        # Un `>` dentro del mensaje de un commit es texto, no redirección.
        'git commit -m "build.py > web/public/datos.json"',
        "git commit -m 'fetch_trm.py >> data/generado/trm.json'",
        'git commit -m "it\'s > web/public/datos.json"',
        'git log --grep=">web/public/datos.json"',
    ],
)
def test_deja_pasar_comandos_legitimos(cmd):
    assert correr(PROTEGER, comando(cmd)).returncode == 0, cmd


@pytest.mark.parametrize(
    "cmd",
    [
        "git log *> salida.txt",
        "git checkout -- web/public/datos.json",
        "python scripts/build.py *> salida.txt",
        'git commit -m "build.py > web/public/datos.json"',
        'git commit -m "it\'s > web/public/datos.json"',
        'git log --grep=">web/public/datos.json"',
    ],
)
def test_deja_pasar_powershell_legitimo(cmd):
    assert correr(PROTEGER, comando(cmd, tool="PowerShell")).returncode == 0, cmd


def test_segmentos_corta_en_separadores_y_no_en_redirecciones():
    spec = importlib.util.spec_from_file_location("proteger_generados", PROTEGER)
    assert spec is not None and spec.loader is not None
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    textos = [s.texto.strip() for s in hook.segmentos("a 2>&1 | b &> f & c >| g && d || e; 'x | y'")]
    assert textos == ["a 2>&1", "b &> f", "c >| g", "d", "e", "'x | y'"]


@pytest.mark.parametrize("entrada", ["", "no es json", "{}"])
def test_entrada_invalida_no_bloquea(entrada):
    assert correr(PROTEGER, entrada).returncode == 0


# ---------------------------------------------------------------- validar-datos


@pytest.fixture
def repo_copia(tmp_path):
    """Copia mínima del repo: el hook deriva la raíz de su propia ubicación."""
    shutil.copytree(HOOKS, tmp_path / ".claude" / "hooks")
    (tmp_path / "scripts").mkdir()
    shutil.copy(RAIZ / "scripts" / "esquema.py", tmp_path / "scripts")
    shutil.copytree(RAIZ / "data", tmp_path / "data", ignore=shutil.ignore_patterns("generado"))
    return tmp_path


@pytest.mark.parametrize("archivo", ["ciudades", "costos", "entradas", "paises_iso"])
def test_validar_datos_acepta_el_catalogo_real(repo_copia, archivo):
    r = correr(repo_copia / ".claude/hooks/validar-datos.py", editar(f"data/{archivo}.yml"))
    assert r.returncode == 0, r.stderr


def test_validar_datos_rechaza_latitud_fuera_de_rango(repo_copia):
    p = repo_copia / "data" / "ciudades.yml"
    p.write_text(
        re.sub(r"lat: *[-0-9.]+", "lat: 200", p.read_text(encoding="utf-8"), count=1), encoding="utf-8"
    )
    r = correr(repo_copia / ".claude/hooks/validar-datos.py", editar("data/ciudades.yml"))
    assert r.returncode == 2
    assert "less than or equal to 90" in r.stderr


def test_validar_datos_rechaza_iso3_invalido(repo_copia):
    p = repo_copia / "data" / "paises_iso.yml"
    p.write_text(p.read_text(encoding="utf-8") + "Narnia: nar\n", encoding="utf-8")
    r = correr(repo_copia / ".claude/hooks/validar-datos.py", editar("data/paises_iso.yml"))
    assert r.returncode == 2
    assert "Narnia" in r.stderr


def test_validar_datos_ignora_otros_archivos(repo_copia):
    r = correr(repo_copia / ".claude/hooks/validar-datos.py", editar("README.md"))
    assert r.returncode == 0


# `python -S` no carga site-packages: simula el `python` del PATH sin pydantic.


def test_validar_datos_sin_dependencias_ni_venv_avisa_sin_bloquear(repo_copia):
    r = correr(repo_copia / ".claude/hooks/validar-datos.py", editar("data/ciudades.yml"), "-S")
    assert r.returncode == 0
    assert "NO se valid" in json.loads(r.stdout)["systemMessage"]


@pytest.mark.skipif(
    not ((RAIZ / ".venv/bin/python").exists() or (RAIZ / ".venv/Scripts/python.exe").exists()),
    reason="requiere el .venv de uv (mise run instalar)",
)
def test_validar_datos_sin_dependencias_usa_el_python_de_venv():
    r = correr(HOOKS / "validar-datos.py", editar("data/ciudades.yml"), "-S")
    assert r.returncode == 0, r.stderr
    assert r.stdout == ""  # validó con .venv: ni error ni aviso


# ---------------------------------------------------------------- formatear-python


def _formatear() -> ModuleType:
    ruta = HOOKS / "formatear-python.py"
    spec = importlib.util.spec_from_file_location("formatear_python", ruta)
    assert spec is not None and spec.loader is not None
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


@pytest.mark.parametrize("rel", [".venv/Scripts/ruff.exe", ".venv/bin/ruff"])
def test_comando_ruff_prefiere_el_de_venv(tmp_path, monkeypatch, rel):
    hook = _formatear()
    ruff = tmp_path / rel
    ruff.parent.mkdir(parents=True)
    ruff.touch()
    monkeypatch.setattr(hook, "RAIZ", tmp_path)
    # Aunque haya otro ruff en el PATH, gana el del proyecto (si responde a --version).
    monkeypatch.setattr(hook.shutil, "which", lambda _: "/usr/bin/ruff")
    monkeypatch.setattr(hook.subprocess, "run", lambda cmd, **_k: subprocess.CompletedProcess(cmd, 0))
    assert hook.comando_ruff() == [str(ruff)]


@pytest.mark.parametrize("hay_path", [True, False])
def test_comando_ruff_de_venv_inejecutable_cae_al_siguiente(tmp_path, monkeypatch, hay_path):
    """Un .venv de otro sistema operativo: el binario existe pero lanza OSError."""
    hook = _formatear()
    ruff = tmp_path / ".venv/bin/ruff"
    ruff.parent.mkdir(parents=True)
    ruff.touch()
    monkeypatch.setattr(hook, "RAIZ", tmp_path)
    monkeypatch.setattr(hook.shutil, "which", lambda _: "/usr/bin/ruff" if hay_path else None)

    def run(cmd: list[str], **_k: Any) -> subprocess.CompletedProcess[bytes]:
        if cmd[0] == str(ruff):
            raise OSError(8, "Exec format error")
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(hook.subprocess, "run", run)
    esperado = ["ruff"] if hay_path else [sys.executable, "-m", "ruff"]
    assert hook.comando_ruff() == esperado


def test_comando_ruff_sin_venv_cae_al_path(tmp_path, monkeypatch):
    hook = _formatear()
    monkeypatch.setattr(hook, "RAIZ", tmp_path)
    monkeypatch.setattr(hook.shutil, "which", lambda _: "/usr/bin/ruff")
    monkeypatch.setattr(hook.subprocess, "run", lambda cmd, **_k: subprocess.CompletedProcess(cmd, 0))
    assert hook.comando_ruff() == ["ruff"]


@pytest.mark.parametrize(
    "error",
    [OSError(8, "Exec format error"), subprocess.CalledProcessError(1, "ruff")],
)
def test_comando_ruff_del_path_roto_cae_al_modulo(tmp_path, monkeypatch, error):
    """El ruff del PATH también pasa por `_funciona`: si no responde, se usa `python -m ruff`."""
    hook = _formatear()
    monkeypatch.setattr(hook, "RAIZ", tmp_path)
    monkeypatch.setattr(hook.shutil, "which", lambda _: "/usr/bin/ruff")

    def run(cmd: list[str], **_k: Any) -> subprocess.CompletedProcess[bytes]:
        if cmd[0] == "ruff":
            raise error
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(hook.subprocess, "run", run)
    assert hook.comando_ruff() == [sys.executable, "-m", "ruff"]


def test_comando_ruff_colgado_cae_al_siguiente(tmp_path, monkeypatch):
    """Un ruff que no responde a `--version` en 5 s se descarta, sin colgar el hook."""
    hook = _formatear()
    ruff = tmp_path / ".venv/bin/ruff"
    ruff.parent.mkdir(parents=True)
    ruff.touch()
    monkeypatch.setattr(hook, "RAIZ", tmp_path)
    monkeypatch.setattr(hook.shutil, "which", lambda _: None)
    timeouts: list[object] = []

    def run(cmd: list[str], **k: Any) -> subprocess.CompletedProcess[bytes]:
        timeouts.append(k.get("timeout"))
        if cmd[0] == str(ruff):
            raise subprocess.TimeoutExpired(cmd, k["timeout"])
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(hook.subprocess, "run", run)
    assert hook.comando_ruff() == [sys.executable, "-m", "ruff"]
    assert timeouts == [5, 5]


def test_comando_ruff_sin_ninguno_devuelve_none(tmp_path, monkeypatch):
    hook = _formatear()
    monkeypatch.setattr(hook, "RAIZ", tmp_path)
    monkeypatch.setattr(hook.shutil, "which", lambda _: None)

    def sin_ruff(*_a: Any, **_k: Any) -> None:
        raise FileNotFoundError

    monkeypatch.setattr(hook.subprocess, "run", sin_ruff)
    assert hook.comando_ruff() is None


# ---------------------------------------------------------------- auditoría de datos


def _auditar() -> ModuleType:
    ruta = RAIZ / ".claude" / "skills" / "auditar-datos" / "auditar.py"
    spec = importlib.util.spec_from_file_location("auditar", ruta)
    assert spec is not None and spec.loader is not None
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


@pytest.mark.parametrize(
    "fuente,esperado",
    [
        ("inm.gob.mx/fmme (portal oficial)", True),
        ("immigration.govt.nz (tarifas oficiales en NZD, convertidas)", True),
        ("Acuerdo de exención de visa Schengen-Colombia, vigente desde 2015", True),
        ("Acuerdos CAN/Mercosur (libre movilidad con cédula)", True),
        ("Cancillería de Colombia, confirmado vía Holafly y AssistCard", True),
        ("savisas.com, cruzado contra holidaysg.com — estimado, no oficial puntual", False),
        ("thecabosun.com (ADR oficial de la mesa de turismo)", False),
        ("elpais.com.co / lafm.com.co (listas de países sin visa, 2026)", False),
        ("you can check the blog", False),
    ],
)
def test_heuristica_de_fuente_oficial(fuente, esperado):
    assert _auditar().es_oficial(fuente) is esperado


def test_slug_de_aviso():
    a = _auditar()
    assert a.slug_aviso("https://travel.state.gov/.../macau-travel-advisory1.html") == "macau"
    assert a.slug_aviso("https://travel.state.gov/.../west-bank-advisory.html") == "westbank"
