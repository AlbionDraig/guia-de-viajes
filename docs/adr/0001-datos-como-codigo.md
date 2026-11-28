# 0001 · Los datos se descargan en CI y viven en git

- **Estado:** Aceptado (documenta la decisión vigente desde el inicio del proyecto)
- **Fecha:** 2026-11-28

## Contexto

El sitio muestra niveles de alerta, TRM y costos. Las fuentes oficiales no suelen permitir
llamadas desde el navegador (CORS), algunas requieren llave, tienen cuotas gratuitas y se caen.
Además, un sitio que informa riesgo necesita poder responder "¿desde cuándo dice esto?".

## Opciones consideradas

1. **El navegador llama a las APIs.** A favor: dato al segundo. En contra: CORS, llaves expuestas, la página se rompe si la fuente cae, cuotas que se agotan con el tráfico, sin historial.
2. **Backend propio que hace de proxy y guarda en una base de datos.** A favor: control total. En contra: un servidor que operar y pagar para un job de segundos al día; el historial queda en una base de datos opaca.
3. **Un cron en CI descarga, valida y commitea JSON; el sitio estático solo lee archivos.** A favor: cero CORS, llaves en GitHub Secrets, último dato bueno ante caídas, una sola descarga al día sin importar las visitas, `git log` como bitácora auditable. En contra: frescura de hasta 24 h; el repo crece con el historial.

## Decisión

Opción 3. La frescura diaria es suficiente para avisos de viaje (cambian en días o semanas) y la
auditoría por git es una ventaja de producto, no solo técnica.

## Consecuencias

- Todo dato nuevo entra por el pipeline, nunca por el cliente. El estado de usuario (Fase 5) es la excepción y va en su propio servicio ([0008](0008-supabase-para-estado-de-usuario.md)).
- Hay que vigilar la frescura: si el cron deja de correr, el sitio sigue "funcionando" con datos viejos. Mitigación: chequeo de antigüedad que abre un issue (Fase 4). Hoy el cron nunca ha corrido; ver [diagnóstico](../datos/diagnostico.md).
- Se revisa si el producto llega a necesitar datos con frescura de minutos.
