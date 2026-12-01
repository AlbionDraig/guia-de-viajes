import { Fragment } from "react";
import { DetalleNivel, DetalleVisa, TagNivel, TagVisa } from "./Etiquetas.jsx";
import { NCOLD } from "../constantes.js";

const REGIONES = [
  "Sudamérica",
  "Centroamérica y Caribe",
  "Norteamérica",
  "Europa",
  "Asia y Pacífico",
  "África",
];

function FilaCiudad({ d, seleccionada, onToggle, motor }) {
  return (
    <tr
      tabIndex={0}
      role="button"
      aria-pressed={seleccionada}
      aria-label={"Agregar " + d.ciudad + " al comparador"}
      className={seleccionada ? "on" : undefined}
      onClick={() => onToggle(d.ciudad)}
      onKeyDown={e => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onToggle(d.ciudad);
        }
      }}
    >
      <td className="tl">
        <b>{d.ciudad}</b>
      </td>
      <td className="tl">
        <span className="zn">
          {d.zona} · {d.pais}
        </span>
      </td>
      <td className="tl celda-etiqueta">
        <TagNivel d={d} />
        <DetalleNivel d={d} />
      </td>
      <td className="tl celda-etiqueta">
        <TagVisa d={d} compacta />
        <DetalleVisa d={d} />
      </td>
      <td>{motor.sh(motor.flyTot(d))}</td>
      <td>{motor.sh(motor.dayTot(d))}</td>
      <td>{motor.sh(motor.t7(d))}</td>
      <td style={{ fontWeight: 600 }}>{motor.sh(motor.t30(d))}</td>
      <td className="cop">{motor.copM(motor.t30(d))}</td>
      <td style={{ fontWeight: 600, color: NCOLD[d.nivel] }}>{motor.nday(d)}</td>
    </tr>
  );
}

export default function TablaCiudades({ shown, seleccion, onToggle, motor, cargando }) {
  const celdaMensaje = texto => (
    <tr>
      <td colSpan={10} style={{ textAlign: "center", padding: 24, color: "var(--ink-soft)" }}>
        {texto}
      </td>
    </tr>
  );

  return (
    <section>
      <h2>Todas las ciudades</h2>
      <p className="sub">
        Toca una fila para sumarla al comparador. La columna de zona muestra el estado, provincia o región
        cuya alerta aplica.
      </p>
      <div className="scroll">
        <table className="big" id="tbl">
          <thead>
            <tr>
              <th className="tl">Ciudad</th>
              <th className="tl">Zona</th>
              <th className="tl">Alerta</th>
              <th className="tl">Entrada</th>
              <th>Vuelos</th>
              <th>Por día</th>
              <th>7 días</th>
              <th>30 días</th>
              <th>30 d · COP</th>
              <th>Días</th>
            </tr>
          </thead>
          <tbody>
            {cargando
              ? celdaMensaje("Cargando ciudades…")
              : shown.length === 0
                ? celdaMensaje(
                    "Ningún resultado con estos filtros. Probá quitar el filtro de nivel de alerta o de entrada.",
                  )
                : REGIONES.map(region => {
                    const filas = shown
                      .filter(d => d.region === region)
                      .sort((a, z) => motor.t30(a) - motor.t30(z));
                    if (!filas.length) return null;
                    return (
                      <Fragment key={region}>
                        <tr className="region">
                          <td colSpan={10}>{region}</td>
                        </tr>
                        {filas.map(d => (
                          <FilaCiudad
                            key={d.ciudad}
                            d={d}
                            seleccionada={seleccion.includes(d.ciudad)}
                            onToggle={onToggle}
                            motor={motor}
                          />
                        ))}
                      </Fragment>
                    );
                  })}
          </tbody>
        </table>
      </div>
    </section>
  );
}
