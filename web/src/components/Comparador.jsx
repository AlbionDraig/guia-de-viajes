import { useEffect, useRef, useState } from "react";
import Chart from "chart.js/auto";
import { DESCUENTO_MENSUAL } from "../calc.js";
import { DetalleNivel, TagNivel, TagVisa } from "./Etiquetas.jsx";

const MAX_SUGERENCIAS = 8;

export default function Comparador({
  ciudades,
  shown,
  seleccion,
  onToggle,
  onLimpiar,
  aviso,
  estado,
  motor,
  busqueda,
  onBusquedaChange,
}) {
  const canvasRef = useRef(null);
  const chartRef = useRef(null);
  const inputRef = useRef(null);
  const [abierto, setAbierto] = useState(false);
  const [activo, setActivo] = useState(0);

  const seleccionadas = seleccion.map(n => ciudades.find(d => d.ciudad === n)).filter(Boolean);

  // `shown` ya viene filtrado por `busqueda` (y por nivel/visa/gasto) desde
  // App — este buscador filtra el mapa y la tabla a la vez que arma la
  // lista de candidatos, así que basta con excluir las ya seleccionadas.
  // Sin texto se muestran las primeras, para poder elegir sin escribir.
  const candidatos = shown.filter(d => !seleccion.includes(d.ciudad)).slice(0, MAX_SUGERENCIAS);

  function agregar(nombre) {
    onToggle(nombre);
    onBusquedaChange("");
    setActivo(0);
    inputRef.current?.focus();
  }

  function onKeyDown(e) {
    if (!candidatos.length) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActivo(i => Math.min(i + 1, candidatos.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActivo(i => Math.max(i - 1, 0));
    } else if (e.key === "Enter") {
      e.preventDefault();
      agregar((candidatos[activo] || candidatos[0]).ciudad);
    } else if (e.key === "Escape") {
      setAbierto(false);
    }
  }

  const rows = [
    { s: "Dónde queda" },
    { k: "Zona / estado", g: d => d.zona, cls: "txt" },
    { k: "País", g: d => d.pais, cls: "txt" },
    { s: "Seguridad y entrada" },
    {
      k: "Nivel de alerta",
      g: d => (
        <>
          <TagNivel d={d} />
          <DetalleNivel d={d} />
        </>
      ),
      raw: d => (d.nivel === 0 ? 2.5 : d.nivel),
      low: true,
    },
    { k: "Nota de la zona", g: d => d.nota || "—", cls: "txt" },
    { k: "Entrada", g: d => <TagVisa d={d} />, cls: "txt" },
    { k: "Estadía máxima", g: d => d.estadia, cls: "txt" },
    {
      k: "Trámites del grupo",
      g: d => (d.tarifa ? motor.usd(motor.feeTot(d)) : "Sin costo"),
      raw: motor.feeTot,
      low: true,
    },
    { s: "Costo" },
    { k: "Vuelos", g: d => motor.sh(motor.flyTot(d)), raw: motor.flyTot, low: true },
    {
      k: "Alojamiento por noche",
      g: d => motor.sh(motor.lodge(d) * motor.rooms()),
      raw: d => motor.lodge(d) * motor.rooms(),
      low: true,
    },
    { k: "Gasto diario total", g: d => motor.sh(motor.dayTot(d)), raw: motor.dayTot, low: true },
    { k: "7 días", g: d => motor.sh(motor.t7(d)), raw: motor.t7, low: true },
    { k: "30 días", g: d => motor.sh(motor.t30(d)), raw: motor.t30, low: true },
    { k: "30 días en pesos", g: d => motor.copM(motor.t30(d)), raw: motor.t30, low: true },
    { k: "Días con tu presupuesto", g: d => motor.nday(d) + " días", raw: motor.nday, low: false },
  ];

  function mejorPeor(row) {
    if (!row.raw || seleccionadas.length <= 1) return { best: null, worst: null };
    const v = seleccionadas.map(row.raw);
    const mn = Math.min(...v),
      mx = Math.max(...v);
    if (mn === mx) return { best: null, worst: null };
    return row.low ? { best: mn, worst: mx } : { best: mx, worst: mn };
  }

  // Gotcha 3: el <canvas> solo existe en el DOM si hay selección — el
  // efecto puede correr una vez más con el ref en null en la transición a
  // "sin selección", antes de que ese commit quite el canvas del árbol.
  useEffect(() => {
    if (!canvasRef.current || seleccionadas.length === 0) return undefined;
    if (chartRef.current) chartRef.current.destroy();
    chartRef.current = new Chart(canvasRef.current, {
      type: "bar",
      data: {
        labels: seleccionadas.map(d => d.ciudad),
        datasets: [
          {
            label: "Vuelos",
            data: seleccionadas.map(d => motor.flyTot(d) / motor.div()),
            backgroundColor: "#1B3FB8",
            borderWidth: 0,
          },
          {
            label: "Alojamiento · 30 noches",
            data: seleccionadas.map(
              d => (motor.lodge(d) * motor.rooms() * 30 * DESCUENTO_MENSUAL) / motor.div(),
            ),
            backgroundColor: "#2454E0",
            borderWidth: 0,
          },
          {
            label: "Comida y transporte · 30 días",
            data: seleccionadas.map(d => (motor.pers(d) * motor.N() * 30 * DESCUENTO_MENSUAL) / motor.div()),
            backgroundColor: "#93A5D6",
            borderWidth: 0,
          },
          {
            label: "Trámites",
            data: seleccionadas.map(d => motor.feeTot(d) / motor.div()),
            backgroundColor: "#F59E0B",
            borderWidth: 0,
          },
        ],
      },
      options: {
        maintainAspectRatio: false,
        responsive: true,
        scales: {
          x: { stacked: true, grid: { display: false } },
          y: {
            stacked: true,
            grid: { color: "#E3E7F0" },
            ticks: { callback: v => motor.usd(v) },
            title: {
              display: true,
              text: "USD · un mes" + (estado.modoCifras === "pp" ? " por persona" : " para todo el grupo"),
              font: { size: 10 },
            },
          },
        },
        plugins: {
          legend: { position: "top", labels: { boxWidth: 11, boxHeight: 11 } },
          tooltip: {
            callbacks: {
              label: c => c.dataset.label + ": " + motor.usd(c.parsed.y),
              footer: it => "Total: " + motor.usd(it.reduce((s, i) => s + i.parsed.y, 0)),
            },
          },
        },
      },
    });
    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
        chartRef.current = null;
      }
    };
  }); // sin arreglo de deps a propósito: recalcula en cada render de este
  // componente, igual que la versión vanilla reconstruía el gráfico en
  // cada all() — a esta escala (máx. 4 ciudades) es barato.

  return (
    <section>
      <h2>Comparador</h2>
      <p className="sub">
        Busca una ciudad para verla en el mapa y la tabla, o agrégala aquí mismo a la comparación — hasta
        cuatro a la vez. El mejor valor de cada fila queda en verde y el peor en rojo.
      </p>
      <div className="picker">
        {seleccionadas.length > 0 && (
          <div className="picker-chips">
            {seleccionadas.map(d => (
              <button
                key={d.ciudad}
                type="button"
                className="chip"
                aria-label={`Quitar ${d.ciudad} de la comparación`}
                onClick={() => onToggle(d.ciudad)}
              >
                {d.ciudad}
                <span className="x" aria-hidden="true">
                  ×
                </span>
              </button>
            ))}
          </div>
        )}
        <div className="combo">
          <input
            ref={inputRef}
            type="search"
            role="combobox"
            aria-expanded={abierto && candidatos.length > 0}
            aria-controls="cmp-menu"
            aria-autocomplete="list"
            autoComplete="off"
            placeholder="Buscar ciudad o país…"
            value={busqueda}
            onChange={e => {
              onBusquedaChange(e.target.value);
              setActivo(0);
              setAbierto(true);
            }}
            onFocus={() => setAbierto(true)}
            onBlur={() => setTimeout(() => setAbierto(false), 150)}
            onKeyDown={onKeyDown}
          />
          {abierto && (
            <div className="combo-menu" id="cmp-menu" role="listbox">
              {candidatos.length === 0 ? (
                <div className="combo-empty">Sin resultados</div>
              ) : (
                candidatos.map((d, i) => (
                  <button
                    key={d.ciudad}
                    type="button"
                    className={"combo-item" + (i === activo ? " active" : "")}
                    role="option"
                    aria-selected={i === activo}
                    onMouseEnter={() => setActivo(i)}
                    onClick={() => agregar(d.ciudad)}
                  >
                    <span>{d.ciudad}</span>
                    <small>
                      {d.zona} · {d.pais}
                    </small>
                  </button>
                ))
              )}
            </div>
          )}
        </div>
      </div>
      <p className="hint" aria-live="polite">
        {aviso}
      </p>

      {seleccionadas.length === 0 ? (
        <div className="cmp-empty">
          Ninguna ciudad seleccionada. Toca un punto del mapa, una etiqueta de arriba o una fila de la tabla.
        </div>
      ) : (
        <>
          <button type="button" className="btn-clear" onClick={onLimpiar}>
            Limpiar selección ({seleccionadas.length})
          </button>
          <div className="cmp-wrap">
            <table className="cmp">
              <thead>
                <tr>
                  <th></th>
                  {seleccionadas.map(d => (
                    <th key={d.ciudad}>
                      {d.ciudad}
                      <small>
                        {d.zona} · {d.pais}
                      </small>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((r, i) => {
                  if (r.s) {
                    return (
                      <tr className="sep" key={"sep" + i}>
                        <td colSpan={seleccionadas.length + 1}>{r.s}</td>
                      </tr>
                    );
                  }
                  const { best, worst } = mejorPeor(r);
                  return (
                    <tr key={r.k}>
                      <td>{r.k}</td>
                      {seleccionadas.map(d => {
                        let cl = r.cls || "";
                        if (r.raw && best !== null) {
                          const v = r.raw(d);
                          if (v === best) cl += " best";
                          else if (v === worst) cl += " worst";
                        }
                        return (
                          <td key={d.ciudad} className={cl}>
                            {r.g(d)}
                          </td>
                        );
                      })}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <div className="cmp-chart">
            <div className="cmp-holder">
              <canvas ref={canvasRef} />
            </div>
          </div>
        </>
      )}
    </section>
  );
}
