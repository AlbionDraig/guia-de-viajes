// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { DetalleVisa, TagNivel, TagVisa } from "./Etiquetas.jsx";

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
    const { container } = render(<Compacta d={orlando} />);
    const corta = screen.getByText("Visa B1/B2");
    expect(corta).toHaveClass("tag");
    const completo = screen.getByText(TEXTO_USA);
    expect(completo).toHaveClass("tag-detalle");
    expect(completo).toBeVisible();
    expect(completo).not.toHaveAttribute("aria-hidden");
    // El texto accesible de la tarjeta contiene el trámite completo.
    expect(container).toHaveTextContent(TEXTO_USA);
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
