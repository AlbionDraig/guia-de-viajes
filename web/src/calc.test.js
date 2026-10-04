import { describe, expect, it } from "vitest";
import { budUSD, dayTot, feeTot, flyTot, nday, pass, pers, lodge, rooms, t30, t7, usd } from "./calc.js";

// Ciudad de prueba: vuelo/alojamiento/gasto personal ficticios, con los
// mismos nombres de campo que produce build.py en datos.json.
const ciudad = {
  nivel: 2, visa: "form", nota: "",
  vuelo: 300,           // vuelo por persona (USD)
  aloj_med: 80, aloj_eco: 40,   // alojamiento por habitación/noche: medio, económico
  pers_med: 60, pers_eco: 30,   // gasto personal por día: medio, económico
  tarifa: 50,           // tarifa de visa por persona
};

describe("rooms", () => {
  it("comparte habitación cada 2 personas, redondeando hacia arriba", () => {
    expect(rooms(1)).toBe(1);
    expect(rooms(2)).toBe(1);
    expect(rooms(3)).toBe(2);
    expect(rooms(4)).toBe(2);
    expect(rooms(5)).toBe(3);
  });
});

describe("lodge / pers", () => {
  it("eligen el campo económico o medio según el nivel de gasto", () => {
    expect(lodge(ciudad, "m")).toBe(80);
    expect(lodge(ciudad, "e")).toBe(40);
    expect(pers(ciudad, "m")).toBe(60);
    expect(pers(ciudad, "e")).toBe(30);
  });
});

describe("dayTot", () => {
  it("multiplica alojamiento por habitación y gasto personal por persona", () => {
    // 2 personas -> 1 habitación: 80*1 + 60*2 = 200
    expect(dayTot(ciudad, "m", 2)).toBe(200);
    // 3 personas -> 2 habitaciones: 80*2 + 60*3 = 340
    expect(dayTot(ciudad, "m", 3)).toBe(340);
    // nivel económico: 40*1 + 30*2 = 100
    expect(dayTot(ciudad, "e", 2)).toBe(100);
  });

  it("el tercer viajero sube el costo más que el segundo (habitación nueva)", () => {
    const subeCon2 = dayTot(ciudad, "m", 2) - dayTot(ciudad, "m", 1);
    const subeCon3 = dayTot(ciudad, "m", 3) - dayTot(ciudad, "m", 2);
    expect(subeCon3).toBeGreaterThan(subeCon2);
  });
});

describe("flyTot / feeTot", () => {
  it("se multiplican linealmente por persona, sin compartirse", () => {
    expect(flyTot(ciudad, 1)).toBe(300);
    expect(flyTot(ciudad, 4)).toBe(1200);
    expect(feeTot(ciudad, 4)).toBe(200);
  });
});

describe("t7 / t30", () => {
  it("t7 es vuelo + 7 días de gasto diario", () => {
    // flyTot(600) + 7*dayTot(200) = 2000
    expect(t7(ciudad, "m", 2)).toBe(2000);
  });

  it("t30 aplica -15% de descuento por tarifa mensual de alojamiento", () => {
    // flyTot(600) + 30*dayTot(200)*0.85 = 5700
    expect(t30(ciudad, "m", 2)).toBeCloseTo(5700, 6);
  });
});

describe("budUSD / nday", () => {
  it("convierte el presupuesto de millones de COP a USD con la TRM", () => {
    expect(budUSD(12, 3000)).toBe(4000);
  });

  it("calcula cuántos días alcanza el presupuesto tras pagar el vuelo", () => {
    // budUSD=4000, flyTot=600 -> 3400 disponibles / (200*0.9) = 18.88 -> 18
    expect(nday(ciudad, "m", 2, 12, 3000)).toBe(18);
  });

  it("nunca da días negativos cuando el presupuesto no cubre ni el vuelo", () => {
    expect(nday(ciudad, "m", 2, 0.1, 3000)).toBe(0);
  });
});

describe("usd", () => {
  it("formatea en pesos con separador de miles es-CO y redondea", () => {
    expect(usd(1234567)).toBe("$1.234.567");
    expect(usd(999.6)).toBe("$1.000");
    expect(usd(0)).toBe("$0");
  });
});

describe("pass", () => {
  it("saf=1 deja pasar solo nivel 1", () => {
    expect(pass({ nivel: 1, visa: "free" }, { saf: 1, vis: "all" })).toBe(true);
    expect(pass({ nivel: 2, visa: "free" }, { saf: 1, vis: "all" })).toBe(false);
  });

  it("saf=2 deja pasar niveles 1, 2 y sin nivel (0)", () => {
    expect(pass({ nivel: 0, visa: "free" }, { saf: 2, vis: "all" })).toBe(true);
    expect(pass({ nivel: 2, visa: "free" }, { saf: 2, vis: "all" })).toBe(true);
    expect(pass({ nivel: 3, visa: "free" }, { saf: 2, vis: "all" })).toBe(false);
  });

  it("saf=3 excluye solo nivel 4", () => {
    expect(pass({ nivel: 3, visa: "free" }, { saf: 3, vis: "all" })).toBe(true);
    expect(pass({ nivel: 4, visa: "free" }, { saf: 3, vis: "all" })).toBe(false);
  });

  it("saf=9 (Todo) no filtra por nivel", () => {
    expect(pass({ nivel: 4, visa: "free" }, { saf: 9, vis: "all" })).toBe(true);
  });

  it("vis=free solo deja pasar trámite free o form", () => {
    expect(pass({ nivel: 1, visa: "free" }, { saf: 9, vis: "free" })).toBe(true);
    expect(pass({ nivel: 1, visa: "form" }, { saf: 9, vis: "free" })).toBe(true);
    expect(pass({ nivel: 1, visa: "visa" }, { saf: 9, vis: "free" })).toBe(false);
  });
});

describe("pass — búsqueda por nombre", () => {
  const bogota = { nivel: 1, visa: "free", ciudad: "Bogotá", pais: "Colombia", zona: "Cundinamarca" };
  const cancun = { nivel: 2, visa: "form", ciudad: "Cancún", pais: "México", zona: "Quintana Roo" };

  it("sin búsqueda, deja pasar todo", () => {
    expect(pass(bogota, { saf: 9, vis: "all" })).toBe(true);
    expect(pass(bogota, { saf: 9, vis: "all", busqueda: "" })).toBe(true);
  });

  it("encuentra por nombre de ciudad ignorando tildes y mayúsculas", () => {
    expect(pass(bogota, { saf: 9, vis: "all", busqueda: "bogota" })).toBe(true);
    expect(pass(bogota, { saf: 9, vis: "all", busqueda: "BOGOTÁ" })).toBe(true);
    expect(pass(cancun, { saf: 9, vis: "all", busqueda: "bogota" })).toBe(false);
  });

  it("encuentra por país o por zona, no solo por ciudad", () => {
    expect(pass(cancun, { saf: 9, vis: "all", busqueda: "mexico" })).toBe(true);
    expect(pass(cancun, { saf: 9, vis: "all", busqueda: "quintana" })).toBe(true);
  });

  it("combina con los demás filtros (AND, no OR)", () => {
    // cancún es nivel 2; con saf=1 (solo nivel 1) debe quedar afuera aunque el nombre coincida
    expect(pass(cancun, { saf: 1, vis: "all", busqueda: "cancun" })).toBe(false);
  });
});
