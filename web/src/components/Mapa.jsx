import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { PATHS } from "../mundo-geo.js";
import { posicionTarjeta } from "../posicion.js";
import { NCOL } from "../constantes.js";
import { DetalleNivel, DetalleVisa, TagNivel, TagVisa } from "./Etiquetas.jsx";

const VIEWS = {
  world: [-180, -85, 360, 155],
  mx: [-118, -33, 32, 25],
  us: [-130, -58, 68, 40],
  sa: [-83, -58, 50, 60],
  eu: [-25, -70, 65, 42],
  as: [60, -48, 120, 92],
  af: [-22, -40, 72, 80],
};

const ZONAS = [
  { id: "world", label: "Mundo" },
  { id: "mx", label: "México" },
  { id: "us", label: "EE. UU. y Canadá" },
  { id: "sa", label: "Sudamérica" },
  { id: "eu", label: "Europa" },
  { id: "as", label: "Asia" },
  { id: "af", label: "África" },
];

// Scroll horizontal infinito: el mundo se dibuja cinco veces, corrido de a
// ±360° (una vuelta completa de longitud) a los lados. Arrastrar más allá de
// un borde revela la copia vecina — idéntica, así que no se nota la costura.
const ANCHO_MUNDO = 360;
const COPIAS_MUNDO = [-2 * ANCHO_MUNDO, -ANCHO_MUNDO, 0, ANCHO_MUNDO, 2 * ANCHO_MUNDO];

// Rango vertical real del contenido del mapa: de latitud 85° (ártico) a -70°
// (cerca de la Antártida). No hay scroll infinito en vertical — los polos sí
// son un borde real — así que el límite de zoom-out se ajusta a esta altura
// exacta en vez de a un ancho fijo (ver `zoom()` e `irA()`).
const ALTO_MUNDO = 155;

// Si el viewBox se aleja demasiado del centro, lo "reenvuelve" restando o
// sumando una vuelta completa — como las copias vecinas son idénticas a la
// original, el salto es invisible. El umbral NO puede ser menor a la mitad
// del salto (180°): con uno más chico hay una "zona muerta" donde ningún
// ajuste cae dentro del rango y los dos "while" se deshacen entre sí sin
// converger (se probó y quedaba pegado). Con 180° de umbral y cinco copias
// (cobertura continua de -900° a 900°), el ancho del viewBox puede llegar
// hasta 720° sin dejar huecos — de sobra para cualquier proporción de
// pantalla real ajustando ALTO_MUNDO al ancho del contenedor.
function envolverLongitud(vb) {
  while (vb[0] > 180) vb[0] -= ANCHO_MUNDO;
  while (vb[0] < -180) vb[0] += ANCHO_MUNDO;
}

// Vertical no es infinito — los polos son un borde real, no hay copia vecina
// que mostrar más allá. Sin este límite, arrastrar hacia arriba/abajo (a
// cualquier nivel de zoom, no solo en el límite de alejado) dejaba ver
// espacio vacío sin países ni marcadores.
const LAT_ARRIBA = -85;
const LAT_ABAJO = LAT_ARRIBA + ALTO_MUNDO; // 70
function clamparVertical(vb) {
  if (vb[1] < LAT_ARRIBA) vb[1] = LAT_ARRIBA;
  if (vb[1] + vb[3] > LAT_ABAJO) vb[1] = LAT_ABAJO - vb[3];
}

export default function Mapa({ shown, seleccion, onToggle, motor, nivelesPais }) {
  const svgRef = useRef(null);
  const gmRef = useRef(null);
  const shellRef = useRef(null);
  const vbRef = useRef([...VIEWS.world]);
  const dragRef = useRef(null);
  const tipRef = useRef(null);
  const [tooltip, setTooltip] = useState(null);

  function sizeMarkers() {
    const gm = gmRef.current;
    if (!gm) return;
    const k = vbRef.current[2] / 360;
    gm.querySelectorAll("circle").forEach(c => {
      c.setAttribute("r", (c.dataset.base * k).toFixed(2));
    });
  }

  function applyVB() {
    envolverLongitud(vbRef.current);
    clamparVertical(vbRef.current);
    svgRef.current.setAttribute("viewBox", vbRef.current.join(" "));
    sizeMarkers();
  }

  function zoom(f, cx, cy) {
    const vb = vbRef.current;
    let nw = Math.max(6, vb[2] * f);
    let nh = nw * (vb[3] / vb[2]);
    if (nh > ALTO_MUNDO) {
      // Límite de zoom-out: en vez de topar con un ancho fijo, se ajusta
      // para llenar el contenedor de borde a borde arriba y abajo — el
      // ancho ya no tiene techo propio, el mundo se repite sin fin.
      const rect = svgRef.current.getBoundingClientRect();
      nh = ALTO_MUNDO;
      nw = nh * (rect.width / rect.height);
    }
    vbRef.current = [cx - (cx - vb[0]) * (nw / vb[2]), cy - (cy - vb[1]) * (nh / vb[3]), nw, nh];
    applyVB();
  }

  // Vista "mundo" ajustada al contenedor real: siempre llena de borde a
  // borde verticalmente (85° a -70° de latitud, el rango real del mapa),
  // con el ancho horizontal calculado a partir del aspect ratio actual del
  // contenedor — así nunca deja franjas vacías arriba/abajo ni corta nada.
  function vistaMundo() {
    const rect = svgRef.current.getBoundingClientRect();
    const nw = ALTO_MUNDO * (rect.width / rect.height);
    return [-nw / 2, -85, nw, ALTO_MUNDO];
  }

  function irA(zonaId) {
    vbRef.current = zonaId === "world" ? vistaMundo() : [...VIEWS[zonaId]];
    applyVB();
  }

  // Gotcha 2: el radio de los círculos es propiedad exclusiva de este efecto
  // — JSX nunca declara `r`, así un re-render por otro motivo (ej. escribir
  // en el buscador, que cambia `shown`) no le pisa el valor puesto acá.
  // useLayoutEffect (no useEffect) para que el tamaño correcto se aplique
  // antes de pintar, sin parpadeo de un frame con el radio viejo.
  useLayoutEffect(() => {
    sizeMarkers();
  }, [shown]);

  // El viewBox inicial (VIEWS.world, fijo) es solo un valor de arranque —
  // apenas el contenedor real existe en el DOM, se corrige a la vista
  // ajustada a su tamaño real. useLayoutEffect para que ocurra antes de
  // pintar, sin parpadeo de un frame con las proporciones fijas viejas.
  useLayoutEffect(() => {
    irA("world");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Gotcha 1: wheel debe seguir siendo addEventListener con {passive:false}
  // — un onWheel de JSX se adjunta pasivo y preventDefault() no haría nada,
  // dejando que la página haga scroll en vez de hacer zoom. El zoom solo
  // reacciona con Ctrl/Cmd presionado (o pellizco de trackpad, que el
  // navegador entrega como wheel con ctrlKey=true): así una rueda normal
  // hace scroll de la página en vez de quedar atrapada haciendo zoom.
  useEffect(() => {
    const svg = svgRef.current;

    function onPointerDown(e) {
      dragRef.current = { x: e.clientX, y: e.clientY, vb: [...vbRef.current] };
      svg.classList.add("drag");
      // "user-select:none" en .mapshell no alcanza: si el arrastre se sale
      // del mapa (ej. hacia la leyenda de abajo) el navegador igual arma una
      // selección de texto ahí. Bloquearla en toda la página mientras dura
      // el arrastre es lo único que lo evita de verdad — mismo enfoque que
      // usan Leaflet/Mapbox para su "drag to pan".
      document.body.classList.add("arrastrando-mapa");
      svg.setPointerCapture(e.pointerId);
    }
    function onPointerMove(e) {
      if (!dragRef.current) return;
      const r = svg.getBoundingClientRect();
      const { x, y, vb } = dragRef.current;
      vbRef.current = [
        vb[0] - (e.clientX - x) * (vb[2] / r.width),
        vb[1] - (e.clientY - y) * (vb[3] / r.height),
        vb[2],
        vb[3],
      ];
      envolverLongitud(vbRef.current);
      clamparVertical(vbRef.current);
      svg.setAttribute("viewBox", vbRef.current.join(" "));
    }
    function onPointerUp() {
      dragRef.current = null;
      svg.classList.remove("drag");
      document.body.classList.remove("arrastrando-mapa");
    }
    // Si el navegador suelta la captura del puntero sin disparar
    // pointerup/pointercancel (pasa al cambiar de ventana con Alt+Tab, o con
    // ciertos gestos del sistema a mitad de un arrastre), dragRef quedaba
    // "pegado" — cualquier movimiento del mouse después, sin botón
    // presionado, seguía moviendo el mapa como si el arrastre continuara.
    // Este listener limpia ese estado apenas se pierde la captura.
    function onLostCapture() {
      dragRef.current = null;
      svg.classList.remove("drag");
      document.body.classList.remove("arrastrando-mapa");
    }
    function onWheel(e) {
      if (!(e.ctrlKey || e.metaKey)) return;
      e.preventDefault();
      const r = svg.getBoundingClientRect();
      zoom(
        e.deltaY > 0 ? 1.18 : 0.85,
        vbRef.current[0] + ((e.clientX - r.left) / r.width) * vbRef.current[2],
        vbRef.current[1] + ((e.clientY - r.top) / r.height) * vbRef.current[3],
      );
    }

    svg.addEventListener("pointerdown", onPointerDown);
    svg.addEventListener("pointermove", onPointerMove);
    svg.addEventListener("pointerup", onPointerUp);
    svg.addEventListener("pointercancel", onPointerUp);
    svg.addEventListener("lostpointercapture", onLostCapture);
    window.addEventListener("blur", onLostCapture);
    svg.addEventListener("wheel", onWheel, { passive: false });
    return () => {
      svg.removeEventListener("pointerdown", onPointerDown);
      svg.removeEventListener("pointermove", onPointerMove);
      svg.removeEventListener("pointerup", onPointerUp);
      svg.removeEventListener("pointercancel", onPointerUp);
      svg.removeEventListener("lostpointercapture", onLostCapture);
      window.removeEventListener("blur", onLostCapture);
      svg.removeEventListener("wheel", onWheel);
      document.body.classList.remove("arrastrando-mapa");
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function mostrarTip(ev, d) {
    const r = shellRef.current.getBoundingClientRect();
    setTooltip({ d, px: ev.clientX - r.left, py: ev.clientY - r.top });
  }

  // La tarjeta se posiciona después de medirla: su alto depende del
  // contenido (un trámite de visa largo ocupa varias líneas) y el marco tiene
  // overflow: hidden, así que suponer un alto fijo la cortaba por abajo.
  // useLayoutEffect para que el ajuste ocurra antes de pintar. left/top no
  // van en el style de JSX para que un re-render no los pise.
  useLayoutEffect(() => {
    const el = tipRef.current;
    if (!el || !tooltip) return;
    const marco = shellRef.current.getBoundingClientRect();
    const { x, y } = posicionTarjeta({
      px: tooltip.px,
      py: tooltip.py,
      ancho: el.offsetWidth,
      alto: el.offsetHeight,
      anchoMarco: marco.width,
      altoMarco: marco.height,
    });
    el.style.left = x + "px";
    el.style.top = y + "px";
  }, [tooltip]);

  return (
    <section className="mapa-seccion">
      <h2>Mapa</h2>
      <p className="sub">
        Los países están coloreados por su nivel nacional; los puntos, por el nivel de su propio estado o
        región. Por eso Mérida aparece verde y Mazatlán rojo oscuro aunque los dos estén en México. El anillo
        blanco es Bogotá.
      </p>
      <div className="mapshell" ref={shellRef}>
        <div className="zones">
          {ZONAS.map(z => (
            <button key={z.id} type="button" onClick={() => irA(z.id)}>
              {z.label}
            </button>
          ))}
        </div>
        <div className="maptools">
          <button
            type="button"
            title="Acercar"
            onClick={() =>
              zoom(0.75, vbRef.current[0] + vbRef.current[2] / 2, vbRef.current[1] + vbRef.current[3] / 2)
            }
          >
            +
          </button>
          <button
            type="button"
            title="Alejar"
            onClick={() =>
              zoom(1.33, vbRef.current[0] + vbRef.current[2] / 2, vbRef.current[1] + vbRef.current[3] / 2)
            }
          >
            −
          </button>
          <button type="button" title="Ver todo" onClick={() => irA("world")}>
            ⤢
          </button>
        </div>
        <svg ref={svgRef} id="map" viewBox={VIEWS.world.join(" ")} preserveAspectRatio="xMidYMid meet">
          {COPIAS_MUNDO.map(dx => (
            <g key={"tierra" + dx} transform={`translate(${dx},0)`}>
              {Object.entries(PATHS).map(([iso, d]) => (
                <path
                  key={iso}
                  d={d}
                  className="land"
                  style={nivelesPais[iso] ? { fill: NCOL[nivelesPais[iso]] } : undefined}
                />
              ))}
            </g>
          ))}
          <g ref={gmRef}>
            {COPIAS_MUNDO.map(dx => (
              <g key={"marcas" + dx} transform={`translate(${dx},0)`}>
                <circle
                  cx={-74.1}
                  cy={-4.7}
                  data-base={2.9}
                  fill="none"
                  stroke="#FFFFFF"
                  strokeWidth="1.2"
                  vectorEffect="non-scaling-stroke"
                />
                {shown.map(d => (
                  <g
                    key={d.ciudad}
                    className={"mk" + (seleccion.includes(d.ciudad) ? " sel" : "")}
                    onPointerEnter={e => mostrarTip(e, d)}
                    onPointerMove={e => mostrarTip(e, d)}
                    onPointerLeave={() => setTooltip(null)}
                    onClick={e => {
                      e.stopPropagation();
                      onToggle(d.ciudad);
                    }}
                  >
                    <circle cx={d.lon} cy={-d.lat} data-base={1.7} fill={NCOL[d.nivel]} />
                  </g>
                ))}
              </g>
            ))}
          </g>
        </svg>
        {tooltip && (
          <div id="tip" ref={tipRef} style={{ display: "block" }}>
            <b>{tooltip.d.ciudad}</b>
            <div className="tip-sub">
              {tooltip.d.zona} · {tooltip.d.pais}
            </div>
            <div className="tip-tags">
              <TagNivel d={tooltip.d} />
              <TagVisa d={tooltip.d} compacta />
              <DetalleNivel d={tooltip.d} />
              <DetalleVisa d={tooltip.d} />
            </div>
            <div className="tip-row">
              <span>Vuelo (ida y vuelta)</span>
              <b>{motor.usd(motor.flyTot(tooltip.d))}</b>
            </div>
            <div className="tip-row">
              <span>Gasto diario</span>
              <b>{motor.usd(motor.dayTot(tooltip.d))}</b>
            </div>
            <div className="tip-row">
              <span>7 días</span>
              <b>{motor.usd(motor.t7(tooltip.d))}</b>
            </div>
            <div className="tip-row">
              <span>30 días</span>
              <b>{motor.usd(motor.t30(tooltip.d))}</b>
            </div>
            <div className="tip-row tip-highlight">
              <span>Alcanza para</span>
              <b>{motor.nday(tooltip.d)} días</b>
            </div>
            {tooltip.d.nota && <div className="warn">{tooltip.d.nota}</div>}
          </div>
        )}
      </div>
      <div className="maplegend">
        <span>
          <i className="dot" style={{ background: "var(--n1)" }} /> Nivel 1 · precauciones normales
        </span>
        <span>
          <i className="dot" style={{ background: "var(--n2)" }} /> Nivel 2 · precaución aumentada
        </span>
        <span>
          <i className="dot" style={{ background: "var(--n3)" }} /> Nivel 3 · reconsiderar
        </span>
        <span>
          <i className="dot" style={{ background: "var(--n4)" }} /> Nivel 4 · no viajar
        </span>
        <span>
          <i className="dot" style={{ background: "#233A5C" }} /> Sin nivel nacional único
        </span>
      </div>
      <p className="hint">
        Arrastra para mover · Ctrl + rueda (o pellizco) para acercar · toca un punto para compararlo
      </p>
    </section>
  );
}
