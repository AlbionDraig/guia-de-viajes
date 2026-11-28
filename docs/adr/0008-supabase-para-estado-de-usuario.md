# 0008 · Supabase para cuentas, favoritos y suscripciones

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

Para pasar de herramienta de consulta a producto, el roadmap pide cuentas, destinos guardados y
un correo cuando sube el nivel de un destino guardado. Eso exige estado por usuario, que no
cabe en un sitio estático ([0001](0001-datos-como-codigo.md)).

## Opciones consideradas

1. **Backend propio (API + Postgres).** En contra: un servidor que operar, asegurar y pagar.
2. **Firebase.** A favor: maduro. En contra: modelo NoSQL y reglas de seguridad menos expresivas para relaciones simples; más dependencia de un proveedor.
3. **Supabase (Postgres gestionado + Auth + Row Level Security).** A favor: SQL estándar, migraciones versionadas en `supabase/`, magic link sin contraseñas, RLS para que cada persona solo vea lo suyo, tipos TS generados. En contra: un servicio externo más, y el navegador sí le habla directamente.

## Decisión

Opción 3, solo para estado de usuario. El contenido (alertas, costos, visas) sigue en git. Los
correos los envía el mismo cron (`viajes notificar`) con Resend: cruza los cambios de nivel con
las suscripciones.

## Consecuencias

- Tratamiento de datos personales: política de privacidad y autorización conforme a la Ley 1581 de 2012 (habeas data), con mínimo de datos (correo y destinos guardados).
- Tests de RLS en CI contra una instancia local de Supabase.
- La CSP incluye el origen del proyecto Supabase.
- Si se cae Supabase, el sitio sigue funcionando sin las funciones de cuenta.
