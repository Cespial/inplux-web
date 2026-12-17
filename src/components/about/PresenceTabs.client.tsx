"use client";

import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type KeyboardEvent,
  type MouseEvent,
  type PointerEvent,
  type ReactNode,
} from "react";
import type { PresenceView } from "@/content/presence";
import styles from "./PresenceMap.module.css";

const ORDER: readonly PresenceView[] = ["world", "colombia", "antioquia"];

/**
 * Las tres escalas del mapa, que se van mostrando solas: mundo, Colombia,
 * Antioquia y de vuelta. Nadie tiene que navegar para ver los tres niveles.
 *
 * El reloj es una animación CSS: la barra del paso activo se llena y, al
 * terminar (`animationend`), pasa al siguiente. Por eso se detiene sola cuando
 * el CSS la pausa: fuera de pantalla, con el cursor encima, con el foco dentro
 * o con el botón de pausa (un movimiento de más de cinco segundos necesita un
 * control para pararlo, WCAG 2.2.2). Elegir una escala a mano también detiene
 * el recorrido. Con «reducir movimiento» el CSS quita la animación y no avanza.
 *
 * Los paneles llegan renderizados desde el servidor y comparten una misma
 * celda, así el alto de la banda no cambia al pasar de uno a otro. Cualquier
 * elemento con `data-goto` dentro de un panel cambia de escala.
 *
 * Al cambiar, el panel que se va crece y el que llega viene de más pequeño
 * (`data-pos`), así se siente un acercamiento de un nivel al siguiente. Pasar
 * el cursor por un lugar de la lista enciende su punto en el mapa y viceversa:
 * los dos llevan el mismo `data-stop`.
 */
export function PresenceTabs({
  label,
  tabs,
  panels,
  pauseLabel,
  playLabel,
}: {
  label: string;
  tabs: Readonly<Record<PresenceView, { label: string; count: string }>>;
  panels: Readonly<Record<PresenceView, ReactNode>>;
  pauseLabel: string;
  playLabel: string;
}) {
  const [view, setView] = useState<PresenceView>("world");
  const [playing, setPlaying] = useState(true);
  const [inView, setInView] = useState(false);
  const shell = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const node = shell.current;
    if (!node) return undefined;
    const observer = new IntersectionObserver(
      ([entry]) => setInView(entry.isIntersecting),
      { threshold: 0.35 },
    );
    observer.observe(node);
    return () => observer.disconnect();
  }, []);

  const choose = useCallback((next: PresenceView) => {
    setView(next);
    setPlaying(false);
  }, []);

  const goto = useCallback(
    (target: EventTarget | null) => {
      const el = (target as Element | null)?.closest?.("[data-goto]");
      const next = el?.getAttribute("data-goto") as PresenceView | null;
      if (next && ORDER.includes(next)) {
        choose(next);
        return true;
      }
      return false;
    },
    [choose],
  );

  const onClick = (event: MouseEvent) => {
    goto(event.target);
  };
  /** Enciende en el panel activo todo lo que comparte `data-stop` con lo señalado. */
  const highlight = (target: EventTarget | null) => {
    const stage = (target as Element | null)?.closest?.("[data-stage]");
    if (!stage) return;
    const id =
      (target as Element).closest("[data-stop]")?.getAttribute("data-stop") ??
      null;
    if (stage.getAttribute("data-hot-stop") === id) return;
    stage
      .querySelectorAll("[data-hot]")
      .forEach((el) => el.removeAttribute("data-hot"));
    if (id) {
      stage.setAttribute("data-hot-stop", id);
      stage
        .querySelectorAll(`[data-active] [data-stop="${CSS.escape(id)}"]`)
        .forEach((el) => el.setAttribute("data-hot", ""));
    } else {
      stage.removeAttribute("data-hot-stop");
    }
  };
  const onPointerOver = (event: PointerEvent) => highlight(event.target);
  const onPointerLeave = (event: PointerEvent) => {
    const stage = event.currentTarget;
    stage.removeAttribute("data-hot-stop");
    stage
      .querySelectorAll("[data-hot]")
      .forEach((el) => el.removeAttribute("data-hot"));
  };

  const onKeyDown = (event: KeyboardEvent) => {
    if ((event.key === "Enter" || event.key === " ") && goto(event.target))
      event.preventDefault();
  };

  return (
    <div
      ref={shell}
      className={styles.shell}
      data-playing={playing ? "" : undefined}
      data-in-view={inView ? "" : undefined}
    >
      <div className={styles.controls}>
        <div className={styles.tabs} role="group" aria-label={label}>
          {ORDER.map((id, index) => (
            <button
              key={id}
              type="button"
              className={styles.tab}
              aria-pressed={view === id}
              onClick={() => choose(id)}
            >
              <span className={styles.tabIndex} aria-hidden="true">
                0{index + 1}
              </span>
              <span className={styles.tabLabel}>{tabs[id].label}</span>
              <span className={styles.tabCount}>{tabs[id].count}</span>
              <span className={styles.track} aria-hidden="true">
                {view === id ? (
                  <span
                    key={`${id}-${playing}`}
                    className={styles.fill}
                    onAnimationEnd={() =>
                      setView(ORDER[(index + 1) % ORDER.length])
                    }
                  />
                ) : null}
              </span>
            </button>
          ))}
        </div>
        <button
          type="button"
          className={styles.pause}
          aria-pressed={!playing}
          onClick={() => setPlaying(!playing)}
        >
          {playing ? pauseLabel : playLabel}
        </button>
      </div>
      {/* Delegación: los controles reales son los [data-goto] de dentro. */}
      <div
        className={styles.stage}
        data-stage=""
        onClick={onClick}
        onKeyDown={onKeyDown}
        onPointerOver={onPointerOver}
        onPointerLeave={onPointerLeave}
      >
        {ORDER.map((id, index) => (
          <div
            key={id}
            className={styles.panel}
            data-view={id}
            data-active={view === id ? "" : undefined}
            data-pos={
              index < ORDER.indexOf(view)
                ? "past"
                : index > ORDER.indexOf(view)
                  ? "next"
                  : undefined
            }
            inert={view !== id}
          >
            {panels[id]}
          </div>
        ))}
      </div>
    </div>
  );
}
