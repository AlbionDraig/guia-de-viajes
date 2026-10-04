import { FILTROS } from "../filtros.js";

export default function Filtros({ estado, onChange }) {
  return (
    <>
      {FILTROS.map(f => (
        <div className="ctrl" key={f.key}>
          <label>{f.label}</label>
          <div className="seg" role="group">
            {f.options.map(o => (
              <button
                key={String(o.value)}
                type="button"
                aria-pressed={estado[f.key] === o.value}
                onClick={() => onChange(f.key, o.value)}
              >
                {o.label}
              </button>
            ))}
          </div>
        </div>
      ))}
    </>
  );
}
