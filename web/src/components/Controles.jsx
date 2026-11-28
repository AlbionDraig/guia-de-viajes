import CampoNumerico from "./CampoNumerico.jsx";
import Filtros from "./Filtros.jsx";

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
}) {
  return (
    <div className="controls">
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
        <span className="count">{conteo}</span>
        <button type="button" className="btn-clear" onClick={onReset}>
          Restablecer filtros
        </button>
      </div>
    </div>
  );
}
