# Política de commits y PRs: cambios pequeños

Un cambio pequeño se revisa de verdad, se revierte sin arrastrar otras cosas y deja un
historial donde `git log` y `git bisect` sirven. Esta política aplica igual a personas y
agentes de IA.

## Reglas

1. **Un commit = un cambio lógico.** Si el mensaje necesita "y además…", son dos commits.
2. **Cada commit deja el repo verde.** `mise run check` pasa en cada commit, no solo al final
   del PR; así `git bisect` funciona y cualquier commit se puede revertir solo.
3. **Tamaño orientativo:** un commit cambia hasta ~200 líneas y un PR hasta ~400, sin contar
   lockfiles ni archivos generados. Un commit de solo formato automático no se revisa línea por
   línea, pero sí cuenta para el aviso de CI: mejor en un PR propio, y se dice en la descripción.
4. **No mezclar tipos de cambio.** Van siempre en commits propios:
   - formato automático (`ruff format`, Prettier) y renombres masivos;
   - regeneración de lockfiles (`uv.lock`, `package-lock.json`);
   - datos curados (`data/*.yml`), separados del código que los usa;
   - refactors sin cambio de comportamiento, separados de los cambios de comportamiento.
5. **Un PR = un propósito.** Si un trabajo no cabe en ~400 líneas, se parte en **PRs
   apilados**: cada uno sobre el anterior, cada uno verde y revisable por sí solo.
6. **Mensajes:** [Conventional Commits](https://www.conventionalcommits.org/es/) en español e
   imperativo (`fix: evita…`, `datos: verifica…`). El cuerpo explica *por qué*, no repite el diff.

## Excepciones

- Commits del bot de datos (`datos: actualización automática`): los genera el cron.
- Migraciones mecánicas que no se pueden partir sin dejar el repo roto (p. ej. formatear todo el
  código de una vez): van en un commit propio, sin ningún otro cambio, y se dice en el PR.

## Cómo se aplica

- El workflow `pr.yml` cuenta las líneas del PR (sin lockfiles ni generados; el formato sí
  cuenta) y deja un aviso si pasa de 400. No bloquea: hay excepciones legítimas, pero obliga a justificarlas.
- El agente `revisor-calidad` revisa esta política en su checklist.
- Antes de abrir un PR grande, pregúntate cómo partirlo en PRs apilados.
