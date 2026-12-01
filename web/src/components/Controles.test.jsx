// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Controles from "./Controles.jsx";
import { defaultState } from "../filtros.js";

// Sin globals de Vitest, Testing Library no limpia sola entre tests.
afterEach(cleanup);

function montar(props = {}) {
  const onReset = vi.fn();
  const onFiltroChange = vi.fn();
  render(
    <Controles
      ppl="1"
      onPplChange={() => {}}
      trm="3496"
      onTrmChange={() => {}}
      bud="12"
      onBudChange={() => {}}
      estado={defaultState()}
      onFiltroChange={onFiltroChange}
      onReset={onReset}
      conteo="180 de 191 ciudades"
      resumen="1 persona · 12 M COP"
      {...props}
    />,
  );
  return { onReset, onFiltroChange, boton: screen.getByRole("button", { name: /filtros/i }) };
}

describe("<Controles> plegable", () => {
  it("arranca cerrado, con conteo y resumen visibles en la barra", () => {
    const { boton } = montar();
    expect(boton).toHaveAttribute("aria-expanded", "false");
    expect(screen.getByLabelText("Personas")).not.toBeVisible();
    expect(screen.getByText("180 de 191 ciudades")).toBeVisible();
    expect(boton).toHaveAccessibleDescription("1 persona · 12 M COP");
  });

  it("el resumen se anuncia una sola vez: como descripción del botón", () => {
    const { boton } = montar();
    const resumen = document.getElementById(boton.getAttribute("aria-describedby"));
    expect(resumen).toHaveAttribute("aria-hidden", "true");
    expect(boton).toHaveAccessibleDescription("1 persona · 12 M COP");
  });

  it("el botón controla el cuerpo por aria-controls", () => {
    const { boton } = montar();
    const cuerpo = document.getElementById(boton.getAttribute("aria-controls"));
    expect(cuerpo).not.toBeNull();
    expect(cuerpo).not.toBeVisible();
  });

  it("al abrir muestra todos los controles con su etiqueta", async () => {
    const user = userEvent.setup();
    const { boton } = montar();
    await user.click(boton);
    expect(boton).toHaveAttribute("aria-expanded", "true");
    expect(boton).toHaveTextContent("Ocultar filtros");
    for (const nombre of ["Personas", "TRM · pesos por dólar", "Presupuesto total · millones COP"]) {
      expect(screen.getByLabelText(nombre)).toBeVisible();
    }
    expect(screen.getByRole("button", { name: "Por persona" })).toBeVisible();
    expect(screen.getByRole("button", { name: "Restablecer filtros" })).toBeVisible();
  });

  it("los controles de adentro siguen funcionando", async () => {
    const user = userEvent.setup();
    const { boton, onReset, onFiltroChange } = montar();
    await user.click(boton);
    await user.click(screen.getByRole("button", { name: "Sin visa" }));
    expect(onFiltroChange).toHaveBeenCalledWith("filtroVisa", "free");
    await user.click(screen.getByRole("button", { name: "Restablecer filtros" }));
    expect(onReset).toHaveBeenCalledOnce();
  });

  it("Escape desde un control de adentro cierra y devuelve el foco al botón", async () => {
    const user = userEvent.setup();
    const { boton } = montar();
    await user.click(boton);
    await user.click(screen.getByLabelText("Personas"));
    await user.keyboard("{Escape}");
    expect(boton).toHaveAttribute("aria-expanded", "false");
    expect(boton).toHaveFocus();
  });

  it("se abre y se cierra con el teclado", async () => {
    const user = userEvent.setup();
    const { boton } = montar();
    await user.tab();
    expect(boton).toHaveFocus();
    await user.keyboard("{Enter}");
    expect(boton).toHaveAttribute("aria-expanded", "true");
    await user.tab();
    expect(screen.getByLabelText("Personas")).toHaveFocus();
    await user.keyboard("{Escape}");
    await user.keyboard(" ");
    expect(boton).toHaveAttribute("aria-expanded", "true");
  });

  it("sin resumen no deja un aria-describedby colgando", () => {
    const { boton } = montar({ resumen: "" });
    expect(boton).not.toHaveAttribute("aria-describedby");
  });
});
