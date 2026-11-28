function fecha(iso) {
  if (!iso) return null;
  // Fechas solo-día ("2026-08-13", como trm_vigencia) se anclan a medianoche
  // LOCAL, no UTC — si no, en husos horarios detrás de UTC (como Colombia)
  // se muestran un día antes del real.
  const d = /^\d{4}-\d{2}-\d{2}$/.test(iso) ? new Date(iso + "T00:00:00") : new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  return d.toLocaleDateString("es-CO", { day: "numeric", month: "long", year: "numeric" });
}

export default function Footer({ fuentes = {}, trmVigencia }) {
  const fechaAlertas = fecha(fuentes.alertas);
  const fechaTrm = fecha(trmVigencia) || fecha(fuentes.trm);

  return (
    <footer>
      <div className="footer-fuentes">
        <div className="footer-fuente">
          <span className="footer-fuente-label">Niveles de alerta</span>
          <span>
            <a
              href="https://travel.state.gov/content/travel/en/traveladvisories/traveladvisories.html"
              target="_blank"
              rel="noreferrer noopener"
            >
              U.S. Department of State, Bureau of Consular Affairs
            </a>
            {fechaAlertas && ` · última descarga ${fechaAlertas}`}
          </span>
        </div>
        <div className="footer-fuente">
          <span className="footer-fuente-label">TRM</span>
          <span>
            <a
              href="https://www.datos.gov.co/resource/32sa-8pi3.json"
              target="_blank"
              rel="noreferrer noopener"
            >
              Datos Abiertos Colombia, dataset TRM histórico (32sa-8pi3)
            </a>
            {fechaTrm && ` · vigente desde ${fechaTrm}`}
          </span>
        </div>
        <div className="footer-fuente">
          <span className="footer-fuente-label">Requisitos migratorios</span>
          <span>
            <a href="https://www.cancilleria.gov.co" target="_blank" rel="noreferrer noopener">
              Cancillería de Colombia
            </a>{" "}
            y fuentes consulares
          </span>
        </div>
        <div className="footer-fuente">
          <span className="footer-fuente-label">Tarifas aéreas</span>
          <span>
            Estimación curada a mano por ciudad; el pipeline la reemplaza automáticamente cuando hay un
            proveedor de precios de vuelo activo.
          </span>
        </div>
        <div className="footer-fuente">
          <span className="footer-fuente-label">Geometría del mapa</span>
          <span>world.geo.json simplificada</span>
        </div>
      </div>
      <p className="footer-modelo">
        Modelo de costos: vuelo × personas + (alojamiento × habitaciones + gasto personal × personas) × días.
        Una habitación por cada dos personas. Los totales de 30 días aplican −15% por tarifa mensual de
        alojamiento. No incluye seguro de viaje, visas, vacunas ni compras. Cifras de planeación, no
        cotizaciones: verifica precios y requisitos en la fuente oficial antes de comprar.
      </p>
    </footer>
  );
}
