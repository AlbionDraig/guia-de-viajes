// Textos de presentación derivados de los datos (sin React ni DOM): la
// versión corta del trámite de entrada.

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
