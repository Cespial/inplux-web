export type WorkSlug = "tribai" | "gobia" | "kelsen" | "laudos" | "porkia" | "mimotoya";

export type WorkSource = {
  label: string;
  url: string;
  supports: string;
  verifiedAt: `${number}-${number}-${number}`;
};

export type WorkProfile = {
  kind: "product-profile";
  slug: WorkSlug;
  number: `0${number}`;
  name: string;
  category: string;
  shortDescription: string;
  headline: string;
  description: string;
  status: {
    label: string;
    detail: string;
  };
  /**
   * `href: null` es un producto que todavía no tiene nada que abrir —ni tienda,
   * ni sitio, ni demo—. La ficha entonces no pinta botón ni enlace: dice que no
   * hay acceso público y por qué, en vez de mandar a una URL que no responde.
   * Hoy ningún perfil lo usa; se conserva para el siguiente que entre así.
   */
  access: {
    label: string;
    href: string | null;
    detail: string;
  };
  attribution: {
    state: "confirmed" | "unconfirmed";
    label: string;
    statement: string;
  };
  partners: readonly {
    name: string;
    role: string;
  }[];
  capabilities: readonly {
    title: string;
    description: string;
  }[];
  interface: {
    theme: "tributary" | "civic" | "legal" | "arbitration" | "livestock" | "mobility";
    eyebrow: string;
    primaryMetric: string;
    metricLabel: string;
    items: readonly {
      label: string;
      value: string;
      state?: "accent" | "muted";
    }[];
  };
  /**
   * Las fuentes públicas que respaldan lo que dice el perfil. Un producto sin
   * superficie pública no tiene ninguna que citar: la lista va VACÍA —no se
   * inventa una URL para llenarla— y lo que el perfil publica lo respalda
   * `declaration`. Así entró MiMotoYa el 26-oct-2026, hasta que tuvo sitio
   * público al día siguiente. Las dos cosas a la vez no: o hay fuentes, o hay
   * declaración (ver `profileEvidenceDate`).
   */
  sources: readonly WorkSource[];
  /**
   * Lo que declara INPLUX cuando no hay fuente pública: qué respalda y en qué
   * fecha se entregó. Es la fecha que publica el perfil en lugar de una
   * verificación, y la ficha la imprime como declaración, nunca como fuente.
   */
  declaration?: {
    label: string;
    supports: string;
    declaredAt: `${number}-${number}-${number}`;
  };
};

export const workProfiles = [
  {
    kind: "product-profile",
    slug: "tribai",
    number: "01",
    name: "Tribai",
    category: "Tributación",
    shortDescription:
      "Consulta tributaria con fuentes, vigencia y herramientas visibles.",
    headline: "Encontrar criterio tributario sin perder la fuente.",
    description:
      "Tribai reúne consulta y herramientas tributarias en un entorno orientado a revisar el sustento y la vigencia de la información.",
    status: {
      label: "Producto público",
      detail: "El sitio y sus herramientas se encuentran públicamente accesibles.",
    },
    access: {
      label: "Abrir asistente",
      href: "https://app.tribai.co/",
      detail: "El asistente tributario puede explorarse públicamente en el dominio oficial.",
    },
    attribution: {
      state: "confirmed",
      label: "Desarrollo de INPLUX",
      statement:
        "Tribai es un desarrollo de INPLUX. La autoría la declaramos nosotros: las fuentes de este perfil respaldan lo que el producto publica —capacidades, interfaz y disponibilidad—, no quién lo construyó.",
    },
    partners: [],
    capabilities: [
      {
        title: "Consulta con contexto",
        description:
          "La respuesta se presenta junto a referencias que permiten continuar la revisión.",
      },
      {
        title: "Fuentes visibles",
        description:
          "El producto expone el origen de la información para que la lectura no termine en una respuesta aislada.",
      },
      {
        title: "Vigencia",
        description:
          "La interfaz hace visible el estado temporal de la información tributaria.",
      },
      {
        title: "Herramientas",
        description:
          "Incluye utilidades especializadas que acompañan la consulta tributaria.",
      },
    ],
    interface: {
      theme: "tributary",
      eyebrow: "CONSULTA / TRIBUTARIA",
      primaryMetric: "4",
      metricLabel: "fuentes verificadas",
      items: [
        { label: "Art. 383 ET", value: "Vigente", state: "accent" },
        { label: "Confianza", value: "88% · Alta" },
        { label: "Cálculo", value: "7/7 coincidencias" },
      ],
    },
    sources: [
      {
        label: "Sitio oficial de Tribai",
        url: "https://tribai.co/",
        supports:
          "Existencia pública del producto, enfoque tributario, consulta, fuentes, vigencia y herramientas.",
        verifiedAt: "2026-12-16",
      },
      {
        label: "Asistente público de Tribai",
        url: "https://app.tribai.co/",
        supports:
          "Disponibilidad pública de la interfaz del asistente tributario mostrada en la captura.",
        verifiedAt: "2026-12-16",
      },
    ],
  },
  {
    kind: "product-profile",
    slug: "gobia",
    number: "02",
    name: "Gobia",
    category: "Gestión pública",
    shortDescription:
      "Información y seguimiento municipal reunidos en un solo entorno.",
    headline: "Hacer visible la operación de un municipio.",
    description:
      "Gobia organiza información y seguimiento municipal para apoyar la lectura de lo que ocurre en una entidad. Su sitio declara públicamente que es una solución de INPLUX y presenta una demostración del producto.",
    status: {
      label: "Piloto activo",
      detail: "Estado publicado por el producto al momento de la verificación.",
    },
    access: {
      label: "Abrir demo",
      href: "https://www.gobia.co/demo",
      detail: "La demo pública permite explorar el centro de mando con datos de Medellín.",
    },
    attribution: {
      state: "confirmed",
      label: "Solución de INPLUX",
      statement:
        "La relación con INPLUX está declarada públicamente en el sitio de Gobia. Este perfil documenta esa atribución sin convertirla en una afirmación de resultados.",
    },
    partners: [],
    capabilities: [
      {
        title: "Lectura municipal",
        description:
          "Reúne información que normalmente está distribuida entre dependencias y reportes.",
      },
      {
        title: "Seguimiento",
        description:
          "Permite observar asuntos, responsables y estados desde una vista común.",
      },
      {
        title: "Trazabilidad operativa",
        description:
          "Conserva contexto suficiente para comprender cómo avanza cada frente.",
      },
      {
        title: "Demostración",
        description:
          "El producto cuenta con una ruta pública para conocer su funcionamiento.",
      },
    ],
    interface: {
      theme: "civic",
      eyebrow: "MUNICIPIO / OPERACIÓN",
      primaryMetric: "16+",
      metricLabel: "fuentes conectadas",
      items: [
        // ⚠️ **Decía «Recaudo · 92,1% de la meta» y la demo no publica esa
        // cifra.** El centro de mando de `gobia.co/demo` publica «RECAUDO 89%
        // tributario» en su fila de indicadores y «Recaudo tributario 89,5% —
        // $3.869 de $4.325 MM» en el bloque de detalle; 3.869/4.325 = 89,5%, o
        // sea que el 89,5% ES el porcentaje de la meta. Comprobado dos veces:
        // en la captura del 21-jul-2026 que enmarca la ficha de producto y
        // contra la demo viva el 12-ago-2026. El 92,1% no aparece en ninguna
        // parte de la superficie pública del producto.
        //
        // Se corrige el dato y no la maquetación porque la ficha del deck
        // enseña el panel y la captura a la vez: dejarlo habría publicado dos
        // números distintos para la misma magnitud, en la misma pantalla,
        // delante del cliente.
        { label: "Recaudo tributario", value: "89,5% de la meta", state: "accent" },
        { label: "Reporte FUT", value: "15 minutos" },
        { label: "Estatuto municipal", value: "Beta activa" },
      ],
    },
    sources: [
      {
        label: "Sitio oficial de Gobia",
        url: "https://gobia.co/",
        supports:
          "Descripción del producto, atribución pública a INPLUX, estado de piloto y disponibilidad de demostración.",
        verifiedAt: "2026-12-16",
      },
      {
        label: "Demo pública de Gobia",
        url: "https://www.gobia.co/demo",
        supports:
          "Disponibilidad pública del mapa y el centro de mando fiscal mostrados en la captura.",
        verifiedAt: "2026-12-16",
      },
    ],
  },
  {
    kind: "product-profile",
    slug: "kelsen",
    number: "03",
    name: "Kelsen",
    category: "Derecho",
    shortDescription:
      "Análisis, redacción y monitoreo jurídico con trazabilidad.",
    headline: "Trabajar conocimiento jurídico con una ruta verificable.",
    description:
      "Kelsen presenta capacidades para investigar, analizar, redactar y monitorear trabajo jurídico conservando trazabilidad.",
    status: {
      label: "Explorador público",
      detail: "La biblioteca jurídica y sus filtros se encuentran públicamente accesibles.",
    },
    access: {
      label: "Abrir explorador",
      href: "https://kelsen.io/explorador",
      detail:
        "La biblioteca legal puede explorarse públicamente en kelsen.io.",
    },
    attribution: {
      state: "confirmed",
      label: "Desarrollo de INPLUX",
      statement:
        "Kelsen es un desarrollo de INPLUX. La autoría la declaramos nosotros: las fuentes de este perfil respaldan lo que el producto publica —capacidades, biblioteca y disponibilidad—, no quién lo construyó.",
    },
    partners: [],
    capabilities: [
      {
        title: "Análisis",
        description:
          "Organiza el estudio de documentos y preguntas jurídicas en una superficie de trabajo.",
      },
      {
        title: "Redacción",
        description:
          "Acompaña la construcción de documentos manteniendo el contexto de la investigación.",
      },
      {
        title: "Monitoreo",
        description:
          "Permite seguir asuntos y cambios relevantes dentro del trabajo jurídico.",
      },
      {
        title: "Trazabilidad",
        description:
          "Hace visible la ruta entre una afirmación, su documento y su fuente.",
      },
    ],
    interface: {
      theme: "legal",
      eyebrow: "EXPEDIENTE / ANÁLISIS",
      primaryMetric: "RUTA",
      metricLabel: "documental verificable",
      items: [
        { label: "Análisis", value: "Documento y contexto" },
        { label: "Redacción", value: "Evidencia vinculada", state: "accent" },
        { label: "Monitoreo", value: "Fuente oficial" },
      ],
    },
    sources: [
      {
        label: "Sitio oficial de Kelsen",
        url: "https://kelsen.io/",
        supports:
          "Presentación pública de capacidades de análisis, redacción, monitoreo y trazabilidad jurídica.",
        verifiedAt: "2026-12-16",
      },
      {
        label: "Explorador público de Kelsen",
        url: "https://kelsen.io/explorador?vigencia=modificado",
        supports:
          "Disponibilidad pública de la biblioteca legal, búsqueda, filtros y resultados del corpus; es la vista exacta usada en la captura.",
        verifiedAt: "2026-12-16",
      },
    ],
  },
  {
    kind: "product-profile",
    slug: "laudos",
    number: "04",
    name: "Laudos",
    category: "Arbitraje",
    shortDescription:
      "Búsqueda de laudos y jurisprudencia arbitral con criterio legal.",
    headline: "Explorar conocimiento arbitral con estructura.",
    description:
      "Laudos ofrece búsqueda sobre laudos y jurisprudencia arbitral. Su sitio atribuye el desarrollo técnico a INPLUX y el criterio legal a REDEK, y presenta el producto en beta abierta.",
    status: {
      label: "Beta abierta",
      detail: "Estado y modalidad de acceso publicados por el producto.",
    },
    access: {
      label: "Abrir laboratorio",
      href: "https://laudos.co/?view=predecir",
      detail: "El Laboratorio de Predicción puede explorarse públicamente en la beta abierta.",
    },
    attribution: {
      state: "confirmed",
      label: "Desarrollo técnico de INPLUX",
      statement:
        "La atribución pública separa responsabilidades: INPLUX realiza el desarrollo técnico y REDEK aporta el criterio legal.",
    },
    partners: [
      {
        name: "REDEK",
        role: "Criterio legal",
      },
      {
        name: "INPLUX",
        role: "Desarrollo técnico",
      },
    ],
    capabilities: [
      {
        title: "Búsqueda especializada",
        description:
          "Permite explorar laudos y jurisprudencia arbitral desde una consulta orientada al dominio.",
      },
      {
        title: "Criterio legal",
        description:
          "La estructura del producto se desarrolla junto a una contraparte especializada en la materia.",
      },
      {
        title: "Lectura de resultados",
        description:
          "Organiza coincidencias y referencias para continuar el análisis del documento.",
      },
      {
        title: "Beta abierta",
        description:
          "El acceso permite observar y evaluar el producto mientras sigue evolucionando.",
      },
    ],
    interface: {
      theme: "arbitration",
      eyebrow: "ARBITRAJE / BÚSQUEDA",
      primaryMetric: "5.447",
      metricLabel: "documentos del corpus",
      items: [
        { label: "Laudos", value: "2.660", state: "accent" },
        { label: "Consejo de Estado", value: "2.787" },
        { label: "Cobertura", value: "1985–2026" },
      ],
    },
    sources: [
      {
        label: "Sitio oficial de Laudos",
        url: "https://laudos.co/",
        supports:
          "Objeto del producto, beta abierta y atribución diferenciada entre INPLUX y REDEK.",
        verifiedAt: "2026-12-16",
      },
      {
        label: "Laboratorio de Predicción de Laudos",
        url: "https://laudos.co/?view=predecir",
        supports:
          "Disponibilidad pública del formulario de análisis arbitral mostrado en la captura.",
        verifiedAt: "2026-12-16",
      },
    ],
  },
  {
    kind: "product-profile",
    slug: "porkia",
    number: "05",
    name: "Porkia",
    category: "Porcicultura",
    shortDescription:
      "Lotes, cuido, sanidad y cuentas de una finca porcícola en una sola app.",
    headline: "Llevar una finca porcícola sin volver al cuaderno.",
    description:
      "Porkia reúne el seguimiento de lotes, el cuido, la sanidad y las cuentas de una finca porcícola en una aplicación móvil que funciona sin conexión y sincroniza los datos cuando vuelve la señal.",
    status: {
      // Verificado el 16-dic-2026: el sitio ya no habla de beta cerrada. Dice
      // que la app todavía no está en Google Play y avisa por WhatsApp cuando
      // salga; no publica fecha, así que aquí tampoco se promete una.
      label: "Próximamente en Google Play",
      detail:
        "La app todavía no está en Google Play. Será gratis, para Android y, por ahora, solo para fincas de Antioquia.",
    },
    access: {
      label: "Abrir demostración",
      href: "https://porkia.co/#probala",
      detail:
        "Las pantallas de la aplicación pueden recorrerse públicamente en el navegador, con datos de ejemplo. La aplicación todavía no se puede descargar: el sitio recibe el contacto de quien quiera que le avisen cuando salga.",
    },
    attribution: {
      state: "confirmed",
      label: "Desarrollo de INPLUX",
      statement:
        "Porkia es un desarrollo de INPLUX. La autoría la declaramos nosotros: las fuentes de este perfil respaldan lo que el producto publica —capacidades, demostración y modalidad de acceso—, no quién lo construyó.",
    },
    partners: [],
    capabilities: [
      {
        title: "Lotes y crecimiento",
        description:
          "Registra cada lote de cerdas con sus crías, el peso de los animales y el avance de la ceba.",
      },
      {
        title: "Cuido y bodega",
        description:
          "Lleva el inventario de bultos y su consumo por lote, y avisa cuando la bodega baja.",
      },
      {
        title: "Plan sanitario",
        description:
          "Programa vacunas, vermifugaciones e inspecciones, y recuerda cada una el día que corresponde.",
      },
    ],
    interface: {
      theme: "livestock",
      eyebrow: "FINCA / PORCÍCOLA",
      // La demostración pública corre sobre datos de ejemplo de una granja
      // ficticia: sus cifras describen el escenario de la demo, no el producto.
      // Por eso este bloque usa etiquetas cualitativas, como el de Kelsen.
      primaryMetric: "CERDO",
      metricLabel: "seguido desde el día del parto",
      items: [
        { label: "Cuido", value: "Bultos y consumo" },
        { label: "Sanidad", value: "Plan programado", state: "accent" },
        { label: "Cuentas", value: "Ingreso por lote" },
      ],
    },
    sources: [
      {
        label: "Sitio oficial de Porkia",
        url: "https://porkia.co/",
        supports:
          "Existencia pública del producto, alcance sobre lotes, cuido, sanidad y cuentas, funcionamiento sin conexión y la salida pendiente en Google Play para fincas de Antioquia.",
        verifiedAt: "2026-12-16",
      },
      {
        label: "Demostración pública de Porkia",
        url: "https://porkia.co/#probala",
        supports:
          "Disponibilidad pública de la demostración navegable con datos de ejemplo; es la vista exacta usada en la captura.",
        verifiedAt: "2026-12-16",
      },
    ],
  },
  {
    kind: "product-profile",
    slug: "mimotoya",
    number: "06",
    name: "MiMotoYa",
    category: "Movilidad",
    shortDescription:
      "Pedir un motocarro en Pácora, Caldas, con el precio claro antes de salir.",
    headline: "Pedir un motocarro con el precio claro desde el principio.",
    description:
      "MiMotoYa es una aplicación para iOS y Android con la que los habitantes de Pácora, Caldas, piden un motocarro: eligen un lugar del casco urbano o una ruta a las veredas, ven la tarifa antes de pedir y la aplicación avisa a los conductores cercanos.",
    status: {
      label: "Beta abierta",
      detail:
        "La aplicación está en beta abierta y se prueba con los conductores de Pácora antes de abrirse a todo el municipio.",
    },
    // Desde el 27-oct-2026 mimotoya.co responde con el sitio de la aplicación:
    // es el único acceso público. Las fichas de App Store y Google Play que
    // enlaza ese sitio responden 404 sin sesión, así que el perfil no las
    // enlaza: el botón lleva al sitio, nunca a una tienda.
    access: {
      label: "Abrir sitio",
      href: "https://mimotoya.co",
      detail:
        "El sitio público presenta la aplicación, sus tarifas y el municipio donde funciona.",
    },
    attribution: {
      state: "confirmed",
      label: "Desarrollo de INPLUX",
      statement:
        "MiMotoYa es un desarrollo de INPLUX, y su sitio público lo indica al pie. Las pantallas de esta ficha las entregó INPLUX.",
    },
    partners: [],
    capabilities: [
      {
        title: "Lugares con precio",
        description:
          "Cada barrio y sitio del casco urbano muestra su tarifa antes de pedir.",
      },
      {
        title: "Rutas a las veredas",
        description:
          "Las rutas rurales listan sus paradas, y el precio cambia según hasta dónde se va.",
      },
      {
        title: "Tarifa antes de pedir",
        description:
          "Se indica cuántas personas van y la aplicación muestra la tarifa total antes de confirmar el viaje.",
      },
      {
        title: "Conductor cercano",
        description:
          "Al pedir, la aplicación avisa a los motocarros cercanos y muestra el estado de la búsqueda.",
      },
    ],
    interface: {
      theme: "mobility",
      eyebrow: "VIAJE / MOTOCARRO",
      // Las pantallas muestran tarifas de un municipio concreto; este bloque
      // no las repite: usa etiquetas cualitativas, como Kelsen y Porkia.
      primaryMetric: "TARIFA",
      metricLabel: "a la vista antes de pedir",
      items: [
        { label: "Casco urbano", value: "Lugares con precio" },
        { label: "Veredas", value: "Rutas por paradas", state: "accent" },
        { label: "Pedido", value: "Aviso a conductores" },
      ],
    },
    // Hasta el 26-oct-2026 este perfil no tenía fuentes y lo sostenía una
    // declaración de INPLUX. Con el sitio público pasa a tener fuente, y la
    // declaración sale: el perfil lleva una u otra, nunca las dos.
    sources: [
      {
        label: "Sitio oficial de MiMotoYa",
        url: "https://mimotoya.co",
        supports:
          "Existencia pública de la aplicación, la prueba con los conductores de Pácora antes de abrirse a todo el municipio, la tarifa oficial fijada por la Alcaldía con pago en efectivo, la elección de lugar o ruta antes de pedir y la atribución del desarrollo a INPLUX.",
        verifiedAt: "2026-10-27",
      },
    ],
  },
] as const satisfies readonly WorkProfile[];

export const workDirectory = [
  ...workProfiles.map((profile) => ({
    name: profile.name,
    category: profile.category,
    status: profile.status.label,
    attribution: profile.attribution.label,
    href: `/trabajo/${profile.slug}` as const,
    hasProfile: true as const,
  })),
] as const;

/**
 * La fecha que publica un perfil: la verificación más reciente de sus fuentes
 * o, si no tiene ninguna, la de la declaración de INPLUX. Un perfil sin las dos
 * no compila nada útil y revienta aquí en vez de publicar «0000-00-00».
 */
export function profileEvidenceDate(profile: WorkProfile): `${number}-${number}-${number}` {
  if (profile.sources.length > 0) {
    return profile.sources.reduce(
      (latest, source) => (source.verifiedAt > latest ? source.verifiedAt : latest),
      profile.sources[0].verifiedAt,
    );
  }
  if (profile.declaration) {
    return profile.declaration.declaredAt;
  }
  throw new Error(`El perfil ${profile.slug} no tiene fuentes ni declaración`);
}

export function getWorkProfile(slug: string) {
  return workProfiles.find((profile) => profile.slug === slug);
}
