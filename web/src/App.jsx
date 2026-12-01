import { useEffect, useMemo, useState } from "react";
import * as calc from "./calc.js";
import { defaultState, resumenControles } from "./filtros.js";
import Cover from "./components/Cover.jsx";
import ErrorBanner from "./components/ErrorBanner.jsx";
import Controles from "./components/Controles.jsx";
import Mapa from "./components/Mapa.jsx";
import Comparador from "./components/Comparador.jsx";
import TablaCiudades from "./components/TablaCiudades.jsx";
import ComoFunciona from "./components/ComoFunciona.jsx";
import PorQueImporta from "./components/PorQueImporta.jsx";
import Footer from "./components/Footer.jsx";

const PESTANAS = [
  { id: "mapa", label: "Mapa" },
  { id: "comparador", label: "Comparador" },
  { id: "tabla", label: "Todas las ciudades" },
];

export default function App() {
  const [pestana, setPestana] = useState("mapa");
  const [ciudades, setCiudades] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [errorMsg, setErrorMsg] = useState("");

  const [busqueda, setBusqueda] = useState("");
  const [ppl, setPpl] = useState("1");
  const [trm, setTrm] = useState("");
  const [bud, setBud] = useState("12");
  const [estado, setEstado] = useState(defaultState());
  const [seleccion, setSeleccion] = useState([]);
  const [avisoSeleccion, setAvisoSeleccion] = useState("");
  const [fuentes, setFuentes] = useState({});
  const [trmVigencia, setTrmVigencia] = useState("");
  const [nivelesPais, setNivelesPais] = useState({});

  useEffect(() => {
    let cancelado = false;
    (async () => {
      try {
        const resp = await fetch("./datos.json");
        const doc = await resp.json();
        if (cancelado) return;
        setTrm(String(Math.round(doc.trm)));
        setCiudades(doc.ciudades.map(c => ({ ...c, nota: c.nota || "" })));
        setFuentes(doc.fuentes || {});
        setTrmVigencia(doc.trm_vigencia || "");
        setNivelesPais(doc.niveles_pais || {});
      } catch (err) {
        if (cancelado) return;
        console.error(err);
        setErrorMsg("Verifica tu conexión e intenta recargar la página.");
      } finally {
        if (!cancelado) setCargando(false);
      }
    })();
    return () => {
      cancelado = true;
    };
  }, []);

  // ================= MOTOR DE CÁLCULO =================
  // Mismos accesores que la versión vanilla (N(), trm(), budVal()): el
  // valor "en bruto" vive en el input (string), se interpreta al leerlo.
  const N = () => Math.max(1, Math.min(10, Math.round(parseFloat(ppl) || 1)));
  // Sin valor de respaldo mágico: mientras el fetch no resuelve, ciudades (y
  // por tanto shown/catalogoVisible) están vacíos, así que no hay ninguna
  // cifra visible que calcular con un TRM todavía en 0.
  const trmNum = () => parseFloat(trm) || 0;
  const budNum = () => parseFloat(bud) || 12;
  const rooms = () => calc.rooms(N());
  const lodge = d => calc.lodge(d, estado.nivelGasto);
  const pers = d => calc.pers(d, estado.nivelGasto);
  const dayTot = d => calc.dayTot(d, estado.nivelGasto, N());
  const flyTot = d => calc.flyTot(d, N());
  const feeTot = d => calc.feeTot(d, N());
  const t7 = d => calc.t7(d, estado.nivelGasto, N());
  const t30 = d => calc.t30(d, estado.nivelGasto, N());
  const nday = d => calc.nday(d, estado.nivelGasto, N(), budNum(), trmNum());
  const div = () => (estado.modoCifras === "pp" ? N() : 1);
  const usd = calc.usd;
  const sh = n => usd(n / div());
  const copM = u => "$" + (((u / div()) * trmNum()) / 1e6).toFixed(2).replace(".", ",") + " M";
  const pass = d => calc.pass(d, { saf: estado.filtroAlerta, vis: estado.filtroVisa, busqueda });
  // Igual que `pass`, pero sin el texto de búsqueda — el mapa y la tabla son
  // para explorar/ubicar el catálogo (filtrado solo por nivel/visa/gasto),
  // no para acotarse por lo que se está escribiendo en el buscador del
  // comparador. Ese buscador sigue sirviendo para encontrar-y-agregar; las
  // ciudades ya seleccionadas se distinguen con resaltado, no con filtro.
  const passSinTexto = d => calc.pass(d, { saf: estado.filtroAlerta, vis: estado.filtroVisa });

  // Candidatos para las sugerencias del buscador del comparador — el único
  // lugar que sí debe acotarse por el texto escrito.
  const shown = useMemo(() => ciudades.filter(pass), [ciudades, estado, busqueda]); // eslint-disable-line react-hooks/exhaustive-deps

  // Catálogo que muestran el mapa y "Todas las ciudades": mismas ciudades
  // para ambos, independiente de `busqueda`.
  const catalogoVisible = useMemo(() => ciudades.filter(passSinTexto), [ciudades, estado]); // eslint-disable-line react-hooks/exhaustive-deps

  const motor = {
    N,
    trmNum,
    budNum,
    rooms,
    lodge,
    pers,
    dayTot,
    flyTot,
    feeTot,
    t7,
    t30,
    nday,
    div,
    usd,
    sh,
    copM,
  };

  function alTogglear(nombre) {
    setSeleccion(prev => {
      const i = prev.indexOf(nombre);
      if (i >= 0) {
        setAvisoSeleccion("");
        return prev.filter(n => n !== nombre);
      }
      if (prev.length >= 4) {
        const [botada, ...resto] = prev;
        setAvisoSeleccion(`Máximo 4 ciudades — se quitó ${botada} para agregar ${nombre}.`);
        return [...resto, nombre];
      }
      setAvisoSeleccion("");
      return [...prev, nombre];
    });
  }

  function limpiarSeleccion() {
    setSeleccion([]);
    setAvisoSeleccion("");
  }

  function restablecerFiltros() {
    setEstado(defaultState());
    setBusqueda("");
    setAvisoSeleccion("");
  }

  const n = N();
  const r = rooms();
  const partyLineTexto =
    n === 1
      ? "Un viajero · una habitación · el vuelo se paga una vez."
      : `${n} personas · ${r} habitación${r > 1 ? "es" : ""} · ${n} tiquete${n > 1 ? "s" : ""}. El alojamiento se divide, la comida y el transporte no. Las cifras se muestran ${estado.modoCifras === "pp" ? "por persona" : "como total del grupo"}.`;

  const conteo = cargando ? "Cargando…" : `${catalogoVisible.length} de ${ciudades.length} ciudades`;

  return (
    <>
      <Cover ciudades={ciudades} />
      <div className="wrap">
        <ErrorBanner mensaje={errorMsg} />

        {/* La barra de filtros queda pegada arriba solo mientras se recorre
            esta zona (filtros + pestañas + paneles) — .controls es sticky
            relativo a ESTE contenedor, no a toda la página. Si estuviera
            pegado a .wrap directamente, seguiría flotando encima de "Cómo
            funciona"/"Por qué importa" más abajo, tapando ese contenido. */}
        <div className="area-pestanas">
          <Controles
            ppl={ppl}
            onPplChange={setPpl}
            trm={trm}
            onTrmChange={setTrm}
            bud={bud}
            onBudChange={setBud}
            estado={estado}
            onFiltroChange={(k, v) => setEstado(e => ({ ...e, [k]: v }))}
            onReset={restablecerFiltros}
            conteo={conteo}
            resumen={resumenControles({ personas: n, trm: trmNum(), presupuesto: budNum(), estado })}
          />

          <div className="partyline">{partyLineTexto}</div>

          <div className="tabbar" role="tablist" aria-label="Secciones">
            {PESTANAS.map(p => (
              <button
                key={p.id}
                type="button"
                role="tab"
                aria-selected={pestana === p.id}
                className={pestana === p.id ? "on" : undefined}
                onClick={() => setPestana(p.id)}
              >
                {p.label}
              </button>
            ))}
          </div>

          {/* Cada panel se oculta con CSS (no se desmonta) para no perder el
              estado propio al cambiar de pestaña — la posición/zoom del
              mapa, por ejemplo, se resetearía si se desmontara y volviera a
              montar. */}
          <div role="tabpanel" hidden={pestana !== "mapa"}>
            <Mapa
              shown={catalogoVisible}
              seleccion={seleccion}
              onToggle={alTogglear}
              motor={motor}
              nivelesPais={nivelesPais}
            />
          </div>

          <div role="tabpanel" hidden={pestana !== "comparador"}>
            <Comparador
              ciudades={ciudades}
              shown={shown}
              seleccion={seleccion}
              onToggle={alTogglear}
              onLimpiar={limpiarSeleccion}
              aviso={avisoSeleccion}
              estado={estado}
              motor={motor}
              busqueda={busqueda}
              onBusquedaChange={setBusqueda}
            />
          </div>

          <div role="tabpanel" hidden={pestana !== "tabla"}>
            <TablaCiudades
              shown={catalogoVisible}
              seleccion={seleccion}
              onToggle={alTogglear}
              motor={motor}
              cargando={cargando}
            />
          </div>
        </div>

        <ComoFunciona ciudades={ciudades} />
        <PorQueImporta ciudades={ciudades} />
      </div>
      <Footer fuentes={fuentes} trmVigencia={trmVigencia} />
    </>
  );
}
