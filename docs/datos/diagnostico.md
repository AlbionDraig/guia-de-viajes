# Diagnóstico de la base de datos

**Fecha de medición:** 2026-11-28 · **Cómo reproducirlo:**
`uv run python .claude/skills/auditar-datos/auditar.py --hoy 2026-11-28` (working tree) y
`... --ref HEAD` (lo commiteado). Skill: `/auditar-datos`.

## Veredicto

> **La base *técnica* de datos es de nivel producto; la base de *contenido* es de prototipo.**
> El cuello de botella del proyecto no es la tecnología, son los datos.

El pipeline ya hace lo difícil bien: valida los YAML con un esquema, aplica la precedencia
manual > automático > respaldo y deja registrado qué nivel ganó, vigila cambios y datos
vencidos, aborta antes de sobrescribir con datos incompletos y deja todo auditable en git. Pero
la mayoría de las cifras que ve el usuario (costos y vuelos) no tienen una fuente que se pueda
verificar, y las dos fuentes automáticas llevan semanas sin correr. Publicarlo hoy como
producto sería presentar estimados sin respaldo como cifras de planeación.

## Madurez por dominio

| Dominio | Estado medido | Madurez |
|---|---|---|
| **Pipeline** | esquema pydantic, precedencia con `nivel_origen`, vigilancia de cambios y vencidos, umbral anti-datos-incompletos, Docker reproducible, tests sobre el catálogo real | **Producto** |
| **Alertas de seguridad** | fuente oficial (Departamento de Estado de EE. UU., 217 avisos de 214 países y territorios), pero el último dato es de **hace 55 días** (2026-10-04): el repo no tiene remote y el cron nunca ha corrido. Solo la perspectiva de un gobierno. El 100 % de las alertas sale **sin fecha de publicación** (el campo `fecha` llega vacío) | Prototipo con buena fuente |
| **Overrides subnacionales** | 34 ciudades con `nivel_manual`, **0/34 con fuente registrada**: el modelo `Ciudad` de `scripts/esquema.py` no tiene campos de fuente ni de fecha para el dato más sensible del sitio (actualizado el 2026-12-01: `Ciudad` ya tiene `fuente_nivel` y `verificado_nivel`, opcionales hasta curar las 34; el vigilante de vencidos las lista) | Prototipo |
| **TRM** | fuente oficial (Superfinanciera vía datos.gov.co), pero vigente desde el **2026-08-13** (107 días) | Prototipo con buena fuente |
| **Costos diarios** (191 ciudades) | **162/191 (85 %) sin fuente**; las 29 restantes citan blogs de presupuesto o agregadores (ninguna una fuente oficial). Un solo número por campo: sin rango, sin temporada, sin fecha de observación. Esas 162 filas tienen `verificado: 2026-10-03`, **la fecha que estampó `scripts/migrar_procedencia.py`, no una verificación**. El vigilante de vencidos las da por frescas hasta abril de 2027 (corregido el 2026-12-01: ahora tienen `verificado: null` y el vigilante las lista) | Estimado sin respaldo |
| **Vuelos** | 100 % curado (Amadeus cerró su portal Self-Service el 2026-07-17), un número fijo por ciudad, **7/191 (4 %) con código IATA** | Estimado sin respaldo |
| **Requisitos de entrada** (79 países) | 52/79 (66 %) con fuente oficial (29 por tratados Schengen y CAN/Mercosur, el resto por portales gubernamentales); 27/79 (34 %) citan prensa o agregadores; 1 marcado "sin confirmar" | Mixto, encaminado |
| **Catálogo geográfico** | 191 ciudades en 79 países, coordenadas y regiones completas; sin identificador estándar (GeoNames) ni población | Aceptable |

### Avance que ya está en el working tree

En `HEAD` los números son peores: el 100 % de los costos no tiene fuente y el 100 % de las
entradas cita una fuente genérica ("Cancillería de Colombia y fuentes consulares"). Los cambios
sin commitear en `data/costos.yml` y `data/entradas.yml` ya agregan una muestra estratificada de 29
ciudades verificadas y fuentes específicas por país. El método es bueno; falta extenderlo.

## Cobertura del mapa

`alertas.json` trae 12 nombres sin ISO3 (`sin_iso`). Hay dos causas distintas:

| Causa | Países | Arreglo |
|---|---|---|
| Ya mapeados en `paises_iso.yml`, pero `alertas.json` es anterior al mapeo | Israel (3), Malí (4), Guadalupe, San Bartolomé | Volver a correr `fetch_alertas.py` + `build.py`. Sin código |
| Excluidos a propósito en `scripts/completar_paises_iso.py` (`EXCLUIDOS`) | Gaza (4), Cisjordania (3), China continental (2, viene en un título agregado junto con Hong Kong y Macao, que sí se pintan por sus propias entradas), Kosovo (2), Bonaire, Antillas Francesas, Antártida | Requiere diseño: geometría subnacional para PSE (Gaza ≠ Cisjordania), un código para Kosovo (`XKX` de uso común) y parsear el boletín agregado de China |

Aparte: el feed ahora fusiona "Saba and Sint Eustatius" en un solo título; `EXCLUIDOS` los tiene por separado (`Saba`, `Sint Eustatius`), así que `completar_paises_iso.py` lo reporta como "sin resolver" en vez de excluido.

> **Nota posterior (rama `fase-2/iso3-desde-url`):** `fetch_alertas.py` toma ahora el ISO3 de la
> URL del aviso antes que del nombre. Sobre este mismo `alertas.json`, los avisos con ISO3 pasan de
> 203 a 212 (se recuperan BES, CHN, CIV, DNK, MAF, MTQ, NRU, COG y STP). Quedan sin ISO3: Antártida
> (a propósito, `NO_PINTAR`), French West Indies, Gaza, Cisjordania, Kosovo y Saba y San Eustaquio.
> De nivel ≥ 3 siguen sin pintar Gaza (4) y Cisjordania (3).

**Impacto:** hoy el mapa base deja sin color 4 territorios de nivel ≥ 3 (Gaza 4, Malí 4, Israel 3, Cisjordania 3); dos de ellos se arreglan solo con volver a descargar. Es un problema de
seguridad para un sitio cuyo propósito es mostrar riesgo.

## La procedencia no llega al usuario

`build.py` calcula `nivel_origen` y `vuelo_origen` para cada ciudad, pero ningún componente de
`web/src` los lee, y `fuente`/`verificado` de costos y entradas ni siquiera pasan a `datos.json`
([referencia](../referencia/datos-json.md)). El usuario ve un costo de USD 38 sin forma de saber
que es un estimado sin fuente. Mostrar la procedencia es requisito de la Fase 3.

## Qué hace falta para que sea producto

El criterio de paso (go/no-go) a la Fase 3 está en [plan-modernizacion.md](../plan-modernizacion.md#fase-2--base-de-datos-y-pipeline-prioritaria):

- 100 % de filas con fuente; ≥ 80 % de costos anclados a una fuente oficial o con verificación manual real y fechada.
- Alertas de al menos 2 gobiernos, con menos de 36 h de antigüedad.
- 0 países de nivel ≥ 3 sin pintar.
- Requisitos de entrada con la Cancillería como fuente primaria.
- `nivel_manual` con fuente y fecha obligatorias.
- Cron estable 14 días seguidos.

Las fuentes candidatas para lograrlo están en [fuentes.md](fuentes.md).
