import { useId, useRef, useState } from "react";
import CampoNumerico from "./CampoNumerico.jsx";
import Filtros from "./Filtros.jsx";

// Panel plegable (patrón "disclosure"). Solo la barra (botón, conteo y
// resumen) queda pegada arriba al hacer scroll: con el panel entero sticky,
// a 375 px medía ~770 px y tapaba todo el mapa, y en escritorio cubría la
// mitad de arriba. Abierto, el cuerpo se superpone con altura máxima y
// scroll propio; se cierra con el mismo botón o con Escape.
export default function Controles({
  ppl,
  onPplChange,
  trm,
  onTrmChange,
  bud,
  onBudChange,
  estado,
  onFiltroChange,
  onReset,
  conteo,
  resumen,
}) {
  const [abierto, setAbierto] = useState(false);
  const botonRef = useRef(null);
  const id = useId();
  const idCuerpo = `${id}-cuerpo`;
  const idResumen = `${id}-resumen`;

  function alTeclear(e) {
    if (e.key === "Escape" && abierto) {
      e.stopPropagation();
      setAbierto(false);
      botonRef.current?.focus();
    }
  }

  return (
    // El onKeyDown solo atrapa el Escape que burbujea desde los controles
    // de adentro; la sección no es interactiva en sí.
    // eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions
    <section className={abierto ? "controls abierto" : "controls"} aria-label="Filtros" onKeyDown={alTeclear}>
      <div className="controls-barra">
        <button
          ref={botonRef}
          type="button"
          className="controls-toggle"
          aria-expanded={abierto}
          aria-controls={idCuerpo}
          aria-describedby={resumen ? idResumen : undefined}
          onClick={() => setAbierto(a => !a)}
        >
          {abierto ? "Ocultar filtros" : "Filtros"}
          <span className="controls-chevron" aria-hidden="true" />
        </button>
        <span className="count">{conteo}</span>
        {/* aria-hidden: el lector ya lo anuncia como descripción del botón
            (aria-describedby sigue funcionando con nodos ocultos); sin esto
            se leería dos veces al recorrer el panel. */}
        {resumen && (
          <p id={idResumen} className="controls-resumen" aria-hidden="true">
            {resumen}
          </p>
        )}
      </div>

      <div id={idCuerpo} className="controls-cuerpo" hidden={!abierto}>
        <div className="controls-filtros">
          <CampoNumerico
            id="ppl"
            label="Personas"
            small
            value={ppl}
            onChange={onPplChange}
            min={1}
            max={10}
            step={1}
            inputMode="numeric"
          />
          <CampoNumerico
            id="trm"
            label="TRM · pesos por dólar"
            value={trm}
            onChange={onTrmChange}
            min={1000}
            max={9000}
            step={1}
            inputMode="numeric"
          />
          <CampoNumerico
            id="bud"
            label="Presupuesto total · millones COP"
            value={bud}
            onChange={onBudChange}
            min={1}
            max={200}
            step={0.5}
            inputMode="decimal"
          />

          <Filtros estado={estado} onChange={onFiltroChange} />
        </div>

        <div className="controls-footer">
          <button type="button" className="btn-clear" onClick={onReset}>
            Restablecer filtros
          </button>
        </div>
      </div>
    </section>
  );
}
