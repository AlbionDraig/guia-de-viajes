export default function ComoFunciona({ ciudades }) {
  // tarifa real de entradas.yml para Estados Unidos (vía la primera ciudad
  // estadounidense del catálogo); 185 es solo el valor de hoy como respaldo
  // mientras el fetch de datos.json no resuelve, no una cifra fija editorial.
  const eeuu = ciudades.find(c => c.pais === "Estados Unidos");
  const tarifaVisa = eeuu?.tarifa ?? 185;

  return (
    <section>
      <h2>Cómo funciona el cálculo por grupo</h2>
      <p className="sub">
        No todo se multiplica igual, y esa es justamente la razón por la que viajar acompañado
        sale más barato por cabeza.
      </p>
      <div className="grid">
        <div className="note">
          <strong>El vuelo sí se multiplica</strong>
          <p>
            Cada persona paga su tiquete completo. Es el componente que no se comparte y el que
            domina cuando el grupo es grande y el viaje corto.
          </p>
        </div>
        <div className="note good">
          <strong>La habitación se comparte</strong>
          <p>
            Se asume una habitación por cada dos personas. Con tres viajeros se cotizan dos
            habitaciones. Por eso el segundo viajero casi no sube el costo de alojamiento y el
            tercero sí.
          </p>
        </div>
        <div className="note">
          <strong>Comida y transporte, por cabeza</strong>
          <p>
            Comida, transporte local y actividades se multiplican por persona. En grupo suelen
            bajar un poco con taxis y tours compartidos, pero aquí no se descuenta.
          </p>
        </div>
        <div className="note alert">
          <strong>Las visas también se multiplican</strong>
          <p>
            Cada persona paga su propio trámite. Para una familia de cuatro rumbo a EE. UU. son
            USD {tarifaVisa * 4} solo en tarifas MRV, sin garantía de aprobación.
          </p>
        </div>
      </div>
    </section>
  );
}
