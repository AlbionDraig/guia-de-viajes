import { describe, expect, it } from "vitest";
import {
  VISA_CORTA_MAX,
  explicacionNivel,
  visaCorta,
  visaTieneDetalle,
  visaTieneSalvedad,
} from "./textos.js";

const USA =
  "Visa B1/B2 (MRV); un cargo adicional de USD 250 'Visa Integrity Fee' está aprobado por ley pero aún no se cobra en la mayoría de consulados";

describe("visaCorta", () => {
  it("corta antes del primer paréntesis, punto y coma o dos puntos", () => {
    expect(visaCorta(USA)).toBe("Visa B1/B2");
    expect(visaCorta("Sin visa; Colombia está exenta de K-ETA")).toBe("Sin visa");
    expect(visaCorta("Visitor visa (no elegible para NZeTA): NZD 441")).toBe("Visitor visa");
    expect(visaCorta("Sin visa + FMM (incluida en el tiquete)")).toBe("Sin visa + FMM");
  });

  it("deja igual un texto corto sin matices", () => {
    expect(visaCorta("Sin visa · cédula")).toBe("Sin visa · cédula");
    expect(visaCorta("  Schengen ")).toBe("Schengen");
  });

  it("quita conectores sueltos al final del corte", () => {
    expect(visaCorta("Visa TRV + (CAD 100)")).toBe("Visa TRV");
  });

  it("acorta en un espacio, con elipsis, si el prefijo sigue siendo largo", () => {
    const largo = "Visa consular de turismo con entrevista presencial obligatoria";
    const corta = visaCorta(largo);
    expect(corta.length).toBeLessThanOrEqual(VISA_CORTA_MAX);
    expect(corta.endsWith("…")).toBe(true);
    expect(largo.startsWith(corta.slice(0, -1))).toBe(true);
  });

  it("acorta a la fuerza una sola palabra larga", () => {
    expect(visaCorta("a".repeat(40), 10)).toBe("a".repeat(9) + "…");
  });

  it("tolera texto vacío o ausente", () => {
    expect(visaCorta(undefined)).toBe("");
    expect(visaCorta("")).toBe("");
  });

  it("no corta en un paréntesis inicial", () => {
    expect(visaCorta("(provisional) Sin visa")).toBe("(provisional) Sin visa");
  });
});

describe("visaTieneDetalle", () => {
  it("es verdadero solo si la versión corta omite algo", () => {
    expect(visaTieneDetalle(USA)).toBe(true);
    expect(visaTieneDetalle("Sin visa")).toBe(false);
    expect(visaTieneDetalle(undefined)).toBe(false);
  });
});

describe("visaTieneSalvedad", () => {
  // Textos reales de data/entradas.yml.
  const CASTRIES =
    "Sin visa (sin confirmar del todo: una fuente secundaria sugiere que sí podría exigir visa; el PDF oficial del consulado no se pudo leer)";
  const SEUL =
    "Sin visa; Colombia está exenta de K-ETA hasta el 2026-12-31 (después, podría volver a costar ~USD 8)";
  const TAILANDIA = "e-Visa obligatoria (la exención de 60 días sin visa venció el 2026-09-15)";
  const SUDAFRICA =
    "Visa de visitante (ZAR 425 + tarifa VFS; el monto exacto por reciprocidad para Colombia necesita confirmarse en el consulado)";

  it("detecta salvedades reales en la parte que la versión corta omite", () => {
    for (const t of [CASTRIES, SEUL, TAILANDIA, SUDAFRICA, USA]) expect(visaTieneSalvedad(t)).toBe(true);
  });

  it("no cambia la versión corta: los casos con salvedad siguen acortando igual", () => {
    expect(visaCorta(CASTRIES)).toBe("Sin visa");
    expect(visaCorta(SEUL)).toBe("Sin visa");
  });

  it("los matices normales (tarifas, formularios) no son salvedad", () => {
    expect(
      visaTieneSalvedad("Visa TRV (CAD 100) + biométricos (CAD 85) = CAD 185; sin eTA para colombianos"),
    ).toBe(false);
    expect(visaTieneSalvedad("Sin visa + FMM (incluida en el tiquete si llegas por avión)")).toBe(false);
    expect(visaTieneSalvedad("e-visa de entrada única (subió de USD 25 a 30 en abr. 2026)")).toBe(false);
    expect(visaTieneSalvedad("Schengen")).toBe(false);
    expect(visaTieneSalvedad(undefined)).toBe(false);
  });

  it("solo mira lo omitido: una salvedad dentro de la versión corta ya está a la vista", () => {
    expect(visaTieneSalvedad("Exención temporal")).toBe(false);
  });

  it("con la elipsis, mira lo que viene después del corte", () => {
    expect(visaTieneSalvedad("Visa consular de turismo con entrevista temporal obligatoria")).toBe(true);
  });
});

describe("explicacionNivel", () => {
  it("no explica los niveles 1 a 4", () => {
    expect(explicacionNivel({ nivel: 2, iso3: "MEX" })).toBeNull();
  });

  it("explica que EE. UU. no se califica a sí mismo", () => {
    expect(explicacionNivel({ nivel: 0, iso3: "USA", nivel_origen: "manual" })).toMatch(
      /Departamento de Estado de EE\. UU\. no califica a su propio país/,
    );
  });

  it("distingue la falta de dato y de respaldo", () => {
    expect(explicacionNivel({ nivel: 0, iso3: "XYZ", nivel_origen: "respaldo" })).toMatch(
      /no hay un nivel curado/,
    );
  });

  it("usa un texto genérico en otros casos", () => {
    expect(explicacionNivel({ nivel: 0, iso3: "XYZ", nivel_origen: "manual" })).toBe(
      "No hay un nivel de alerta oficial publicado para este destino.",
    );
  });
});
