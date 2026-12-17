/*
 * Genera `src/content/presence-map.geo.ts`: la geometría ya proyectada del mapa
 * de presencia de /nosotros (mundo en trama de puntos, Colombia por
 * departamentos y Antioquia por municipios).
 *
 * No es parte del build: el sitio solo lee el archivo generado. Para rehacerlo
 * hacen falta tres paquetes que el repo no instala y dos GeoJSON de Colombia:
 *
 *   mkdir /tmp/atlas && cd /tmp/atlas && npm init -y
 *   npm i world-atlas@2 topojson-client@3 d3-geo@3
 *   node <repo>/scripts/presence-map/build.mjs /tmp/atlas \
 *     <departamentos.geo.json> <municipios.geojson> <repo>/src/content/presence-map.geo.ts
 *
 * Fuentes: Natural Earth 1:110m (world-atlas, dominio público) y la
 * cartografía DIVIPOLA del DANE/IGAC para departamentos y municipios.
 */
import { createRequire } from "node:module";
import { readFileSync, writeFileSync } from "node:fs";

const [atlasDir, deptFile, muniFile, outFile] = process.argv.slice(2);
const require = createRequire(`${atlasDir}/`);
const d3 = await import(require.resolve("d3-geo"));
const topo = require("topojson-client");

const r1 = (n) => Math.round(n * 10) / 10;

/* Douglas-Peucker en coordenadas de pantalla. */
function simplify(points, tol) {
  if (points.length < 4) return points;
  const keep = new Uint8Array(points.length);
  keep[0] = keep[points.length - 1] = 1;
  const stack = [[0, points.length - 1]];
  while (stack.length) {
    const [a, b] = stack.pop();
    const [ax, ay] = points[a];
    const [bx, by] = points[b];
    const dx = bx - ax;
    const dy = by - ay;
    const len = Math.hypot(dx, dy) || 1;
    let max = 0;
    let idx = -1;
    for (let i = a + 1; i < b; i += 1) {
      const d = Math.abs(dy * points[i][0] - dx * points[i][1] + bx * ay - by * ax) / len;
      if (d > max) { max = d; idx = i; }
    }
    if (max > tol && idx > 0) { keep[idx] = 1; stack.push([a, idx], [idx, b]); }
  }
  return points.filter((_, i) => keep[i]);
}

function ringsOf(geometry) {
  if (geometry.type === "Polygon") return geometry.coordinates;
  if (geometry.type === "MultiPolygon") return geometry.coordinates.flat();
  return [];
}

function pathOf(geometry, projection, tol, minArea) {
  let d = "";
  for (const ring of ringsOf(geometry)) {
    // Un anillo cerrado empieza y termina en el mismo punto: se parte por el
    // vértice más lejano para que cada mitad tenga una cuerda con longitud.
    const raw = ring.map((c) => projection(c));
    let far = 0;
    let farDist = 0;
    for (let i = 1; i < raw.length; i += 1) {
      const dist = Math.hypot(raw[i][0] - raw[0][0], raw[i][1] - raw[0][1]);
      if (dist > farDist) { farDist = dist; far = i; }
    }
    const pts = [...simplify(raw.slice(0, far + 1), tol), ...simplify(raw.slice(far), tol).slice(1)];
    if (pts.length < 4) continue;
    let area = 0;
    for (let i = 0; i < pts.length - 1; i += 1) area += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1];
    if (Math.abs(area) / 2 < minArea) continue;
    d += `M${pts.map(([x, y]) => `${r1(x)} ${r1(y)}`).join("L")}Z`;
  }
  return d;
}

/* ───────── Mundo: trama de puntos sobre tierra firme ───────── */
const WORLD_W = 1200;
const worldBox = {
  type: "Polygon",
  coordinates: [[[-132, -40], [-132, 62], [50, 62], [50, -40], [-132, -40]].reverse()],
};
const worldProjection = d3.geoMercator().fitWidth(WORLD_W, {
  type: "MultiPoint",
  coordinates: [[-132, -40], [50, 62]],
});
const [, yTop] = worldProjection([0, 62]);
const [, yBottom] = worldProjection([0, -40]);
const [xLeft] = worldProjection([-132, 0]);
worldProjection.translate([
  worldProjection.translate()[0] - xLeft,
  worldProjection.translate()[1] - yTop,
]);
const WORLD_H = Math.round(yBottom - yTop);
void worldBox;

const land = topo.feature(
  JSON.parse(readFileSync(`${atlasDir}/node_modules/world-atlas/land-110m.json`, "utf8")),
  "land",
);
const STEP = 9;
let dots = "";
let dotCount = 0;
for (let row = 0, y = STEP / 2; y < WORLD_H; row += 1, y += STEP * 0.866) {
  for (let x = (row % 2 ? STEP : STEP / 2); x < WORLD_W; x += STEP) {
    const lonLat = worldProjection.invert([x, y]);
    if (d3.geoContains(land, lonLat)) { dots += `M${r1(x)} ${r1(y)}h0`; dotCount += 1; }
  }
}
const worldPoint = (lon, lat) => worldProjection([lon, lat]).map(r1);

/* ───────── Colombia: departamentos ───────── */
const depts = JSON.parse(readFileSync(deptFile, "utf8"));
const mainland = {
  type: "FeatureCollection",
  // San Andrés queda fuera del encuadre: estira el mapa y no tiene puntos.
  features: depts.features.filter((f) => f.properties.codigo !== "88"),
};
const CO_W = 560;
/** Alto que resulta de encajar la nube a lo ancho, con 12 px de margen. */
function fitted(features, width) {
  const projection = d3.geoMercator().fitWidth(width - 24, cloud(features));
  const [[x0, y0], [x1, y1]] = d3.geoPath(projection).bounds(cloud(features));
  projection.translate([projection.translate()[0] - x0 + 12, projection.translate()[1] - y0 + 12]);
  return { projection, height: Math.round(y1 - y0 + 24), width: Math.round(x1 - x0 + 24) };
}
// Se encuadra por la nube de vértices: el sentido de los anillos de estos
// GeoJSON no es el que espera d3, que los leería como «todo el planeta menos».
function cloud(features) {
  return { type: "MultiPoint", coordinates: features.flatMap((f) => ringsOf(f.geometry).flat()) };
}
const { projection: coProjection, height: CO_H } = fitted(mainland.features, CO_W);
const colombia = mainland.features.map((f) => ({
  code: f.properties.codigo,
  d: pathOf(f.geometry, coProjection, 1, 8),
}));
const coPoint = (lon, lat) => coProjection([lon, lat]).map(r1);

/* ───────── Antioquia: municipios ───────── */
const munis = JSON.parse(readFileSync(muniFile, "utf8"));
const antioquiaFeatures = munis.features.filter((f) => f.properties.codigo_dane.startsWith("05"));
const AN_W = 560;
const { projection: anProjection, height: AN_H } = fitted(antioquiaFeatures, AN_W);
const antioquia = antioquiaFeatures.map((f) => {
  // Centroide plano del anillo mayor, en pantalla.
  const ring = ringsOf(f.geometry).reduce((best, r) => (r.length > best.length ? r : best), []).map((c) => anProjection(c));
  let area = 0; let cx = 0; let cy = 0;
  for (let i = 0; i < ring.length - 1; i += 1) {
    const cross = ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1];
    area += cross; cx += (ring[i][0] + ring[i + 1][0]) * cross; cy += (ring[i][1] + ring[i + 1][1]) * cross;
  }
  cx /= 3 * area; cy /= 3 * area;
  return {
    code: f.properties.codigo_dane,
    name: f.properties.nombre,
    d: pathOf(f.geometry, anProjection, 1.3, 6),
    c: [r1(cx), r1(cy)],
  };
});

/* ───────── Ubicadores: el nivel anterior, en pequeño ───────── */
// Colombia dentro de las Américas (para el panel de Colombia) y Antioquia
// dentro de Colombia (para el de Antioquia). Contorno, no trama: son de 150 px.
const INSET_W = 150;
const countries = topo.feature(
  JSON.parse(readFileSync(`${atlasDir}/node_modules/world-atlas/countries-110m.json`, "utf8")),
  "countries",
);
const americas = { type: "MultiPoint", coordinates: [[-118, 33], [-34, -56], [-60, 33]] };
const amProjection = d3.geoMercator().fitWidth(INSET_W - 16, americas);
{
  const [[x0, y0]] = d3.geoPath(amProjection).bounds(americas);
  amProjection.translate([amProjection.translate()[0] - x0 + 8, amProjection.translate()[1] - y0 + 8]);
}
const [, amBottom] = amProjection([-60, -56]);
const insetWorld = {
  width: INSET_W,
  height: Math.round(amBottom + 8),
  land: countries.features
    // Solo las Américas: el resto del planeta cae fuera del recuadro.
    .filter((f) => f.id !== "170" && d3.geoCentroid(f)[0] < -28 && d3.geoCentroid(f)[1] > -60)
    .map((f) => pathOf(f.geometry, amProjection, 0.9, 3))
    .join(""),
  on: pathOf(countries.features.find((f) => f.id === "170").geometry, amProjection, 0.4, 0.5),
};
const { projection: ciProjection, height: CI_H } = fitted(mainland.features, INSET_W);
const insetColombia = {
  width: INSET_W,
  height: CI_H,
  land: mainland.features
    .filter((f) => f.properties.codigo !== "05")
    .map((f) => pathOf(f.geometry, ciProjection, 0.9, 2))
    .join(""),
  on: pathOf(mainland.features.find((f) => f.properties.codigo === "05").geometry, ciProjection, 0.4, 0.5),
};

const out = `/*
 * GENERADO por scripts/presence-map/build.mjs. No se edita a mano.
 * Geometría ya proyectada del mapa de presencia de /nosotros.
 * Fuentes: Natural Earth 1:110m (dominio público) y cartografía DIVIPOLA.
 */

export const worldGeo = {
  width: ${WORLD_W},
  height: ${WORLD_H},
  /** Un subtrazo de longitud cero por punto: se pinta con \`stroke-linecap: round\`. */
  dots: "${dots}",
  points: {
    medellin: ${JSON.stringify(worldPoint(-75.57, 6.25))},
    sanFrancisco: ${JSON.stringify(worldPoint(-122.42, 37.77))},
    boston: ${JSON.stringify(worldPoint(-71.06, 42.36))},
    london: ${JSON.stringify(worldPoint(-0.12, 51.5))},
    johannesburg: ${JSON.stringify(worldPoint(28.05, -26.2))},
  },
} as const;

export const colombiaGeo = {
  width: ${CO_W},
  height: ${CO_H},
  departments: ${JSON.stringify(colombia)},
  points: {
    medellin: ${JSON.stringify(coPoint(-75.57, 6.25))},
    bogota: ${JSON.stringify(coPoint(-74.08, 4.65))},
    cali: ${JSON.stringify(coPoint(-76.53, 3.45))},
  },
} as const;

/** Los ubicadores: Colombia en las Américas y Antioquia en Colombia. */
export const insetGeo = {
  world: ${JSON.stringify(insetWorld)},
  colombia: ${JSON.stringify(insetColombia)},
} as const;

export const antioquiaGeo = {
  width: ${AN_W},
  height: ${AN_H},
  municipalities: ${JSON.stringify(antioquia)},
} as const;
`;
writeFileSync(outFile, out);
console.log(`mundo ${WORLD_W}x${WORLD_H}, ${dotCount} puntos; ${colombia.length} departamentos; ${antioquia.length} municipios; ${Math.round(out.length / 1024)} KB`);
