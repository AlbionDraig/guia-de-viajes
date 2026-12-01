import { describe, expect, it } from "vitest";
import { posicionTarjeta } from "./posicion.js";

const marco = { anchoMarco: 1000, altoMarco: 500 };

describe("posicionTarjeta", () => {
  it("abajo a la derecha del puntero cuando cabe", () => {
    expect(posicionTarjeta({ px: 100, py: 100, ancho: 290, alto: 200, ...marco })).toEqual({
      x: 114,
      y: 114,
    });
  });

  it("pasa al otro lado del puntero si no cabe", () => {
    expect(posicionTarjeta({ px: 900, py: 400, ancho: 290, alto: 200, ...marco })).toEqual({
      x: 596,
      y: 186,
    });
  });

  it("una tarjeta alta nunca se sale por abajo ni por arriba", () => {
    const { y } = posicionTarjeta({ px: 500, py: 250, ancho: 290, alto: 380, ...marco });
    expect(y).toBeGreaterThanOrEqual(4);
    expect(y + 380).toBeLessThanOrEqual(496);
  });

  it("si la tarjeta es más grande que el marco, queda pegada al margen superior/izquierdo", () => {
    expect(
      posicionTarjeta({ px: 10, py: 10, ancho: 400, alto: 600, anchoMarco: 375, altoMarco: 380 }),
    ).toEqual({
      x: 4,
      y: 4,
    });
  });
});
