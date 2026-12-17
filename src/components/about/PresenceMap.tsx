import type { CSSProperties } from "react";
import {
  antioquiaStops,
  colombiaStops,
  presenceCopy as copy,
  presenceCounts,
  worldStops,
  type PresenceLang,
  type WorldStopId,
} from "@/content/presence";
import {
  antioquiaGeo,
  colombiaGeo,
  insetGeo,
  worldGeo,
} from "@/content/presence-map.geo";
import { PresenceTabs } from "./PresenceTabs.client";
import styles from "./PresenceMap.module.css";

/*
 * El mapa de presencia. Componente de servidor: la geometría (≈80 KB) se queda
 * en el HTML y no entra al bundle; `PresenceTabs` solo alterna paneles.
 *
 * Mundo: tierra firme en trama de puntos y cuatro rutas punteadas que salen de
 * Medellín, cada una con un punto que la recorre. Colombia y Antioquia: límites
 * reales, con lo nuestro en turquesa.
 */

type Point = readonly [number, number];

/** Curva de Medellín al destino; `bend` es cuánto se comba y hacia qué lado. */
function arc([x1, y1]: Point, [x2, y2]: Point, bend: number) {
  const mx = (x1 + x2) / 2;
  const my = (y1 + y2) / 2;
  const dx = x2 - x1;
  const dy = y2 - y1;
  const cx = mx - dy * bend;
  const cy = my + dx * bend;
  return `M${x1} ${y1}Q${cx.toFixed(1)} ${cy.toFixed(1)} ${x2} ${y2}`;
}

const routes: ReadonlyArray<{
  id: Exclude<WorldStopId, "medellin">;
  bend: number;
  dur: number;
  delay: number;
}> = [
  { id: "sanFrancisco", bend: -0.28, dur: 4.2, delay: 0 },
  { id: "boston", bend: 0.34, dur: 3.4, delay: 0.9 },
  { id: "london", bend: 0.26, dur: 5.2, delay: 1.7 },
  { id: "johannesburg", bend: -0.22, dur: 5.6, delay: 2.5 },
];

/** Dónde va el rótulo de cada punto del mundo. */
const worldLabel: Record<
  WorldStopId,
  { dx: number; dy: number; anchor: "start" | "end" | "middle" }
> = {
  medellin: { dx: -18, dy: 34, anchor: "end" },
  sanFrancisco: { dx: 4, dy: -24, anchor: "start" },
  boston: { dx: 20, dy: -14, anchor: "start" },
  london: { dx: 0, dy: -26, anchor: "middle" },
  johannesburg: { dx: 0, dy: 44, anchor: "middle" },
};

function WorldPanel({ lang }: { lang: PresenceLang }) {
  const origin = worldGeo.points.medellin;
  return (
    <div className={styles.world}>
      <svg
        className={styles.map}
        viewBox={`0 0 ${worldGeo.width} ${worldGeo.height}`}
        role="img"
        aria-label={copy.mapLabels.world[lang]}
      >
        <path className={styles.dots} d={worldGeo.dots} />
        {routes.map((route) => {
          const d = arc(origin, worldGeo.points[route.id], route.bend);
          return (
            <g key={route.id}>
              <path className={styles.route} d={d} />
              <circle className={styles.traveler} r="5">
                <animateMotion
                  dur={`${route.dur}s`}
                  begin={`${route.delay}s`}
                  repeatCount="indefinite"
                  path={d}
                  calcMode="spline"
                  keyTimes="0;1"
                  keySplines="0.4 0 0.2 1"
                />
              </circle>
            </g>
          );
        })}
        {worldStops.map((stop, index) => {
          const [x, y] = worldGeo.points[stop.id];
          const pop = { "--i": index } as CSSProperties;
          const label = worldLabel[stop.id];
          const home = stop.id === "medellin";
          const marker = (
            <>
              {home ? (
                <circle className={styles.pulse} cx={x} cy={y} r="9" />
              ) : null}
              <circle
                className={styles.halo}
                cx={x}
                cy={y}
                r={home ? 15 : 12}
              />
              <circle
                className={home ? styles.pinHome : styles.pin}
                cx={x}
                cy={y}
                r={home ? 7 : 5.5}
              />
              <text
                className={styles.label}
                x={x + label.dx}
                y={y + label.dy}
                textAnchor={label.anchor}
              >
                {stop.label[lang]}
              </text>
            </>
          );
          return home ? (
            <g
              key={stop.id}
              className={`${styles.hit} ${styles.stop}`}
              style={pop}
              data-stop={stop.id}
              data-goto="colombia"
              role="button"
              tabIndex={0}
              aria-label={copy.openColombia[lang]}
            >
              <circle cx={x} cy={y} r="34" fill="transparent" />
              {marker}
            </g>
          ) : (
            <g
              key={stop.id}
              className={styles.stop}
              style={pop}
              data-stop={stop.id}
            >
              {marker}
            </g>
          );
        })}
      </svg>
      <ol className={styles.stops}>
        {worldStops.map((stop) => (
          <li key={stop.id} data-stop={stop.id}>
            <span className={styles.when}>{stop.when[lang]}</span>
            <h3>{stop.place[lang]}</h3>
            <p>{stop.what[lang]}</p>
            {stop.id === "medellin" ? (
              <button
                type="button"
                className={styles.more}
                data-goto="colombia"
              >
                {copy.openColombia[lang]} <span aria-hidden="true">→</span>
              </button>
            ) : null}
            {stop.href && lang === "es" ? (
              <a className={styles.more} href={stop.href}>
                {copy.readNote[lang]} <span aria-hidden="true">→</span>
              </a>
            ) : null}
          </li>
        ))}
      </ol>
    </div>
  );
}

const colombiaLabel: Record<
  string,
  { dx: number; dy: number; anchor: "start" | "end" | "middle" }
> = {
  medellin: { dx: -16, dy: -12, anchor: "end" },
  bogota: { dx: 16, dy: 6, anchor: "start" },
  // Debajo del punto: a la izquierda se sale del mapa en pantallas angostas.
  cali: { dx: 0, dy: 32, anchor: "middle" },
};

/** El nivel anterior en pequeño, en la esquina del mapa: dónde queda esto. */
function Locator({
  geo,
  caption,
}: {
  geo: { width: number; height: number; land: string; on: string };
  caption: string;
}) {
  return (
    <figure className={styles.locator} aria-hidden="true">
      <svg viewBox={`0 0 ${geo.width} ${geo.height}`}>
        <path className={styles.locatorLand} d={geo.land} />
        <path className={styles.locatorOn} d={geo.on} />
      </svg>
      <figcaption>{caption}</figcaption>
    </figure>
  );
}

function ColombiaPanel({ lang }: { lang: PresenceLang }) {
  const antioquia = colombiaGeo.departments.find((dept) => dept.code === "05");
  return (
    <div className={styles.country}>
      <div className={styles.mapBox}>
        <Locator geo={insetGeo.world} caption={copy.insetColombia[lang]} />
        <svg
          className={styles.map}
          viewBox={`0 0 ${colombiaGeo.width} ${colombiaGeo.height}`}
          role="img"
          aria-label={copy.mapLabels.colombia[lang]}
        >
          {colombiaGeo.departments
            .filter((dept) => dept.code !== "05")
            .map((dept) => (
              <path key={dept.code} className={styles.region} d={dept.d} />
            ))}
          {antioquia ? (
            <path
              className={`${styles.region} ${styles.regionOn} ${styles.hit}`}
              d={antioquia.d}
              data-goto="antioquia"
              role="button"
              tabIndex={0}
              aria-label={copy.openAntioquia[lang]}
            />
          ) : null}
          {colombiaStops.map((stop, index) => {
            const [x, y] = colombiaGeo.points[stop.id];
            const label = colombiaLabel[stop.id];
            return (
              <g
                key={stop.id}
                className={`${styles.noPointer} ${styles.stop}`}
                style={{ "--i": index } as CSSProperties}
                data-stop={stop.id}
              >
                <circle className={styles.halo} cx={x} cy={y} r="10" />
                <circle
                  className={
                    stop.id === "medellin" ? styles.pinHome : styles.pin
                  }
                  cx={x}
                  cy={y}
                  r="5"
                />
                <text
                  className={styles.labelSmall}
                  x={x + label.dx}
                  y={y + label.dy}
                  textAnchor={label.anchor}
                >
                  {stop.label}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <ol className={styles.list}>
        {colombiaStops.map((stop) => (
          <li key={stop.id} data-stop={stop.id}>
            <h3>{stop.place[lang]}</h3>
            <p>{stop.what[lang]}</p>
            {stop.id === "medellin" ? (
              <button
                type="button"
                className={styles.more}
                data-goto="antioquia"
              >
                {copy.openAntioquia[lang]} <span aria-hidden="true">→</span>
              </button>
            ) : null}
          </li>
        ))}
      </ol>
    </div>
  );
}

const antioquiaOffset = {
  right: { dx: 10, dy: 4.5, anchor: "start" },
  left: { dx: -10, dy: 4.5, anchor: "end" },
  top: { dx: 0, dy: -10, anchor: "middle" },
  bottom: { dx: 0, dy: 20, anchor: "middle" },
} as const;

function AntioquiaPanel({ lang }: { lang: PresenceLang }) {
  const active = new Map(antioquiaStops.map((stop) => [stop.geoName, stop]));
  return (
    <div className={styles.country}>
      <div className={styles.mapBox}>
        <Locator geo={insetGeo.colombia} caption={copy.insetAntioquia[lang]} />
        <svg
          className={styles.map}
          viewBox={`0 0 ${antioquiaGeo.width} ${antioquiaGeo.height}`}
          role="img"
          aria-label={copy.mapLabels.antioquia[lang]}
        >
          {antioquiaGeo.municipalities.map((muni) => (
            <path
              key={muni.code}
              className={
                active.has(muni.name)
                  ? `${styles.region} ${styles.regionOn}`
                  : styles.region
              }
              d={muni.d}
              data-stop={active.has(muni.name) ? muni.name : undefined}
            />
          ))}
          {antioquiaGeo.municipalities.map((muni) => {
            const stop = active.get(muni.name);
            const order = antioquiaStops.findIndex(
              (item) => item.geoName === muni.name,
            );
            if (!stop) return null;
            const [x, y] = muni.c;
            const offset = antioquiaOffset[stop.label];
            return (
              <g
                key={muni.code}
                className={styles.stop}
                style={{ "--i": order } as CSSProperties}
                data-stop={muni.name}
              >
                <circle className={styles.halo} cx={x} cy={y} r="8" />
                <circle
                  className={
                    stop.name === "Medellín" ? styles.pinHome : styles.pin
                  }
                  cx={x}
                  cy={y}
                  r="4"
                />
                <text
                  className={`${styles.labelSmall} ${styles.labelTiny}`}
                  x={x + offset.dx}
                  y={y + offset.dy}
                  textAnchor={offset.anchor}
                >
                  {stop.name}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <ol className={`${styles.list} ${styles.listDense}`}>
        {antioquiaStops.map((stop) => (
          <li key={stop.name} data-stop={stop.geoName}>
            <h3>{stop.name}</h3>
            <p>{stop.what[lang]}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}

export function PresenceMap({ lang = "es" }: { lang?: PresenceLang }) {
  return (
    <PresenceTabs
      label={copy.tabsLabel[lang]}
      pauseLabel={copy.pause[lang]}
      playLabel={copy.play[lang]}
      tabs={{
        world: {
          label: copy.tabs.world[lang],
          count: presenceCounts.world[lang],
        },
        colombia: {
          label: copy.tabs.colombia[lang],
          count: presenceCounts.colombia[lang],
        },
        antioquia: {
          label: copy.tabs.antioquia[lang],
          count: presenceCounts.antioquia[lang],
        },
      }}
      panels={{
        world: <WorldPanel lang={lang} />,
        colombia: <ColombiaPanel lang={lang} />,
        antioquia: <AntioquiaPanel lang={lang} />,
      }}
    />
  );
}
