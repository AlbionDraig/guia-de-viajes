import { NCLS, NTXT, VCLS } from "../constantes.js";
import { explicacionNivel, visaCorta, visaTieneDetalle, visaTieneSalvedad } from "../textos.js";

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

// Compacta: versión corta. Si el texto omitido trae una salvedad (requisito
// sin confirmar, exención con fecha de vencimiento…), la etiqueta lo dice a
// la vista ("⚠ … · con salvedad") y el detalle de abajo va resaltado: el
// color de la etiqueta (verde para "sin visa") no debe dar una certeza que
// el dato no tiene. Cuando hay detalle visible, la etiqueta compacta se
// oculta al lector de pantalla (aria-hidden) para que no lea dos veces el
// inicio del trámite: el detalle ya lo contiene completo.
export function TagVisa({ d, compacta = false }) {
  const cls = "tag " + (VCLS[d.visa] ?? "t3b");
  if (!compacta) return <span className={cls}>{d.visa_texto}</span>;
  const detalle = visaTieneDetalle(d.visa_texto);
  const salvedad = detalle && visaTieneSalvedad(d.visa_texto);
  return (
    <span className={cls} aria-hidden={detalle ? "true" : undefined}>
      {salvedad && "⚠ "}
      {visaCorta(d.visa_texto)}
      {salvedad && " · con salvedad"}
    </span>
  );
}

// Texto completo del trámite, para acompañar a <TagVisa compacta />. No pinta
// nada si la versión corta ya es el texto completo.
export function DetalleVisa({ d }) {
  if (!visaTieneDetalle(d.visa_texto)) return null;
  const cls = "tag-detalle" + (visaTieneSalvedad(d.visa_texto) ? " tag-salvedad" : "");
  return <span className={cls}>{d.visa_texto}</span>;
}
