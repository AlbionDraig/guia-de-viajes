// "y"/"son"/"están" cambian con la cantidad de elementos — útil porque las
// listas de abajo se derivan del catálogo real y pueden crecer o achicarse.
function listaY(arr) {
  if (arr.length === 0) return "ninguno en el catálogo";
  if (arr.length === 1) return arr[0];
  return `${arr.slice(0, -1).join(", ")} y ${arr[arr.length - 1]}`;
}
const ser = n => (n === 1 ? "es" : "son");
const estar = n => (n === 1 ? "está" : "están");

export default function PorQueImporta({ ciudades }) {
  // Deliberadamente acotado a "los estados que tienen ciudad en este
  // catálogo", no a los 32 estados mexicanos reales: el feed automático solo
  // da un nivel por país (ver ciudades.yml), así que cualquier dato por
  // estado que no tenga una ciudad curada en el catálogo no es algo que esta
  // app pueda verificar ni mantener al día — decirlo igual sería quemar un
  // dato de nuevo, solo que en prosa en vez de en código.
  const mexico = ciudades.filter(c => c.pais === "México");
  const estadosEn = nivel => [...new Set(mexico.filter(c => c.nivel === nivel).map(c => c.zona))].sort();
  const nivel4 = estadosEn(4);
  const nivel1 = estadosEn(1);
  const nivel3 = estadosEn(3);

  return (
    <section>
      <h2>Por qué el detalle subnacional importa</h2>
      <div className="grid">
        <div className="note alert">
          <strong>México se califica estado por estado</strong>
          {mexico.length === 0 ? (
            <p>Cargando catálogo…</p>
          ) : (
            <p>
              Es el único país con esta granularidad completa. De los estados mexicanos con ciudad en este
              catálogo, los únicos en nivel 4 {ser(nivel4.length)} {listaY(nivel4)}; los únicos en nivel 1{" "}
              {ser(nivel1.length)} {listaY(nivel1)}.
            </p>
          )}
        </div>
        <div className="note">
          <strong>Nivel 3 con turismo funcionando</strong>
          {mexico.length === 0 ? (
            <p>Cargando catálogo…</p>
          ) : (
            <p>
              {listaY(nivel3)} {estar(nivel3.length)} en nivel 3 en este catálogo, pero Puerto Vallarta, San
              Miguel de Allende y el centro de Monterrey operan con normalidad. La alerta describe el estado
              completo, no la zona turística.
            </p>
          )}
        </div>
        <div className="note">
          <strong>Estados Unidos no se califica a sí mismo</strong>
          <p>
            El Departamento de Estado solo evalúa países extranjeros, así que EE. UU. aparece en gris. Las
            ciudades estadounidenses están aquí por costo y por el trámite de visa, no con un nivel de alerta.
          </p>
        </div>
        <div className="note good">
          <strong>Canadá es nivel 1 en todo el país</strong>
          <p>
            No hay diferencia por provincia. Toronto, Montreal, Vancouver y Calgary comparten la misma
            calificación; lo que cambia entre ellas es el costo, y bastante.
          </p>
        </div>
        <div className="note alert">
          <strong>Otras zonas excluidas dentro de países seguros</strong>
          <p>
            La alerta nacional suele traer excepciones: la costa y Guayaquil en Ecuador, el VRAEM y la
            frontera con Colombia en Perú, Mindanao en Filipinas, Papúa en Indonesia, el sureste de Turquía y
            las favelas de Río están señalados aparte, con niveles más altos.
          </p>
        </div>
        <div className="note">
          <strong>Cómo leer el color del punto</strong>
          <p>
            Cada ciudad lleva el nivel de su zona, no el promedio del país. Mérida en verde, Cancún en ámbar,
            Puerto Vallarta en rojo y Mazatlán en vino son todos México.
          </p>
        </div>
      </div>
    </section>
  );
}
