/**
 * El mapa de presencia de `/nosotros` y `/en/about`: dónde ha estado el equipo.
 *
 * Cada punto sale de algo que el sitio ya publica con su fuente: las notas de
 * `/prensa` (San Francisco, Boston, Johannesburgo), la fila de alianzas
 * (Beamery, Reino Unido) y el muro de clientes (`clients.ts`) para Colombia y
 * Antioquia. No se agregan lugares que no estén respaldados en esos archivos.
 * La geometría vive aparte, en `presence-map.geo.ts` (generado).
 */

export type PresenceLang = "es" | "en";
export type PresenceView = "world" | "colombia" | "antioquia";

type Text = Readonly<Record<PresenceLang, string>>;

export const presenceCopy = {
  eyebrow: { es: "Dónde hemos estado", en: "Where we have been" },
  titleLead: { es: "De Medellín ", en: "From Medellín " },
  titleEm: { es: "al mundo.", en: "to the world." },
  lead: {
    es: "Los lugares donde el equipo ha trabajado, presentado su investigación o puesto software en producción.",
    en: "The places where the team has worked, presented its research or put software into production.",
  },
  heroCta: { es: "Dónde hemos estado", en: "Where we have been" },
  tabsLabel: { es: "Escala del mapa", en: "Map scale" },
  tabs: {
    world: { es: "Mundo", en: "World" },
    colombia: { es: "Colombia", en: "Colombia" },
    antioquia: { es: "Antioquia", en: "Antioquia" },
  },
  mapLabels: {
    world: {
      es: "Mapa del mundo con rutas desde Medellín hacia San Francisco, Boston, Reino Unido y Sudáfrica.",
      en: "World map with routes from Medellín to San Francisco, Boston, the United Kingdom and South Africa.",
    },
    colombia: {
      es: "Mapa de Colombia con Antioquia, Bogotá y Valle del Cauca señalados.",
      en: "Map of Colombia with Antioquia, Bogotá and Valle del Cauca marked.",
    },
    antioquia: {
      es: "Mapa de Antioquia con los municipios donde el equipo ha trabajado.",
      en: "Map of Antioquia with the municipalities where the team has worked.",
    },
  },
  pause: { es: "Pausar recorrido", en: "Pause tour" },
  play: { es: "Reanudar recorrido", en: "Resume tour" },
  insetColombia: { es: "Colombia en las Américas", en: "Colombia in the Americas" },
  insetAntioquia: { es: "Antioquia en Colombia", en: "Antioquia in Colombia" },
  openColombia: { es: "Ver Colombia", en: "See Colombia" },
  openAntioquia: { es: "Ver Antioquia", en: "See Antioquia" },
  readNote: { es: "Leer la nota", en: "Read the note" },
} as const satisfies Record<string, Text | Record<string, Text>>;

export type WorldStopId = "medellin" | "sanFrancisco" | "boston" | "london" | "johannesburg";

export const worldStops: ReadonlyArray<{
  id: WorldStopId;
  /** Rótulo corto dentro del mapa. */
  label: Text;
  place: Text;
  when: Text;
  what: Text;
  /** Nota propia de `/prensa`, solo en español. */
  href?: string;
}> = [
  {
    id: "medellin",
    label: { es: "Medellín", en: "Medellín" },
    place: { es: "Medellín, Colombia", en: "Medellín, Colombia" },
    when: { es: "Desde 2023", en: "Since 2023" },
    what: {
      es: "Nuestra sede de ingeniería. De aquí sale todo lo demás.",
      en: "Our engineering base. Everything else starts here.",
    },
  },
  {
    id: "sanFrancisco",
    label: { es: "San Francisco", en: "San Francisco" },
    place: { es: "San Francisco, Estados Unidos", en: "San Francisco, United States" },
    when: { es: "Dic 2026", en: "Dec 2026" },
    what: {
      es: "Presentamos «El estado del arte de la IA en América Latina» en el Consulado General de Colombia.",
      en: "We presented “The State of the Art of AI in LATAM” at the Consulate General of Colombia.",
    },
    href: "/prensa/ia-america-latina-san-francisco",
  },
  {
    id: "boston",
    label: { es: "Boston", en: "Boston" },
    place: { es: "Boston, Estados Unidos", en: "Boston, United States" },
    when: { es: "Jun 2026", en: "Jun 2026" },
    what: {
      es: "Llevamos Amparo.help al hackathon de ODR 2026, en el encuentro de Harvard Business School.",
      en: "We took Amparo.help to the ODR 2026 hackathon, at the Harvard Business School meeting.",
    },
  },
  {
    id: "london",
    label: { es: "Reino Unido", en: "United Kingdom" },
    place: { es: "Reino Unido", en: "United Kingdom" },
    when: { es: "2026", en: "2026" },
    what: {
      es: "Investigación conjunta con Beamery sobre el futuro del trabajo.",
      en: "Joint research with Beamery on the future of work.",
    },
  },
  {
    id: "johannesburg",
    label: { es: "Sudáfrica", en: "South Africa" },
    place: { es: "Johannesburgo, Sudáfrica", en: "Johannesburg, South Africa" },
    when: { es: "Oct 2026", en: "Oct 2026" },
    what: {
      es: "seagricolas.com, la plataforma de SE Holdings, en producción.",
      en: "seagricolas.com, the SE Holdings platform, in production.",
    },
    href: "/prensa/seagricolas-sudafrica",
  },
];

/**
 * Los municipios de Antioquia salen de los nombres del muro de clientes
 * (`clientLogos` y `clientNames`): solo los que llevan el municipio en el
 * nombre. `geoName` es como lo escribe la cartografía.
 */
export const antioquiaStops: ReadonlyArray<{
  geoName: string;
  name: string;
  what: Text;
  /** Hacia dónde se corre el rótulo para no pisar a los vecinos. */
  label: "right" | "left" | "top" | "bottom";
}> = [
  { geoName: "Medellín", name: "Medellín", what: { es: "Sede · instituciones y empresas", en: "Base · institutions and companies" }, label: "left" },
  { geoName: "Caucasia", name: "Caucasia", what: { es: "Alcaldía", en: "Mayor's office" }, label: "left" },
  { geoName: "El Bagre", name: "El Bagre", what: { es: "Alcaldía", en: "Mayor's office" }, label: "right" },
  // Segovia no está en el muro de clientes: la agrega Cristian (16-dic-2026)
  // por la plataforma de la Personería, en producción.
  { geoName: "Segovia", name: "Segovia", what: { es: "Personería", en: "Municipal ombudsman's office" }, label: "right" },
  { geoName: "Vegachí", name: "Vegachí", what: { es: "Alcaldía", en: "Mayor's office" }, label: "right" },
  { geoName: "Yalí", name: "Yalí", what: { es: "Alcaldía", en: "Mayor's office" }, label: "right" },
  { geoName: "San Roque", name: "San Roque", what: { es: "Alcaldía", en: "Mayor's office" }, label: "right" },
  { geoName: "Santo Domingo", name: "Santo Domingo", what: { es: "Alcaldía", en: "Mayor's office" }, label: "left" },
  { geoName: "Cisneros", name: "Cisneros", what: { es: "Municipio", en: "Municipality" }, label: "top" },
  { geoName: "Caracolí", name: "Caracolí", what: { es: "Alcaldía · servicios públicos", en: "Mayor's office · public utilities" }, label: "bottom" },
  { geoName: "Buriticá", name: "Buriticá", what: { es: "Alcaldía", en: "Mayor's office" }, label: "left" },
  { geoName: "Giraldo", name: "Giraldo", what: { es: "Servicios públicos", en: "Public utilities" }, label: "bottom" },
  { geoName: "Valparaiso", name: "Valparaíso", what: { es: "Alcaldía", en: "Mayor's office" }, label: "left" },
];

export const colombiaStops: ReadonlyArray<{
  id: "medellin" | "bogota" | "cali";
  label: string;
  place: Text;
  what: Text;
}> = [
  {
    id: "medellin",
    label: "Antioquia",
    place: { es: "Antioquia", en: "Antioquia" },
    what: {
      es: `Medellín y ${antioquiaStops.length - 1} municipios más: alcaldías, instituciones públicas y empresas.`,
      en: `Medellín and ${antioquiaStops.length - 1} more municipalities: mayor's offices, public institutions and companies.`,
    },
  },
  {
    id: "bogota",
    label: "Bogotá",
    place: { es: "Bogotá", en: "Bogotá" },
    what: { es: "Oncolife, institución oncológica.", en: "Oncolife, an oncology institution." },
  },
  {
    id: "cali",
    label: "Valle del Cauca",
    place: { es: "Valle del Cauca", en: "Valle del Cauca" },
    what: { es: "+IPSMEDIC, IPS con 23 sedes.", en: "+IPSMEDIC, a healthcare provider with 23 sites." },
  },
];

/** Lo que muestra cada nivel, contado de las listas de arriba (no se escribe a mano). */
const countries = new Set(worldStops.map((stop) => stop.place.es.split(", ").at(-1))).size;
export const presenceCounts = {
  world: {
    es: `${countries} países`,
    en: `${countries} countries`,
  },
  colombia: {
    es: `${colombiaStops.length} regiones`,
    en: `${colombiaStops.length} regions`,
  },
  antioquia: {
    es: `${antioquiaStops.length} municipios`,
    en: `${antioquiaStops.length} municipalities`,
  },
} as const;
