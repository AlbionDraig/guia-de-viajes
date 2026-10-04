export default function ErrorBanner({ mensaje }) {
  if (!mensaje) return null;
  return (
    <div className="note alert" style={{ margin: "0 0 26px" }}>
      <strong>No se pudieron cargar los datos.</strong>
      <p>{mensaje}</p>
    </div>
  );
}
