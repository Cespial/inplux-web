"use client";

import { useCallback, useState, type KeyboardEvent, type MouseEvent, type ReactNode } from "react";
import type { PresenceView } from "@/content/presence";
import styles from "./PresenceMap.module.css";

const ORDER: readonly PresenceView[] = ["world", "colombia", "antioquia"];

/**
 * Las tres escalas del mapa. Los paneles llegan ya renderizados desde el
 * servidor (la geometría no viaja en el bundle); aquí solo se decide cuál se
 * ve. Cualquier elemento con `data-goto` dentro de un panel cambia de escala:
 * el punto de Medellín lleva a Colombia y Antioquia lleva a sus municipios.
 */
export function PresenceTabs({
  label,
  tabs,
  panels,
}: {
  label: string;
  tabs: Readonly<Record<PresenceView, string>>;
  panels: Readonly<Record<PresenceView, ReactNode>>;
}) {
  const [view, setView] = useState<PresenceView>("world");

  const goto = useCallback((target: EventTarget | null) => {
    const el = (target as Element | null)?.closest?.("[data-goto]");
    const next = el?.getAttribute("data-goto") as PresenceView | null;
    if (next && ORDER.includes(next)) {
      setView(next);
      return true;
    }
    return false;
  }, []);

  const onClick = (event: MouseEvent) => {
    goto(event.target);
  };
  const onKeyDown = (event: KeyboardEvent) => {
    if ((event.key === "Enter" || event.key === " ") && goto(event.target)) event.preventDefault();
  };

  return (
    <div className={styles.shell}>
      <div className={styles.tabs} role="group" aria-label={label}>
        {ORDER.map((id) => (
          <button
            key={id}
            type="button"
            className={styles.tab}
            aria-pressed={view === id}
            onClick={() => setView(id)}
          >
            {tabs[id]}
          </button>
        ))}
      </div>
      {/* Delegación: los controles reales son los [data-goto] de dentro. */}
      <div onClick={onClick} onKeyDown={onKeyDown}>
        {ORDER.map((id) => (
          <div key={id} className={styles.panel} data-view={id} hidden={view !== id}>
            {panels[id]}
          </div>
        ))}
      </div>
    </div>
  );
}
