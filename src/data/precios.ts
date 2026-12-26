import preciosIndividuales from "./precios-individuales.json";
// Precios base por unidad en euros.
export const PRECIOS_BASE: Record<string, number> = {
  adulto: 13,
  jugador: 15,
  mujer: 13,
  "retro-especial": 15,
  nino: 15,
  nba: 25,
  auriculares: 25,
  f1: 21,
  pantalones: 12,
  "chandal-pecho": 28,
  "chandal-entera": 33,
};


// Gestor Integral Elite Jerseys: precios especiales por ruta de producto.
export function precioProducto(imagen: unknown, tipo: string): number {
  const base = PRECIOS_BASE[tipo] ?? PRECIOS_BASE.adulto;
  try {
    const ruta = new URL(String(imagen || ""), "https://elite.invalid").pathname;
    const partes = ruta.split("/").filter(Boolean).map(decodeURIComponent);
    if (!["camisetas", "miniaturas"].includes(partes[0]) || partes.length < 3) return base;
    const clave = partes.slice(1, -1).join("/");
    const especial = (preciosIndividuales as Record<string, number>)[clave];
    return typeof especial === "number" && Number.isFinite(especial) && especial > 0 ? especial : base;
  } catch { return base; }
}
