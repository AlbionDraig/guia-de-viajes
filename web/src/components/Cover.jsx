export default function Cover({ ciudades }) {
  const conteo = ciudades.length > 0 ? `${ciudades.length} ciudades` : "cargando catálogo";
  return (
    <header className="cover">
      <div className="cover-inner">
        <p className="eyebrow">Origen BOG · {conteo} · Alerta por estado y región</p>
        <h1>
          Ciudad por <em>ciudad</em>, y para todo el grupo
        </h1>
        <p className="lede">
          Cada punto es una ciudad con su propia calificación de alerta — la de su estado o
          región, no la del país entero. Pon cuántos viajan y todos los costos se recalculan: el
          vuelo se multiplica, la habitación se comparte.
        </p>
      </div>
    </header>
  );
}
