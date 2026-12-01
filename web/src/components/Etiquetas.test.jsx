// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { DetalleNivel, DetalleVisa, TagNivel, TagVisa } from "./Etiquetas.jsx";

const TEXTO_USA =
  "Visa B1/B2 (MRV); un cargo adicional de USD 250 'Visa Integrity Fee' está aprobado por ley pero aún no se cobra en la mayoría de consulados";

const orlando = {
  ciudad: "Orlando",
  iso3: "USA",
  nivel: 0,
  nivel_origen: "manual",
  visa: "visa",
  visa_texto: TEXTO_USA,
};

// Sin `globals` de Vitest, Testing Library no limpia el DOM sola entre tests.
afterEach(cleanup);

// Lo mismo que pinta la tarjeta del mapa y la fila de la tabla.
function Compacta({ d }) {
  return (
    <div>
      <TagNivel d={d} />
      <TagVisa d={d} compacta />
      <DetalleNivel d={d} />
      <DetalleVisa d={d} />
    </div>
  );
}

describe("TagVisa", () => {
  it("completa: muestra el texto entero en la etiqueta", () => {
    render(<TagVisa d={orlando} />);
    expect(screen.getByText(TEXTO_USA)).toHaveClass("tag", "t3");
  });

  it("compacta: etiqueta corta y el texto completo visible debajo, sin perder nada", () => {
    const TEXTO_CAN = "Visa TRV (CAD 100) + biométricos (CAD 85) = CAD 185; sin eTA para colombianos";
    const d = { ...orlando, nivel: 1, iso3: "CAN", visa_texto: TEXTO_CAN };
    const { container } = render(<Compacta d={d} />);
    expect(screen.getByText("Visa TRV")).toHaveClass("tag", "t3");
    expect(container).not.toHaveTextContent("con salvedad");
    const completo = screen.getByText(TEXTO_CAN);
    expect(completo).toHaveClass("tag-detalle");
    expect(completo).not.toHaveClass("tag-salvedad");
    expect(completo).toBeVisible();
    expect(completo).not.toHaveAttribute("aria-hidden");
    // El texto accesible de la tarjeta contiene el trámite completo.
    expect(container).toHaveTextContent(TEXTO_CAN);
  });

  it("compacta con detalle: el lector de pantalla no lee dos veces el inicio", () => {
    render(<Compacta d={orlando} />);
    const etiqueta = screen.getByText(/Visa B1\/B2 · con salvedad/);
    expect(etiqueta).toHaveAttribute("aria-hidden", "true");
    // Lo que sí queda en el árbol accesible es el texto completo.
    expect(screen.getByText(TEXTO_USA)).not.toHaveAttribute("aria-hidden");
  });

  it("compacta sin detalle: la etiqueta sí queda para el lector de pantalla", () => {
    render(<TagVisa d={{ visa: "free", visa_texto: "Schengen" }} compacta />);
    expect(screen.getByText("Schengen")).not.toHaveAttribute("aria-hidden");
  });

  it("Castries: 'Sin visa' sin confirmar no queda como una certeza en verde", () => {
    const castries = {
      ...orlando,
      nivel: 2,
      iso3: "LCA",
      visa: "free",
      visa_texto:
        "Sin visa (sin confirmar del todo: una fuente secundaria sugiere que sí podría exigir visa; el PDF oficial del consulado no se pudo leer)",
    };
    render(<Compacta d={castries} />);
    expect(screen.getByText("⚠ Sin visa · con salvedad")).toHaveClass("tag", "t1");
    expect(screen.getByText(/sin confirmar del todo/)).toHaveClass("tag-detalle", "tag-salvedad");
  });

  it("Seúl: la exención con fecha de vencimiento se marca como salvedad", () => {
    const seul = {
      ...orlando,
      nivel: 1,
      iso3: "KOR",
      visa: "free",
      visa_texto:
        "Sin visa; Colombia está exenta de K-ETA hasta el 2026-12-31 (después, podría volver a costar ~USD 8)",
    };
    render(<Compacta d={seul} />);
    expect(screen.getByText("⚠ Sin visa · con salvedad")).toBeInTheDocument();
    expect(screen.getByText(/hasta el 2026-12-31/)).toBeVisible();
  });

  it("compacta sin matices: no repite el texto", () => {
    const d = { ...orlando, nivel: 1, iso3: "ESP", visa: "free", visa_texto: "Schengen" };
    render(<Compacta d={d} />);
    expect(screen.getAllByText("Schengen")).toHaveLength(1);
  });

  it("tipo desconocido ('verificar'): clase de advertencia, no 'undefined'", () => {
    render(<TagVisa d={{ visa: "verificar", visa_texto: "Verificar" }} />);
    expect(screen.getByText("Verificar").className).toBe("tag t3b");
  });
});

describe("nivel 0", () => {
  it("EE. UU.: dice 'Sin nivel oficial' y explica por qué", () => {
    render(<Compacta d={orlando} />);
    expect(screen.getByText("Sin nivel oficial")).toHaveClass("tag", "tx");
    expect(
      screen.getByText("El Departamento de Estado de EE. UU. no califica a su propio país."),
    ).toBeVisible();
  });

  it("otro país con nivel 0: texto genérico, sin mencionar a EE. UU.", () => {
    const d = { ...orlando, iso3: "XYZ", nivel_origen: "manual" };
    const { container } = render(<Compacta d={d} />);
    expect(screen.getByText("Sin nivel oficial")).toBeInTheDocument();
    expect(screen.getByText("No hay un nivel de alerta oficial publicado para este destino.")).toBeVisible();
    expect(container).not.toHaveTextContent("Departamento de Estado");
  });

  it("niveles 1 a 4: sin explicación extra", () => {
    const { container } = render(<DetalleNivel d={{ nivel: 2, iso3: "MEX" }} />);
    expect(container).toBeEmptyDOMElement();
    render(<TagNivel d={{ nivel: 2 }} />);
    expect(screen.getByText("Nivel 2")).toHaveClass("tag", "t2");
  });
});
