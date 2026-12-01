// Textos de presentación derivados de los datos (sin React ni DOM): la
// versión corta del trámite de entrada y la explicación del nivel 0.

// Largo máximo de la versión corta del trámite, en caracteres. Pensado para
// que la etiqueta quepa en una línea dentro de la tarjeta del mapa (290 px).
export const VISA_CORTA_MAX = 28;

// Versión corta del trámite para espacios compactos (tarjeta del mapa, tabla).
// Es siempre un prefijo literal de `visa_texto`, nunca un texto inventado:
// se corta antes del primer paréntesis, punto y coma o dos puntos (donde
// empiezan los matices) y, si aún es largo, en el último espacio antes del
// máximo, con "…". El texto completo se muestra aparte (ver `visaTieneDetalle`).
export function visaCorta(texto, max = VISA_CORTA_MAX) {
  const limpio = (texto ?? "").trim();
  const corte = limpio.search(/[(;:]/);
  const base = (corte > 0 ? limpio.slice(0, corte) : limpio).trim().replace(/[\s+,·-]+$/, "");
  if (base.length <= max) return base;
  const espacio = base.lastIndexOf(" ", max - 1);
  return base.slice(0, espacio > 0 ? espacio : max - 1).trimEnd() + "…";
}

// ¿Hace falta mostrar el texto completo aparte? Solo si la versión corta
// omite algo; si son iguales, repetirlo sería ruido.
export function visaTieneDetalle(texto) {
  return visaCorta(texto) !== (texto ?? "").trim();
}

// Explicación del nivel 0 ("sin nivel oficial"). El nivel 0 no significa
// "seguro": significa que no hay un nivel publicado, y la razón importa.
// Devuelve null para los niveles 1–4, que se explican solos.
export function explicacionNivel(d) {
  if (d.nivel !== 0) return null;
  if (d.iso3 === "USA") return "El Departamento de Estado de EE. UU. no califica a su propio país.";
  if (d.nivel_origen === "respaldo")
    return "La fuente oficial no tiene dato para este país y no hay un nivel curado de respaldo.";
  return "No hay un nivel de alerta oficial publicado para este destino.";
}
