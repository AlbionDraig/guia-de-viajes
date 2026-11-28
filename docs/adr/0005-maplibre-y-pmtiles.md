# 0005 · Mapa con MapLibre GL y teselas PMTiles estáticas

- **Estado:** Propuesto
- **Fecha:** 2026-11-28

## Contexto

`web/src/components/Mapa.jsx` dibuja un SVG con pan, zoom y arrastre implementados a mano
(285 líneas de lógica imperativa). No tiene geometría subnacional, así que no puede pintar
Gaza distinto de Cisjordania ni un estado de México distinto del resto del país, que son
justamente los casos que más importan para el riesgo ([diagnóstico](../datos/diagnostico.md#cobertura-del-mapa)).

## Opciones consideradas

1. **Mantener el SVG propio.** En contra: matemática de interacción que mantener, accesibilidad y uso táctil limitados, sin subdivisiones.
2. **Leaflet o Mapbox GL con teselas de un proveedor.** En contra: Mapbox tiene licencia y cuota; un proveedor de teselas agrega una dependencia externa en tiempo de ejecución (choca con [0001](0001-datos-como-codigo.md)).
3. **MapLibre GL (abierto) con un archivo PMTiles servido como estático junto al sitio.** A favor: sin servidor de teselas ni llave; geometría de Natural Earth (país y subdivisiones de primer nivel); interacción táctil y por teclado ya resuelta. En contra: ~200 KB gz de JS, que se mitiga cargando el mapa de forma diferida.

## Decisión

Opción 3. El mapa es una isla con carga diferida; la tabla de destinos es la alternativa
accesible y la vista por defecto en móvil.

## Consecuencias

- Los niveles subnacionales (`nivel_manual`) se pintan por región, no solo como marcador.
- El build genera o descarga el PMTiles una vez; se versiona fuera del bundle de JS.
