import { describe, expect, it } from "vitest";
import { FILTROS, defaultState, resumenControles } from "./filtros.js";

describe("FILTROS (estructura)", () => {
  it("cada filtro tiene key única", () => {
    const keys = FILTROS.map(f => f.key);
    expect(new Set(keys).size).toBe(keys.length);
  });

  it("cada filtro tiene al menos 2 opciones", () => {
    FILTROS.forEach(f => expect(f.options.length).toBeGreaterThanOrEqual(2));
  });

  it("el default de cada filtro coincide con el value de alguna opción", () => {
    FILTROS.forEach(f => {
      expect(f.options.some(o => o.value === f.default)).toBe(true);
    });
  });

  it("cada filtro tiene una etiqueta corta para el resumen", () => {
    FILTROS.forEach(f => expect(f.corta?.length).toBeGreaterThan(0));
  });

  it("cada opción tiene value y label", () => {
    FILTROS.forEach(f =>
      f.options.forEach(o => {
        expect(o.value).not.toBeUndefined();
        expect(typeof o.label).toBe("string");
        expect(o.label.length).toBeGreaterThan(0);
      }),
    );
  });
});

describe("defaultState", () => {
  it("arma un objeto con la clave y el default de cada filtro", () => {
    const st = defaultState();
    FILTROS.forEach(f => expect(st[f.key]).toBe(f.default));
  });

  it("tiene exactamente una entrada por filtro", () => {
    expect(Object.keys(defaultState()).length).toBe(FILTROS.length);
  });
});

describe("resumenControles", () => {
  it("resume personas, presupuesto y la opción activa de cada filtro", () => {
    expect(resumenControles({ personas: 1, trm: 3496, presupuesto: 12, estado: defaultState() })).toBe(
      "1 persona · TRM 3.496 · 12 M COP · Cifras: Total del grupo · Alerta: 1 y 2 · Trámite: Todos · Gasto: Medio",
    );
  });

  it("usa plural y coma decimal", () => {
    const estado = { ...defaultState(), modoCifras: "pp", filtroAlerta: 9 };
    expect(resumenControles({ personas: 3, trm: 4120.6, presupuesto: 7.5, estado })).toBe(
      "3 personas · TRM 4.121 · 7,5 M COP · Cifras: Por persona · Alerta: Todo · Trámite: Todos · Gasto: Medio",
    );
  });

  it("omite la TRM mientras no ha cargado", () => {
    const texto = resumenControles({ personas: 1, trm: 0, presupuesto: 12, estado: defaultState() });
    expect(texto).not.toContain("TRM");
    expect(texto.startsWith("1 persona · 12 M COP")).toBe(true);
  });

  it("separa miles también en una TRM de 5 cifras", () => {
    expect(resumenControles({ personas: 1, trm: 12345, presupuesto: 12, estado: {} })).toBe(
      "1 persona · TRM 12.345 · 12 M COP",
    );
  });

  it("omite un filtro cuyo valor no corresponde a ninguna opción", () => {
    const estado = { ...defaultState(), filtroVisa: "desconocido" };
    expect(resumenControles({ personas: 2, trm: 3496, presupuesto: 12, estado })).not.toContain("Trámite");
  });
});
