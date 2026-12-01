// Posición de la tarjeta flotante del mapa (sin React ni DOM). Recibe el
// punto del puntero y los tamaños *medidos* de la tarjeta y del marco, en px
// relativos al marco. La tarjeta crece con el contenido (un trámite de visa
// largo ocupa varias líneas), así que no sirve suponer un alto fijo.
//
// Regla: abajo a la derecha del puntero; si no cabe, al otro lado; y en
// cualquier caso dentro del marco (que tiene overflow: hidden).
export function posicionTarjeta({ px, py, ancho, alto, anchoMarco, altoMarco, separacion = 14, margen = 4 }) {
  const eje = (p, tam, marco) => {
    let v = p + separacion;
    if (v + tam > marco - margen) v = p - separacion - tam;
    return Math.max(margen, Math.min(v, marco - margen - tam));
  };
  return { x: eje(px, ancho, anchoMarco), y: eje(py, alto, altoMarco) };
}
