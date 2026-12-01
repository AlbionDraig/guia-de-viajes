import { NCLS, NTXT, VCLS } from "../constantes.js";
import { explicacionNivel, visaCorta, visaTieneDetalle } from "../textos.js";

// Badges de nivel de alerta / trámite de visa — un solo lugar, usado por la
// tarjeta del mapa, la tabla grande y el comparador.
//
// Patrón para textos largos: en espacios compactos (tarjeta del mapa, tabla)
// la etiqueta muestra la versión corta del trámite (un prefijo literal de
// `visa_texto`, ver textos.js) y el texto completo va visible justo debajo,
// como texto normal (DetalleVisa). No se esconde en `title` ni en un
// tooltip: así lo leen igual quien usa mouse, teclado, táctil o lector de
// pantalla. En el comparador, que tiene espacio, la etiqueta lleva el texto
// completo y hace salto de línea. En ningún caso la etiqueta desborda.
export function TagNivel({ d }) {
  return <span className={"tag " + NCLS[d.nivel]}>{NTXT[d.nivel]}</span>;
}

// Por qué no hay nivel (solo para el nivel 0): "sin nivel" no es "seguro".
export function DetalleNivel({ d }) {
  const texto = explicacionNivel(d);
  return texto ? <span className="tag-detalle">{texto}</span> : null;
}

export function TagVisa({ d, compacta = false }) {
  const texto = compacta ? visaCorta(d.visa_texto) : d.visa_texto;
  return <span className={"tag " + (VCLS[d.visa] ?? "t3b")}>{texto}</span>;
}

// Texto completo del trámite, para acompañar a <TagVisa compacta />. No pinta
// nada si la versión corta ya es el texto completo.
export function DetalleVisa({ d }) {
  return visaTieneDetalle(d.visa_texto) ? <span className="tag-detalle">{d.visa_texto}</span> : null;
}
