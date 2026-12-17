import Link from "next/link";
import type { ReactNode } from "react";
import { cx, v5 as ui } from "@/components/v5/primitives";
import type { PresenceLang } from "@/content/presence";
import type { Crumb } from "@/lib/breadcrumbs";
import { PresenceMap } from "./PresenceMap";
import styles from "./PresenceHero.module.css";

/**
 * La apertura de `/nosotros` y `/en/about`: el mapa es el protagonista, así que
 * el único `<h1>` de la página va compacto encima y el mapa ocupa la primera
 * pantalla. No usa `data-reveal`: lo primero que se ve no espera al scroll.
 */
export function PresenceHero({
  lang,
  crumbs,
  crumbsLabel,
  title,
  lead,
  actions,
}: {
  lang: PresenceLang;
  crumbs: readonly Crumb[];
  crumbsLabel: string;
  title: ReactNode;
  lead: ReactNode;
  actions: ReactNode;
}) {
  return (
    <section id="inicio" className={styles.hero} aria-labelledby="about-title" data-header-theme="dark">
      <div className={ui.wrap}>
        <nav className={ui.crumbs} aria-label={crumbsLabel}>
          {crumbs.map((crumb, index) => (
            <span key={crumb.label}>
              {index > 0 ? <span aria-hidden="true">/</span> : null}
              {crumb.href ? (
                <Link href={crumb.href}>{crumb.label}</Link>
              ) : (
                <span aria-current="page">{crumb.label}</span>
              )}
            </span>
          ))}
        </nav>
        <div className={styles.head}>
          <h1 className={ui.d2} id="about-title">
            {title}
          </h1>
          <p className={ui.lead}>{lead}</p>
        </div>
        <div id="presencia" className={styles.map}>
          <PresenceMap lang={lang} />
        </div>
        <div className={cx(ui.actions, styles.actions)}>{actions}</div>
      </div>
    </section>
  );
}
