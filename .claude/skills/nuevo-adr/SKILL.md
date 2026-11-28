---
name: nuevo-adr
description: Crea el siguiente Architecture Decision Record numerado en docs/adr/ desde la plantilla MADR del proyecto. Úsala cuando se tome o se cambie una decisión de arquitectura, de fuentes de datos, de stack o de proceso.
argument-hint: "<título corto de la decisión>"
---

# Nuevo ADR

1. Siguiente número: `ls docs/adr/ | grep -E '^[0-9]{4}-' | sort | tail -1` → NNNN + 1, con cuatro dígitos.
2. Copia `docs/adr/0000-plantilla.md` a `docs/adr/NNNN-<titulo-en-kebab-case>.md`.
3. Completa todas las secciones. Las "Opciones consideradas" deben ser reales (al menos 2) y cada una con su contra. "Consecuencias" incluye lo malo.
4. Estado inicial: `Propuesto`. Pasa a `Aceptado` cuando la persona lo apruebe.
5. Si reemplaza un ADR anterior, no lo edites salvo para cambiar su estado a `Reemplazado por [NNNN](NNNN-....md)`.
6. Agrega la fila al índice de `docs/adr/README.md`.

Título del ADR pedido: $ARGUMENTS
