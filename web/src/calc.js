// Cálculo de costos por grupo. Funciones puras: reciben todo por parámetro,
// no leen el DOM ni estado global, para poder testearlas de forma aislada.
// app.js las envuelve con los valores que vienen de los controles de la página.

export function rooms(ppl) {
  return Math.ceil(ppl / 2);
}

export function lodge(d, lvl) {
  return lvl === "m" ? d.aloj_med : d.aloj_eco;
}

export function pers(d, lvl) {
  return lvl === "m" ? d.pers_med : d.pers_eco;
}

// Gasto diario de todo el grupo: alojamiento por habitación + gasto personal por cabeza.
export function dayTot(d, lvl, ppl) {
  return lodge(d, lvl) * rooms(ppl) + pers(d, lvl) * ppl;
}

export function flyTot(d, ppl) {
  return d.vuelo * ppl;
}

export function feeTot(d, ppl) {
  return d.tarifa * ppl;
}

export function t7(d, lvl, ppl) {
  return flyTot(d, ppl) + 7 * dayTot(d, lvl, ppl);
}

// -15% por tarifa mensual de alojamiento. Exportada (no inline) porque
// Comparador.jsx necesita el mismo factor para desglosar el total en su
// gráfico — una sola fuente evita que las dos cifras diverjan si cambia.
export const DESCUENTO_MENSUAL = 0.85;

export function t30(d, lvl, ppl) {
  return flyTot(d, ppl) + 30 * dayTot(d, lvl, ppl) * DESCUENTO_MENSUAL;
}

export function budUSD(bud, trmVal) {
  return (bud * 1e6) / trmVal;
}

export function nday(d, lvl, ppl, bud, trmVal) {
  return Math.max(0, Math.floor((budUSD(bud, trmVal) - flyTot(d, ppl)) / (dayTot(d, lvl, ppl) * 0.9)));
}

export function usd(n) {
  return "$" + Math.round(n).toLocaleString("es-CO");
}

// Quita tildes y pasa a minúsculas, para que "bogota" encuentre "Bogotá".
export function normalizar(s) {
  return s
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase();
}

function coincideBusqueda(d, busqueda) {
  const q = normalizar(busqueda.trim());
  if (!q) return true;
  return normalizar(d.ciudad).includes(q) || normalizar(d.pais).includes(q) || normalizar(d.zona).includes(q);
}

// Filtro de nivel de alerta, trámite de visa y búsqueda por nombre para el
// mapa/tabla/comparador.
export function pass(d, { saf, vis, busqueda = "" }) {
  if (saf === 1 && d.nivel !== 1) return false;
  if (saf === 2 && !(d.nivel === 1 || d.nivel === 2 || d.nivel === 0)) return false;
  if (saf === 3 && d.nivel === 4) return false;
  if (vis === "free" && !(d.visa === "free" || d.visa === "form")) return false;
  if (!coincideBusqueda(d, busqueda)) return false;
  return true;
}
