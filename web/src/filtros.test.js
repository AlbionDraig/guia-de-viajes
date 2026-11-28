import { describe, expect, it } from "vitest";
import { FILTROS, defaultState } from "./filtros.js";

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
