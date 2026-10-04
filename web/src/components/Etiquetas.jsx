import { NCLS, NTXT, VCLS } from "../constantes.js";

// Badges de nivel de alerta / trámite de visa — un solo lugar, usado por la
// tabla grande y el comparador.
export function TagNivel({ d }) {
  return <span className={"tag " + NCLS[d.nivel]}>{NTXT[d.nivel]}</span>;
}

export function TagVisa({ d }) {
  return <span className={"tag " + VCLS[d.visa]}>{d.visa_texto}</span>;
}
