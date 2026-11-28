// Configuración de los controles segmentados de la barra de filtros.
// Dato puro, sin DOM — una sola fuente de verdad para las opciones y el
// estado inicial. El componente <Filtros> (ver components/Filtros.jsx)
// genera el markup con JSX a partir de esto; agregar un filtro nuevo es
// agregar una entrada acá, no editar componente y estado por separado.

export const FILTROS = [
  {
    key: "modoCifras",
    label: "Mostrar cifras",
    default: "tot",
    options: [
      { value: "tot", label: "Total del grupo" },
      { value: "pp", label: "Por persona" },
    ],
  },
  {
    key: "filtroAlerta",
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
    label: "Trámite",
    default: "all",
    options: [
      { value: "all", label: "Todos" },
      { value: "free", label: "Sin visa" },
    ],
  },
  {
    key: "nivelGasto",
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
