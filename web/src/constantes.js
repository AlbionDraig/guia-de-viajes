// Constantes de presentación (colores/etiquetas por nivel de alerta y tipo
// de trámite), compartidas entre el mapa, la tabla grande y el comparador.
// NCOL: colores vivos, para el mapa (países/marcadores sobre fondo oscuro).
// NCOLD: variantes oscuras de alto contraste, para texto sobre fondo claro.
export const NCOL = { 1: "#22C55E", 2: "#F59E0B", 3: "#EF4444", 4: "#7F1D1D", 0: "#64748B" };
export const NCOLD = { 1: "#15803D", 2: "#B45309", 3: "#B91C1C", 4: "#7C2D2D", 0: "#475569" };
export const NTXT = { 1: "Nivel 1", 2: "Nivel 2", 3: "Nivel 3", 4: "Nivel 4", 0: "Sin nivel oficial" };
export const NCLS = { 1: "t1", 2: "t2", 3: "t3b", 4: "t4", 0: "tx" };
export const VCLS = { free: "t1", form: "t2", evisa: "t2", visa: "t3", warn: "t3b", verificar: "t3b" };
