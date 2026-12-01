// Configuración de los controles segmentados de la barra de filtros.
// Dato puro, sin DOM — una sola fuente de verdad para las opciones y el
// estado inicial. El componente <Filtros> (ver components/Filtros.jsx)
// genera el markup con JSX a partir de esto; agregar un filtro nuevo es
// agregar una entrada acá, no editar componente y estado por separado.

export const FILTROS = [
  {
    key: "modoCifras",
    corta: "Cifras",
    label: "Mostrar cifras",
    default: "tot",
    options: [
      { value: "tot", label: "Total del grupo" },
      { value: "pp", label: "Por persona" },
    ],
  },
  {
    key: "filtroAlerta",
    corta: "Alerta",
    label: "Nivel de alerta",
    default: 2,
    options: [
      { value: 1, label: "Solo 1" },
      { value: 2, label: "1 y 2" },
      { value: 3, label: "Hasta 3" },
      { value: 9, label: "Todo" },
    ],
  },
  {
    key: "filtroVisa",
    corta: "Trámite",
    label: "Trámite",
    default: "all",
    options: [
      { value: "all", label: "Todos" },
      { value: "free", label: "Sin visa" },
    ],
  },
  {
    key: "nivelGasto",
    corta: "Gasto",
    label: "Gasto diario",
    default: "m",
    options: [
      { value: "e", label: "Económico" },
      { value: "m", label: "Medio" },
    ],
  },
];

export function defaultState() {
  return Object.fromEntries(FILTROS.map(f => [f.key, f.default]));
}

// Resumen de una línea de los valores activos, para la barra plegada de
// <Controles>: con el panel cerrado no se ve ningún control, así que la
// barra dice qué está aplicado en vez de esconderlo. Recibe los valores ya
// interpretados (los mismos que usa el cálculo), no el texto de los inputs.
// La TRM va porque cambia todas las cifras en pesos; se omite mientras vale
// 0 (antes de que cargue datos.json), para no mostrar "TRM 0".
export function resumenControles({ personas, trm, presupuesto, estado }) {
  const partes = [`${personas} ${personas === 1 ? "persona" : "personas"}`];
  if (trm > 0) partes.push(`TRM ${miles(Math.round(trm))}`);
  partes.push(`${String(presupuesto).replace(".", ",")} M COP`);
  for (const f of FILTROS) {
    const opcion = f.options.find(o => o.value === estado[f.key]);
    if (opcion) partes.push(`${f.corta}: ${opcion.label}`);
  }
  return partes.join(" · ");
}

// Separador de miles con punto, como se escriben los pesos en Colombia. A
// mano y no con toLocaleString: no depende de los datos ICU del entorno.
function miles(n) {
  return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}
