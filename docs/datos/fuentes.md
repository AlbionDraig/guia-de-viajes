# Catálogo de fuentes de datos

Política (ver [ADR 0010](../adr/0010-modelo-de-observacion-y-procedencia.md)):

1. **Primero, fuentes gubernamentales u oficiales.** Se automatizan si tienen formato legible por máquina.
2. **Sin fuente oficial, curaduría manual** con `fuente` específica y `verificado` real.
3. **No se integran APIs comerciales de procedencia opaca** (agregadores de costo de vida o de visas). No son más verídicas: trasladan la opacidad a una caja negra y agregan una dependencia frágil.

Estados: **en uso** · **candidata** (hay que validarla en un spike: disponibilidad, formato,
términos de uso, licencia) · **retirada**.

## En uso

| Dato | Fuente | Acceso | Frecuencia | Script |
|---|---|---|---|---|
| Nivel de alerta por país | Departamento de Estado de EE. UU., `cadataapi.state.gov/api/TravelAdvisories` (RSS `travel.state.gov/_res/rss/TAsTWs.xml` de respaldo) | JSON/RSS público, sin llave | diaria | `scripts/fetch_alertas.py` |
| TRM | Superintendencia Financiera vía Datos Abiertos, dataset `32sa-8pi3` | API Socrata pública, sin llave | diaria | `scripts/fetch_trm.py` |
| Requisitos de entrada | Cancillería, portales de inmigración de cada país, tratados (Schengen, CAN/Mercosur) | manual | revisión ≤ 6 meses | `data/entradas.yml` |
| Costos diarios | muestra verificada a mano (blogs de presupuesto y Numbeo de 2026, citados fila por fila) | manual | revisión ≤ 6 meses | `data/costos.yml` |

## Retiradas

| Fuente | Motivo | Desde |
|---|---|---|
| Amadeus Self-Service (precios de vuelo) | portal cerrado por el proveedor | 2026-07-17 ([ADR 0007](../adr/0007-vuelos-curados-como-rango.md)) |

## Candidatas

| Necesidad | Fuente | Tipo | Qué aporta | Límites conocidos |
|---|---|---|---|---|
| Alertas (triangulación) | Reino Unido: FCDO vía GOV.UK Content API | gubernamental | segunda opinión sobre el nivel | escala propia distinta de los niveles 1–4; hay que mapearla ([ADR 0011](../adr/0011-alertas-de-varios-gobiernos.md)) |
| Alertas (triangulación) | Canadá: travel.gc.ca (datos abiertos) | gubernamental | tercera opinión, con avisos regionales | escala de 4 niveles parecida pero no idéntica |
| Alertas (triangulación) | Australia: Smartraveller | gubernamental | cuarta opinión | verificar si tiene formato legible por máquina |
| Visas para colombianos | Cancillería de Colombia: página de países que no exigen visa | gubernamental | fuente primaria única | HTML: vigilar por diff mensual y abrir PR, no parsear a ciegas |
| Alojamiento y comidas por ciudad | Departamento de Estado: viáticos oficiales (Foreign Per Diem Rates, por ciudad, USD, mensual) | gubernamental | ancla oficial para `aloj_med`/`pers_med` | pensado para funcionarios: sesgo hacia gama media-alta. Usarlo como ancla o techo, no como valor directo |
| Nivel de precios por país | Banco Mundial, International Comparison Program (niveles de precio PPA) | estadística oficial | detectar cifras atípicas; ajustar por inflación las cifras viejas | nivel país, no ciudad; publicación cada pocos años |
| Nivel de precios (Europa) | Eurostat: índices de precio de restaurantes y hoteles | estadística oficial | más granularidad para los 62 destinos europeos | solo UE/EEE |
| Rutas desde BOG | Aerocivil: estadísticas de rutas y pasajeros (datos.gov.co) | gubernamental | "vuelo directo sí/no" y frecuencia | **no** da precios |
| Códigos IATA | OurAirports | dato de referencia abierto (dominio público) | completar los 184 IATA faltantes | elegir el aeropuerto principal a mano cuando haya varios |
| Requisitos de salud | CDC Travelers' Health; OMS (países que exigen fiebre amarilla) | gubernamental / multilateral | vacuna de fiebre amarilla, muy relevante viajando desde Colombia | revisar el formato de cada uno |
| Otras monedas | Banco Central Europeo (vía Frankfurter) | banco central | conversión trazable de tarifas en moneda local | solo las monedas que publica el BCE |
| Geografía | GeoNames (CC BY); Natural Earth (dominio público) | abiertos | id estándar de ciudad; geometría del mapa | GeoNames exige atribución |

## Precios de vuelo

No existe una fuente oficial de tarifas. Siguen curados a mano, pero pasan a ser un **rango con
fecha de observación y aerolínea consultada** en vez de un número fijo. Si en el futuro se
evalúa un proveedor comercial, se decide con un ADR nuevo y con procedencia verificable, no por
defecto.
