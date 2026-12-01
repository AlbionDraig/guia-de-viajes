# Guía: trabajar con agentes, skills y hooks

La capa de IA vive en `.claude/` y se versiona con el repo. Principio:
**los agentes proponen, las personas aprueban** ([ADR 0009](../adr/0009-agentes-proponen-humanos-aprueban.md)).
Las instrucciones generales para cualquier agente están en [`AGENTS.md`](../../AGENTS.md).

## Agentes (`.claude/agents/`)

Claude Code los elige solo por su descripción, o se piden por nombre ("usa el agente
`revisor-calidad` sobre mi diff").

| Agente | Para qué | Puede editar |
|---|---|---|
| `curador-datos` | agregar o actualizar ciudades, costos, visas, ISO3 o IATA con fuente | `data/*.yml` |
| `revisor-alertas` | analizar cambios de nivel y proponer overrides | no, solo propone |
| `ingeniero-pipeline` | código Python del pipeline y sus tests | sí |
| `ingeniero-frontend` | React, mapa, comparador, a11y, tests de Vitest | sí |
| `revisor-calidad` | revisión pre-PR con el checklist del proyecto | no, solo reporta |
| `documentador` | mantener README, `AGENTS.md`, `docs/` y skills al día | documentación |

## Skills (`.claude/skills/`, invocables como `/nombre`)

| Skill | Cuándo |
|---|---|
| `/verificar` | antes de decir "listo", commitear o abrir un PR |
| `/auditar-datos` | medir procedencia y frescura de los datos |
| `/agregar-destino` | sumar una ciudad de punta a punta |
| `/revisar-costos` | revisión periódica de datos vencidos o sin fuente |
| `/triage-alertas` | issue `alertas` o cambios de nivel |
| `/depurar-pipeline` | issue `pipeline-fallido` o un script que falla |
| `/cambiar-contrato` | cualquier cambio en la forma de `datos.json` |
| `/nuevo-adr <título>` | registrar una decisión |

## Hooks (`.claude/hooks/`, configurados en `.claude/settings.json`)

Barreras que se aplican aunque el modelo "se olvide" de una regla. Están probadas en `tests/test_hooks_claude.py`.

| Hook | Evento | Efecto |
|---|---|---|
| `proteger-generados.py` | antes de editar o de correr un comando | bloquea `data/generado/**`, `web/public/datos.json` y `web/dist/**`. En Edit/Write es exacto; en Bash/PowerShell es heurístico (ruta generada + operación de escritura en el mismo comando). No ve escrituras indirectas dentro de un script, por eso `uv run python scripts/build.py` sigue funcionando |
| `validar-datos.py` | después de editar `data/*.yml` | valida con `scripts/esquema.py`; si falla, le devuelve el error al agente |
| `formatear-python.py` | después de editar un `.py` | `ruff check` sin modificar el archivo; reporta los problemas (ignora F401 e I, que son transitorios en una edición a medias) |

Requisitos: `python` en el PATH y el entorno del proyecto (`mise run instalar` o `uv sync`).
`validar-datos` usa el Python de `.venv` si el del PATH no tiene pydantic; si no hay ninguno,
muestra un aviso visible (`systemMessage`) y no bloquea. Se escribieron en Python para que funcionen igual
en Windows y en Linux.

Probar un hook a mano:

```bash
echo '{"tool_input":{"file_path":"web/public/datos.json"}}' | python .claude/hooks/proteger-generados.py; echo $?
# -> mensaje de bloqueo y exit 2
```

## Configuración personal

`.claude/settings.json` es compartido (permisos de solo lectura y tests, hooks). A propósito no
pre-aprueba `uv run python scripts/build.py` ni `docker compose run --rm pipeline`: reescriben
`web/public/datos.json` y conviene que la persona lo autorice cada vez.
`.claude/settings.local.json` es personal y está en `.gitignore`.

## Cómo extender la capa

- **Agente nuevo**: solo si hay un rol con reglas propias que no cubre ninguno existente. Herramientas mínimas y reglas duras explícitas.
- **Skill nueva**: cuando un flujo se repite y tiene pasos que se olvidan. Debe usar comandos que existan hoy.
- **Hook nuevo**: cuando una regla es crítica y verificable con código. Si se puede romper sin que nadie lo note, va en un hook o en un test, no solo en texto.
