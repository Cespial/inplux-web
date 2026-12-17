"use client";

import { useCallback, useEffect, useRef, useState, type KeyboardEvent, type MouseEvent, type ReactNode } from "react";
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
 */
export function PresenceTabs({
  label,
  tabs,
  panels,
  pauseLabel,
  playLabel,
}: {
  label: string;
  tabs: Readonly<Record<PresenceView, string>>;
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
    const observer = new IntersectionObserver(([entry]) => setInView(entry.isIntersecting), { threshold: 0.35 });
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
  const onKeyDown = (event: KeyboardEvent) => {
    if ((event.key === "Enter" || event.key === " ") && goto(event.target)) event.preventDefault();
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
              {tabs[id]}
              <span className={styles.track} aria-hidden="true">
                {view === id ? (
                  <span
                    key={`${id}-${playing}`}
                    className={styles.fill}
                    onAnimationEnd={() => setView(ORDER[(index + 1) % ORDER.length])}
                  />
                ) : null}
              </span>
            </button>
          ))}
        </div>
        <button type="button" className={styles.pause} aria-pressed={!playing} onClick={() => setPlaying(!playing)}>
          {playing ? pauseLabel : playLabel}
        </button>
      </div>
      {/* Delegación: los controles reales son los [data-goto] de dentro. */}
      <div className={styles.stage} onClick={onClick} onKeyDown={onKeyDown}>
        {ORDER.map((id) => (
          <div
            key={id}
            className={styles.panel}
            data-view={id}
            data-active={view === id ? "" : undefined}
            inert={view !== id}
          >
            {panels[id]}
          </div>
        ))}
      </div>
    </div>
  );
}
