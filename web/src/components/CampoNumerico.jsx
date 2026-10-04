// Input numérico controlado que se corrige visualmente a min/max al perder
// el foco, para que lo que se ve siempre coincida con lo que se calcula
// (antes, escribir "50" en Personas dejaba el campo en 50 mientras todo se
// calculaba como si fueran 10, sin ningún aviso).
export default function CampoNumerico({ id, label, value, onChange, min, max, step, inputMode, small }) {
  const corregir = () => {
    const v = parseFloat(value);
    if (Number.isNaN(v)) return;
    const corregido = Math.min(max, Math.max(min, v));
    if (corregido !== v) onChange(String(corregido));
  };

  return (
    <div className="ctrl">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        className={small ? "sm" : undefined}
        type="number"
        inputMode={inputMode}
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={e => onChange(e.target.value)}
        onBlur={corregir}
      />
    </div>
  );
}
