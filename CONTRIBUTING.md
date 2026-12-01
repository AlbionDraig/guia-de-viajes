# Cómo contribuir

## Antes de empezar

- Lee la decisión central en el [README](README.md#la-decisión-de-diseño-que-importa): el navegador nunca llama APIs; los datos se descargan en CI y viven en git.
- El rumbo está en [docs/plan-modernizacion.md](docs/plan-modernizacion.md). Si tu cambio va en otra dirección, abre primero un issue o un ADR (`docs/adr/`).

## Entorno

Con [mise](https://mise.jdx.dev):

```bash
mise install          # uv y Node en las versiones de mise.toml
mise run instalar     # dependencias de Python (uv.lock) y del frontend (package-lock.json)
```

O sin instalar nada: ver los comandos de Docker en el [README](README.md#puesta-en-marcha).

## Tipos de contribución

| Cambio | Dónde | Reglas |
|---|---|---|
| Datos (ciudades, costos, visas) | `data/*.yml` | [guía de curaduría](docs/guias/curaduria-de-datos.md): fuente específica y fecha real obligatorias |
| Pipeline | `scripts/`, `tests/` | test sin red para cada fetcher; no cambiar la precedencia sin ADR |
| Frontend | `web/src/` | lógica en módulos puros con test; accesibilidad AA |
| Forma de `datos.json` | pipeline + frontend | [referencia](docs/referencia/datos-json.md) y skill `cambiar-contrato` |
| Decisión de arquitectura | `docs/adr/` | plantilla `0000-plantilla.md` |

## Puerta de calidad (la misma que corre el CI)

```bash
mise run check        # mise run formatear arregla el formato
```

Dependencias de Python: `uv add <paquete>` (o `uv add --group dev`), nunca editando
`uv.lock` a mano.

## Commits y PRs

- Ramas: `tipo/descripcion-corta` (`datos/costos-europa`, `feat/filtro-region`, `fix/trm-vacia`).
- Mensajes en español, en imperativo, con [Conventional Commits](https://www.conventionalcommits.org/es/) (`feat:`, `fix:`, `datos:`, `docs:`, `refactor:`, `test:`, `ci:`).
- **Cambios pequeños:** un commit = un cambio lógico que deja el repo verde; PRs de hasta ~400 líneas y un solo propósito, o PRs apilados. Formato, lockfiles y datos van en commits propios. Detalle en la [política de commits](docs/guias/politica-de-commits.md).
- Describe en el PR qué cambia, por qué y cómo lo verificaste.
- Agrega una entrada en `CHANGELOG.md` bajo `[Sin publicar]` si el cambio se nota en el sitio o en los datos.

## Con agentes de IA

Hay agentes, skills y hooks listos en `.claude/` ([guía](docs/guias/trabajar-con-agentes.md)).
Lo que propone un agente se revisa igual que cualquier otro PR: un agente no está exento de
citar fuentes.
