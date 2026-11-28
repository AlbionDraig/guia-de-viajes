# 0002 · Monorepo con `mise`, `uv` y `pnpm`

- **Estado:** Aceptado en parte (Fase 1: `mise` + `uv`; monorepo y `pnpm` en la Fase 3)
- **Fecha:** 2026-11-28

## Contexto

Conviven un pipeline Python y un frontend JS que comparten un contrato (`datos.json`). Hoy
las versiones de Python y Node no están fijadas en el repo: el CI usa Python 3.12 y Node 22, el
Dockerfile Python 3.12, el contenedor web Node 24 y la máquina local tiene Python 3.14. Los
comandos de calidad se copian a mano entre `README.md`, `AGENTS.md` y `ci.yml`.

## Opciones consideradas

1. **Seguir con carpetas sueltas y `requirements.txt`.** A favor: nada que aprender. En contra: deriva de versiones, sin lockfile de Python, comandos duplicados.
2. **Make + pyenv + nvm.** A favor: conocido. En contra: Make en Windows es incómodo; tres herramientas para versiones.
3. **`mise` (versiones + tareas), `uv` (Python con lock), `pnpm` workspaces (JS).** A favor: un solo `mise.toml` fija versiones y define `mise run check`, igual en Windows, Linux y CI; `uv` instala en segundos con un lock reproducible; `pnpm` soporta `packages/contracts` compartido. En contra: herramientas nuevas para colaboradores.

## Decisión

Opción 3, con esta estructura: `apps/web`, `packages/contracts`, `pipeline/`, `data/`,
`supabase/`, `docs/`.

## Consecuencias

- `mise run check` pasa a ser la única puerta de calidad; `ci.yml`, `AGENTS.md` y la skill `verificar` la invocan en lugar de repetir comandos.
- Se planeó cambiar Dependabot por Renovate. Al implementarlo (Fase 1) se mantuvo Dependabot: ya soporta `uv`, grupos y `cooldown`, y Renovate exige instalar una GitHub App.
- Python quedó en 3.12 (la versión de la imagen de Docker fijada por digest), no en 3.13.
- Migración en un PR propio, sin cambios de comportamiento.
