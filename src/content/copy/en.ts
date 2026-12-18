import {
  companyNavigationEn,
  productNavigationEn,
  sectorNavigationEn,
  siteNavigationEn,
} from "@/content/navigation.en";
import type { HomeCopy } from "./types";

/**
 * Copy inglés de la HOME (`/en`).
 *
 * La estructura es idéntica a la ruta española: los mismos componentes, las
 * mismas secciones y los mismos identificadores de fragmento. Cambia el idioma
 * y la entidad que firma la página: `/en` habla desde INPLUX LLC, la sociedad
 * de Miami que presta los servicios en el exterior, con el equipo de ingeniería
 * de INPLUX S.A.S. en Medellín.
 *
 * El menú y el pie apuntan a las páginas inglesas (`navigation.en.ts`). Los
 * enlaces a rutas que solo existen en español van marcados con `hrefLang` para
 * no prometer una traducción que no publicamos.
 */

export const homeCopyEn: HomeCopy = {
  locale: "en_US",
  htmlLang: "en-US",
  workPath: "/en/work",

  header: {
    skipToContent: "Skip to content",
    brandLabel: "INPLUX, go to the start of the page",
    navigationLabel: "Main navigation",
    mobileNavigationLabel: "Mobile navigation",
    mobileMenuLabel: "Explore INPLUX",
    openMenu: "Open menu",
    closeMenu: "Close menu",
    contactCta: "Start a project",
    contactCtaMobile: "Start a project",
    menuNote: "You don't need a defined scope to begin.",
    navigation: siteNavigationEn,
    languageSwitch: { label: "Español", href: "/", hrefLang: "es" },
    homeHref: "/en",
    contactHref: "/en/contact",
  },

  footer: {
    heading: "Footer",
    tagline: "We develop and implement the AI transformation of companies and institutions across Latin America.",
    groups: [
      {
        label: "Products",
        ariaLabel: "Documented products",
        items: productNavigationEn.map(([label, href]) => ({ label, href })),
        more: { label: "All products", href: "/en/work" },
      },
      {
        label: "Sectors",
        ariaLabel: "Sectors",
        items: sectorNavigationEn.map(({ label, href }) => ({ label, href })),
      },
      {
        label: "Company",
        ariaLabel: "Company",
        // Security goes in the footer, not the menu: it is a reference page.
        items: [
          ...companyNavigationEn.map((item) => ({
            label: item.label,
            href: item.href,
            hrefLang: "hrefLang" in item ? item.hrefLang : undefined,
          })),
          { label: "Security", href: "/en/security" },
        ],
      },
    ],
    contactLabel: "Contact",
    contactAriaLabel: "Contact",
    contactCta: "Start a project",
    contactHref: "/en/contact",
    email: "gerencia@inplux.co",
    linkedInLabel: "LinkedIn",
    locations: ["INPLUX LLC · Miami, Florida", "Engineering by INPLUX S.A.S. · Medellín, Colombia"],
    languageNote: "Team and press pages are published in Spanish.",
    copyright: "INPLUX LLC · INPLUX S.A.S.",
    closingLine: "Software with judgment and human direction.",
  },

  contactDialog: {
    eyebrow: "Let's start with the problem",
    titleLead: "What do you need to ",
    titleEmphasis: "build",
    titleTail: "?",
    description:
      "Tell us what should change. You don't need to arrive with requirements or a defined scope.",
    closeLabel: "Close contact form",
  },

  contactForm: {
    dialogLabel: "Contact form in dialog",
    sectionLabel: "Contact form on the page",
    nameLabel: "Name",
    emailLabel: "Email",
    organizationLabel: "Company or institution",
    organizationOptional: "optional",
    needLabel: "What kind of need do you have?",
    needOptions: [
      "Launch a digital product",
      "Improve an operation",
      "Automate work and knowledge",
      "I'm not sure yet",
    ],
    needDefault: "I'm not sure yet",
    challengeLabel: "What problem do you need to solve?",
    challengePlaceholder:
      "Tell us the problem, who lives with it and what should change.",
    note: "We use this information only to reply to you.",
    privacyLink: "How we look after data",
    privacyHref: "/en/security",
    submit: "Send message",
    sending: "Sending…",
    sent: "We received your message. Someone from the team will reply to your email.",
    errorInvalid:
      "Check the details: one is missing or has a format we don't recognize.",
    errorRateLimited:
      "Several messages arrived in a row from your connection. Wait a few minutes and try again.",
    errorSend: "We couldn't send the message.",
    retry: "Try again",
    errorMailLead: "You can also write to",
    preparedNote:
      "The draft is ready. If your email application did not open, you can copy the message and send it through whichever channel you prefer.",
    preparedOpen: "Open the draft again",
    copyAction: "Copy the prepared message",
    copySuccess: "Message copied. You can paste it wherever you prefer.",
    copyFailure:
      "We couldn't copy it automatically. The message is selected below.",
    manualCopyLabel: "Message prepared for manual copying",
    mailSubject: "New software challenge · {organization}",
    mailFieldName: "Name",
    mailFieldOrganization: "Company or institution",
    mailFieldOrganizationEmpty: "Not provided",
    mailFieldNeed: "Type of need",
    mailChallengeHeading: "Challenge:",
    mailTo: "To",
    mailSubjectLabel: "Subject",
  },

  hero: {
    eyebrow: "AI DEVELOPMENT AND IMPLEMENTATION · MIAMI, FLORIDA",
    titleLines: ["AI transformation", "that reaches production."],
    leadSentences: [
      "Our own products and implementation teams for companies and institutions across Latin America.",
      "AI accelerates the work. Expert people direct and validate the critical decisions.",
    ],
    primaryCta: "Start a project",
    secondaryCta: "See real work",
    statement: "SOFTWARE STARTS WITH THE PROBLEM",
    signalAriaLabel: "Interactive visual of the flow from a real problem to software in production",
    signalMeta: [
      "INPUT / CONTEXT",
      "MOVE THE CURSOR TO EXPLORE",
      "OUTPUT / PRODUCT IN OPERATION",
    ],
    signalStages: [
      { number: "01", title: "REAL PROBLEM", detail: "PEOPLE + CONTEXT" },
      { number: "02", title: "BUILD", detail: "DESIGN + ENGINEERING" },
      { number: "03", title: "IN PRODUCTION", detail: "MEASURE + EVOLVE" },
    ],
    signalAxis: "BUILD / 01",
  },


  howWeWork: {
    eyebrow: "HOW WE WORK",
    title: "From diagnosis to production, with the same team.",
    lead: "Our engineers work inside the client's systems and teams.",
    steps: [
      {
        number: "01",
        title: "We integrate",
        detail: "We connect the systems, records, spreadsheets and APIs that already exist.",
      },
      {
        number: "02",
        title: "We build",
        detail: "We design and develop the product on our own software and model base.",
      },
      {
        number: "03",
        title: "We implement",
        detail: "We put it into operation with the people who use it and keep improving it.",
      },
    ],
    cta: "Start a project",
  },

  partnerWall: {
    eyebrow: "TECHNOLOGY PARTNERS",
    title: "We build on the infrastructure and models that set the standard.",
    note: "Brands published with registered permission.",
  },

  heroStats: {
    ariaLabel: "Site figures, computed from the published content",
    products: {
      label: "Products in the portfolio",
      detail: "{documented} documented + {inDevelopment} in development",
    },
    profiles: {
      label: "Profiles with verified sources",
      detail: "Last verified · {date}",
    },
    organizations: {
      label: "Organizations · real relationships",
      detail: "Team experience and alliances",
    },
    press: {
      label: "Publications and appearances",
      detail: "Media · forums · research · columns",
    },
  },

  allyNotice: {
    eyebrow: "EL DÍA D ALLIES",
    title: "We are an ally of El Día D.",
    lead: "The invasion of knowledge reaches Medellín: one day to put capital, technology, energy and health in the same room.",
    whenLabel: "WHEN",
    when: "Wednesday, 14 October 2026",
    whereLabel: "WHERE",
    where: "Auditorio Fundadores · Universidad EAFIT · Medellín",
    roleLabel: "OUR PART",
    role: "Software · From a real problem to production",
    alliesEyebrow: "ALONGSIDE",
    allyNotes: {
      veronorte: "Capital · A bridge to global venture capital",
      eafit: "Venue · Where thinking starts from first principles",
      makeno: "Logistics",
      mbs: "Trusts and offshore entities · Less friction",
      macrowise: "Epistemic Capital · Macro and geopolitics for LATAM",
      celsia: "Energy · The physical floor of everything else",
    },
    cta: "See El Día D",
    dismiss: "Stay on INPLUX",
    closeLabel: "Close the notice",
    dialogLabel: "INPLUX is an ally of El Día D, 14 October 2026 in Medellín",
  },
  clientWall: {
    eyebrow: "REAL RELATIONSHIPS",
    title: "Who we have worked with.",
    lead: "Public institutions, companies and organizations the team has built, operated or supported systems for.",
    partners: "Partnerships & programs",
    programsLegal:
      "© 2026 NVIDIA, the NVIDIA logo, and NVIDIA Inception are trademarks and/or registered trademarks of NVIDIA Corporation in the U.S. and other countries.",
    groups: {
      public: "Public institutions",
      private: "Healthcare providers and private companies",
      municipal: "Municipalities",
    },
    pause: "Pause logos",
    play: "Play logos",
  },

  experienceRail: {
    ribbonAriaLabel: "INPLUX products, each with its source.",
    ribbonEyebrow: "PRODUCTS / WORK",
    ribbonTitle: "What we've built.",
    directoryEyebrow: "EVIDENCE / ATTRIBUTION",
    directoryName: "Directory",
    directoryDetail: " documented products",
    logoWallAriaLabel: "Organizations INPLUX has worked with.",
    statementEyebrow: "REAL RELATIONSHIPS",
    statementTitle: "EXPERIENCE AND ALLIANCES",
    relationExperience: "Experience",
    clientNotes: {
      "/brand/clients/sonda.png": "Technology partner",
      "/brand/clients/universidad-de-medellin.png": "Academic R&D partner",
      "/brand/clients/beamery.svg": "Research partner",
      "/brand/clients/nvidia-inception-program.svg": "Program member",
      "/brand/clients/langfuse.svg": "Startup program",
      "/brand/clients/exa.svg": "Startup program",
      "/brand/clients/alcaldia-buritica.png": "Territorial public management",
      "/brand/clients/alcaldia-yali.png": "Territorial public management",
      "/brand/clients/alcaldia-santo-domingo.png": "Territorial public management",
      "/brand/clients/alcaldia-el-bagre.png": "Territorial public management",
      "/brand/clients/alcaldia-valparaiso.png": "Territorial public management",
      "/brand/clients/alcaldia-vegachi.png": "Territorial public management",
      "/brand/clients/hospital-san-camilo-de-lelis.png": "Public health · Vegachí",
      "/brand/clients/esp-caracoli.png": "Household utilities",
      "/brand/clients/ederem.png": "Municipal development · Buriticá",
      "/brand/clients/inca-ingenieros.png": "Engineering and consulting",
      "/brand/clients/creame.png": "Entrepreneurship and innovation",
      "/brand/clients/alcaldia-caucasia.png": "Territorial public management",
      "/brand/clients/alcaldia-caracoli.png": "Territorial public management",
      "/brand/clients/alcaldia-san-roque.png": "Territorial public management",
      "/brand/clients/hospital-san-pio-x.png": "Public health · Caracolí",
      "/brand/clients/corantioquia.png": "Regional environmental authority",
      "/brand/clients/maria-cano.png": "Higher education and health",
      "/brand/clients/esumer.png": "Higher education and entrepreneurship",
      "/brand/clients/ipsmedic.png": "Health service provider",
      "/brand/clients/parque-arvi.png": "Tourism, territory and sustainability",
      "/brand/clients/experience-03.png": "Inter-institutional services",
      "/brand/clients/politecnico-jaime-isaza.png": "Public higher education",
      "/brand/clients/politecnico-tecnova.png": "Technical and technological education",
      "/brand/clients/experience-04.png": "Territorial cooperation",
      "/brand/clients/experience-05.png": "Business operations",
      "/brand/clients/experience-07.png": "Technology for public management",
      "/brand/clients/municipio-cisneros.png": "Territorial public management",
    },
    productCategories: {
      tribai: "Taxation",
      gobia: "Public management",
      kelsen: "Law",
      laudos: "Arbitration",
      porkia: "Pig farming",
      mimotoya: "Mobility",
    },
    productStatuses: {
      tribai: "Public product",
      gobia: "Active pilot",
      kelsen: "Public explorer",
      laudos: "Open beta",
      porkia: "Coming soon to Google Play",
      mimotoya: "Open beta",
    },
  },

  factoryScrolly: {
    disclosure: "Interactive demo · illustrative data",
    sceneDisclosure: "Demo / 04 stages",
    eyebrow: "01 / THE FACTORY, LIVE",
    titleLead: "Software built to ",
    titleEmphasis: "evolve.",
    lead: "We don't assemble isolated screens. We build a system where context, product and engineering move together until useful software is running in production.",
    timelineAriaLabel: "Stages of the factory",
    introStatus: "Introduction to the factory",
    stageStatus: "Stage {index} of {total}: {label}. {title}.",
    steps: [
      {
        index: "01",
        label: "YOUR CHALLENGE",
        title: "Understand",
        copy: "We observe the context, listen to the people involved and make visible the problem that is genuinely worth solving.",
        signals: ["PEOPLE / CONTEXT", "RULES / FRICTION"],
      },
      {
        index: "02",
        label: "THE PRODUCT",
        title: "Give it shape",
        copy: "We turn what we learned into priorities, flows and an experience that can be tested before it scales.",
        signals: ["FLOWS / DECISIONS", "INTERFACE / PROTOTYPE"],
      },
      {
        index: "03",
        label: "THE FACTORY",
        title: "Build",
        copy: "Design, engineering and applied intelligence work as a single system, with human review at every critical point.",
        signals: ["DESIGN / ENGINEERING", "AI / HUMAN REVIEW"],
      },
      {
        index: "04",
        label: "IN PRODUCTION",
        title: "Evolve",
        copy: "We release a useful version, watch how it behaves and decide with you what to improve based on real evidence.",
        signals: ["DATA / LEARNING", "OPERATION / EVOLUTION"],
      },
    ],
  },

  products: {
    eyebrow: "02 / REAL WORK",
    titleLead: "Every product publishes ",
    titleEmphasis: "its evidence.",
    lead: "What is in production, what is in pilot, what is in beta. The screenshots come from each product's public pages and the panels use the data those pages publish.",
    buildLabel: "Build",
    verifiedLabel: "Verified {date}",
    profileCta: "See profile",
    captureLabel: "Real screenshot · {name}",
    captureVerified: "Official URL · verified {date}",
    previewAriaLabel: "{name} interface panel with data published by the product",
    inDevelopmentLabel: "In development",
    disclosure: "Screenshots of public pages, not recreations. The panels show data each product publishes.",
    capabilityTitles: {
      "tribai:0": "Query with context",
      "tribai:1": "Visible sources",
      "tribai:2": "Validity",
      "tribai:3": "Tools",
      "gobia:0": "Municipal reading",
      "gobia:1": "Follow-up",
      "gobia:2": "Operational traceability",
      "gobia:3": "Demo",
      "kelsen:0": "Analysis",
      "kelsen:1": "Drafting",
      "kelsen:2": "Monitoring",
      "kelsen:3": "Traceability",
      "laudos:0": "Specialised search",
      "laudos:1": "Legal judgment",
      "laudos:2": "Reading results",
      "laudos:3": "Open beta",
      "porkia:0": "Batches and growth",
      "porkia:1": "Feed and storeroom",
      "porkia:2": "Health plan",
      "porkia:3": "Accounts per batch",
      "mimotoya:0": "Places with a price",
      "mimotoya:1": "Routes to the villages",
      "mimotoya:2": "Fare before ordering",
      "mimotoya:3": "A nearby driver",
    },
    capabilityDescriptions: {
      "tribai:0": "The answer comes with references that allow the review to continue.",
      "tribai:1": "The product exposes where the information comes from, so reading does not end in an isolated answer.",
      "tribai:2": "The interface makes the temporal status of tax information visible.",
      "tribai:3": "Includes specialised utilities that accompany the tax query.",
      "gobia:0": "Gathers information usually spread across departments and reports.",
      "gobia:1": "Matters, owners and states from a shared view.",
      "gobia:2": "Enough context to understand how each front is moving.",
      "gobia:3": "A public route to see how it works.",
      "kelsen:0": "Organises the study of legal documents and questions on one work surface.",
      "kelsen:1": "Supports building documents while keeping the research context.",
      "kelsen:2": "Lets you follow matters and relevant changes within legal work.",
      "kelsen:3": "Makes the route between a claim, its document and its source visible.",
      "laudos:0": "Explore arbitral awards and case law from a domain-oriented query.",
      "laudos:1": "The product's structure is developed with a counterpart specialised in the subject.",
      "laudos:2": "Organises matches and references to continue analysing the document.",
      "laudos:3": "Access allows the product to be observed and evaluated while it keeps evolving.",
      "porkia:0": "Records each batch of sows with their litters, the animals' weight and fattening progress.",
      "porkia:1": "Keeps the inventory of feed sacks and their use per batch, and warns when the storeroom runs low.",
      "porkia:2": "Schedules vaccines, deworming and inspections, and reminds you of each one on its day.",
      "porkia:3": "Gathers sales, kilos delivered and income to read what each batch returned.",
      "mimotoya:0": "Every neighbourhood and spot in the town centre shows its fare before you order.",
      "mimotoya:1": "Rural routes list their stops, and the price changes with how far you go.",
      "mimotoya:2": "You say how many people are going and the app shows the total fare before you confirm the trip.",
      "mimotoya:3": "When you order, the app notifies nearby motocarro drivers and shows how the search is going.",
    },
    headlines: {
      tribai: "Finding tax judgment without losing the source.",
      gobia: "Making a municipality's operation visible.",
      kelsen: "Working with legal knowledge along a verifiable route.",
      laudos: "Exploring arbitral knowledge with structure.",
      porkia: "Running a pig farm without going back to the notebook.",
      mimotoya: "Ordering a motocarro with the price clear from the start.",
    },
    descriptions: {
      tribai:
        "Tribai brings tax queries and tools together in an environment built to review the basis and validity of the information.",
      gobia:
        "Gobia organises municipal information and follow-up to support reading what is happening in an institution. Its site publicly states that it is an INPLUX solution and presents a product demo.",
      kelsen:
        "Kelsen presents capabilities to research, analyse, draft and monitor legal work while keeping traceability.",
      laudos:
        "Laudos offers search over arbitral awards and case law. Its site attributes the technical development to INPLUX and the legal judgment to REDEK, and presents the product as an open beta.",
      porkia:
        "Porkia gathers batch tracking, feed, animal health and the accounts of a pig farm in a mobile app that works offline and syncs the data when the signal returns.",
      mimotoya:
        "MiMotoYa is an iOS and Android app that people in Pácora, Caldas, use to order a motocarro: they pick a place in the town centre or a route to the rural villages, see the fare before ordering, and the app notifies nearby drivers.",
    },
    accessLabels: {
      tribai: "Open assistant",
      gobia: "Open demo",
      kelsen: "Open explorer",
      laudos: "Open lab",
      porkia: "Open demo",
      mimotoya: "Open site",
    },
  },

  apiChapter: {
    eyebrow: "03 / INTEGRATION",
    titleLead: "Ready to integrate.",
    titleTail: "Built to ",
    titleEmphasis: "evolve.",
    lead: "We build software that talks to what your organization already uses and leaves a clear foundation for whatever comes next.",
    capabilities: [
      [
        "Clear interfaces and APIs",
        "Every integration has a contract that can be understood and verified.",
      ],
      [
        "Security by design",
        "Identity, permissions and traceability are defined from the start.",
      ],
      [
        "Observable integrations",
        "We know what happened, when and why, without depending on black boxes.",
      ],
      [
        "Living documentation",
        "The product and its documentation evolve as a single piece.",
      ],
    ],
    primaryCta: "Let's talk about your architecture",
    secondaryCta: "See the factory",
    demoAriaLabel: "Demo for creating a project in INPLUX Factory",
    demoDisclosure: "INTERACTIVE DEMO · ILLUSTRATIVE DATA",
    createProjectComment: "// CREATE PROJECT",
    environmentLabel: "ENV / SANDBOX",
    regionLabel: "REGION / LATAM-01",
    copyEndpoint: "Copy endpoint",
    copiedEndpoint: "Endpoint copied",
    copiedTitle: "Copied",
    copyEndpointAnnouncement: "Endpoint copied to the clipboard.",
    copyEndpointFailure: "The endpoint could not be copied.",
    sandboxReady: "SANDBOX READY",
    creatingProject: "CREATING PROJECT…",
    projectCreated: "PROJECT CREATED",
    runRequest: "RUN REQUEST",
    running: "RUNNING",
    runAgain: "RUN AGAIN",
    responseReadyLabel: "READY",
    responseCreatedLabel: "201 / CREATED",
    responseFields: [
      ["PROJECT", "IX-0718"],
      ["NEXT GATE", "CONTEXT / 01"],
      ["TRACE", "ENABLED"],
    ],
    openInFactoryRun: "OPEN IX-0718 IN FACTORY RUN",
  },

  sectors: {
    eyebrow: "04 / WHERE WE WORK",
    title: "Two contexts. One product standard.",
    publicEyebrow: "PUBLIC SECTOR / 01",
    publicTitle: "Services that hold the collective together.",
    publicCopy:
      "We digitize service, information and follow-up so the operation becomes clearer, more connected and traceable.",
    publicItems: [
      "Service and procedures",
      "Management and follow-up",
      "Data for deciding",
    ],
    publicCta: "Let's talk about a public challenge",
    privateEyebrow: "PRIVATE SECTOR / 02",
    privateTitle: "Products that move the business.",
    privateCopy:
      "We build products and internal tools that turn processes, knowledge and data into an operation that can grow.",
    privateItems: [
      "Digital products",
      "Internal operations",
      "Automation with control",
    ],
    privateCta: "Let's talk about a private challenge",
  },

  sectorStrip: {
    ariaLabel: "Sectors we work in",
    eyebrow: "03 / WHERE WE WORK",
    title: "Sectors with a page of their own.",
    items: [
      {
        label: "Healthcare",
        detail: "Software for healthcare providers: patient app, remote monitoring, integration with the clinical record, help desk.",
        href: "/en/sectors/health",
        note: null,
      },
      {
        label: "Public sector",
        detail: "Territorial entities, public finance and municipal management.",
        href: "/en/sectors/public-sector",
        note: null,
      },
      {
        label: "Companies",
        detail: "Operations, data and digital products for private companies.",
        href: "/en/sectors/business",
        note: null,
      },
    ],
  },

  build: {
    eyebrow: "05 / HOW WE WORK",
    title: "A factory designed to deliver.",
    lead: "Technology changes fast. Our way of working is designed to learn without losing clarity, accountability or control.",
    deliveryChecks: [
      [
        "Problem and outcome first",
        "We align purpose, people and evidence before defining the scope.",
      ],
      [
        "Design and engineering together",
        "A single working table reduces hand-offs and late decisions.",
      ],
      [
        "Frequent demonstrations",
        "You see software running and decide with something concrete in front of you.",
      ],
      [
        "Intelligence under supervision",
        "AI accelerates the work; human judgment keeps the direction.",
      ],
      [
        "Measurement in production",
        "Every version produces signals for deciding what is worth evolving.",
      ],
    ],
    primaryCta: "Start a project",
    secondaryCta: "See the factory",
    capabilitiesEyebrow: "06 / MADE TO MOVE",
    capabilitiesTitle: "Delivery pace, without losing judgment or control.",
    capabilities: [
      [
        "01",
        "Purpose before scope",
        "We start from the problem and the expected outcome, not from a closed list of screens.",
      ],
      [
        "02",
        "A single working table",
        "Context, design and engineering decide together to reduce loss of information.",
      ],
      [
        "03",
        "Intelligence under supervision",
        "AI systems accelerate research, code and testing; the decisions remain under human direction.",
      ],
      [
        "04",
        "Evidence to evolve",
        "Every version in use produces signals that guide the next product decision.",
      ],
    ],
    factoryRun: {
      regionAriaLabel:
        "INPLUX Factory Run. Select a phase to inspect its execution.",
      demoFlag: "INTERACTIVE DEMO",
      demoFlagDetail: "ILLUSTRATIVE DATA",
      runLabel: "RUN IX-0718",
      runOwnerAriaLabel: "Owner Cristian Espinal",
      railAriaLabel: "Factory Run navigation",
      projectLabel: "PROJECT",
      projectName: "Permit portal",
      projectMeta: "IX-0718 · RUNNING",
      phasesLabel: "DELIVERY PHASES",
      phaseTabsAriaLabel: "Phases of the factory",
      runActive: "RUN ACTIVE",
      breadcrumbProject: "Project",
      breadcrumbPhase: "Phase",
      scrollableDetailAriaLabel: "Scrollable detail of the {phase} phase",
      inspectorAriaLabel: "Inspector for {phase}",
      phasePrefix: "INPLUX FACTORY · PHASE",
      ownerLabel: "OWNER",
      gateProgressAriaLabel: "Progress of the {gate} gate",
      gateLabel: "GATE",
      boardPriorities: "3 VISIBLE PRIORITIES",
      propertiesTitle: "Properties",
      gateFieldLabel: "Gate",
      milestoneFieldLabel: "Milestone",
      updatedFieldLabel: "Updated",
      activityTitle: "Activity",
      activityCount: "2 RECENT",
      authorityLabel: "DIRECTION",
      authorityNote: "AI proposes and executes. A person keeps the decision.",
      scrollCue: "SWIPE FOR MORE DETAIL",
      runApiLabel: "RUN API",
      syncedLabel: "DATA SYNCED",
      announcement: "Active phase: {phase}. Status {status}.",
      phases: [
        {
          code: "01",
          id: "CTX-07",
          title: "Context",
          status: "ALIGNED",
          statusTone: "approved",
          summary:
            "We bring conversations, constraints and evidence together so the outcome has a shared definition.",
          progress: 84,
          boardLabel: "Context evidence",
          boardNote: "4 items · 1 needs a decision",
          owner: "Cristian Espinal",
          ownerInitials: "CE",
          gate: "Shared outcome",
          milestone: "Definition / Jul 19",
          updated: "09:12 COT",
          metrics: [
            { label: "Actors", value: "12", detail: "mapped" },
            { label: "Rules", value: "18", detail: "traced" },
            { label: "Friction", value: "06", detail: "prioritized" },
          ],
          workItems: [
            {
              id: "CTX-12",
              type: "BRIEF",
              title: "The outcome that must change",
              detail:
                "Cut the intake of a complete request from 11 days to 4.",
              state: "approved",
              stateLabel: "Approved",
              owner: "CE",
            },
            {
              id: "CTX-15",
              type: "PEOPLE",
              title: "Map of actors and authority",
              detail:
                "Citizens, technical review and legal approval, connected.",
              state: "approved",
              stateLabel: "Traced",
              owner: "ME",
            },
            {
              id: "CTX-18",
              type: "FRICTION",
              title: "Identity validation",
              detail: "Define an exception for documents that read incompletely.",
              state: "review",
              stateLabel: "Review",
              owner: "LP",
            },
            {
              id: "CTX-21",
              type: "EVIDENCE",
              title: "Success threshold",
              detail:
                "80% complete the flow unassisted on the first session.",
              state: "ready",
              stateLabel: "Ready",
              owner: "AG",
            },
          ],
          activity: [
            {
              initials: "ME",
              actor: "María E.",
              action: "connected 3 rules to the validation flow",
              time: "08:58",
              state: "approved",
            },
            {
              initials: "LP",
              actor: "Laura P.",
              action: "requested legal judgment on CTX-18",
              time: "08:41",
              state: "review",
            },
            {
              initials: "CE",
              actor: "Cristian E.",
              action: "set the outcome and its threshold",
              time: "Yesterday",
              state: "ready",
            },
          ],
          command: "inplux context lock --outcome service-adoption",
        },
        {
          code: "02",
          id: "PRD-18",
          title: "Product",
          status: "VALIDATING",
          statusTone: "active",
          summary:
            "We make the solution visible before building it: flows, decisions and prototypes people can try.",
          progress: 68,
          boardLabel: "Product plan",
          boardNote: "4 stories · session 03 under way",
          owner: "Ana Gómez",
          ownerInitials: "AG",
          gate: "Understandable flow",
          milestone: "Prototype / Jul 22",
          updated: "11:46 COT",
          metrics: [
            { label: "Flows", value: "04", detail: "modelled" },
            { label: "Tests", value: "09", detail: "completed" },
            { label: "Clarity", value: "8.7", detail: "out of 10" },
          ],
          workItems: [
            {
              id: "PRD-31",
              type: "FLOW",
              title: "File a request",
              detail: "Intake, validation and confirmation in a single journey.",
              state: "approved",
              stateLabel: "Validated",
              owner: "AG",
            },
            {
              id: "PRD-34",
              type: "PROTOTYPE",
              title: "Tracking inbox",
              detail: "Status, next steps and evidence visible for every case.",
              state: "active",
              stateLabel: "Testing",
              owner: "SM",
            },
            {
              id: "PRD-37",
              type: "DECISION",
              title: "Recovering a request",
              detail:
                "Two alternatives still open after testing with 5 people.",
              state: "review",
              stateLabel: "Decide",
              owner: "CE",
            },
            {
              id: "PRD-40",
              type: "CONTENT",
              title: "Validation messages",
              detail: "Plain language reviewed; accessibility check pending.",
              state: "queued",
              stateLabel: "Queued",
              owner: "LP",
            },
          ],
          activity: [
            {
              initials: "SM",
              actor: "Santiago M.",
              action: "published prototype 0.8",
              time: "11:46",
              state: "active",
            },
            {
              initials: "AG",
              actor: "Ana G.",
              action: "closed 3 usability findings",
              time: "10:22",
              state: "approved",
            },
            {
              initials: "CE",
              actor: "Cristian E.",
              action: "scheduled the decision for PRD-37",
              time: "09:54",
              state: "review",
            },
          ],
          command: "inplux prototype test --flow citizen-onboarding",
        },
        {
          code: "03",
          id: "BLD-42",
          title: "Build",
          status: "ASSEMBLING",
          statusTone: "active",
          summary:
            "Design and engineering work on the same system, with specialized assistants and human review at every gate.",
          progress: 57,
          boardLabel: "Changes in integration",
          boardNote: "3 changes · CI running",
          owner: "Mateo Ríos",
          ownerInitials: "MR",
          gate: "Verifiable quality",
          milestone: "Candidate / Jul 25",
          updated: "14:08 COT",
          metrics: [
            { label: "Changes", value: "38", detail: "integrated" },
            { label: "Coverage", value: "92%", detail: "critical paths" },
            { label: "Assistants", value: "04", detail: "supervised" },
          ],
          workItems: [
            {
              id: "PR-184",
              type: "MERGE REQUEST",
              title: "feat/intake-validation",
              detail: "17 files · +426 −118 · commit a91e2f7",
              state: "active",
              stateLabel: "CI 7/9",
              owner: "MR",
            },
            {
              id: "BLD-46",
              type: "CONTRACT",
              title: "Filing schema v3",
              detail:
                "Compatibility, permissions and error responses verified.",
              state: "approved",
              stateLabel: "Approved",
              owner: "JV",
            },
            {
              id: "BLD-51",
              type: "QUALITY",
              title: "Keyboard reading of the form",
              detail: "Focus-order failure detected on the Documents step.",
              state: "blocked",
              stateLabel: "Blocks",
              owner: "SM",
            },
            {
              id: "BLD-55",
              type: "REVIEW",
              title: "Human approval of changes",
              detail: "Product reviews the scope before enabling the merge.",
              state: "queued",
              stateLabel: "Assigned",
              owner: "AG",
            },
          ],
          activity: [
            {
              initials: "JV",
              actor: "Juan V.",
              action: "approved the service contract",
              time: "14:08",
              state: "approved",
            },
            {
              initials: "QA",
              actor: "Quality assistant",
              action: "reported the keyboard block on BLD-51",
              time: "13:52",
              state: "blocked",
            },
            {
              initials: "MR",
              actor: "Mateo R.",
              action: "requested human review of the merge",
              time: "13:31",
              state: "review",
            },
          ],
          command: "inplux build run --quality-gates strict",
        },
        {
          code: "04",
          id: "RLS-09",
          title: "Release",
          status: "READY",
          statusTone: "ready",
          summary:
            "We ship with evidence, observability and a clear rollback path. Production is part of the product too.",
          progress: 96,
          boardLabel: "Release operation",
          boardNote: "Candidate 09 · approval on record",
          owner: "Laura Pérez",
          ownerInitials: "LP",
          gate: "Safe production",
          milestone: "Release / Jul 26",
          updated: "16:32 COT",
          metrics: [
            { label: "Gates", value: "08/08", detail: "approved" },
            { label: "Errors", value: "0.08%", detail: "last 30 min" },
            { label: "Response", value: "184ms", detail: "p95" },
          ],
          workItems: [
            {
              id: "RLS-09",
              type: "ARTIFACT",
              title: "Candidate 2026.07.26-rc.3",
              detail: "SHA 55c9d11 · signed image · SBOM attached.",
              state: "approved",
              stateLabel: "Signed",
              owner: "LP",
            },
            {
              id: "DEP-28",
              type: "DEPLOYMENT",
              title: "Production · BOG region",
              detail: "100% available · 3 healthy replicas.",
              state: "ready",
              stateLabel: "Healthy",
              owner: "MR",
            },
            {
              id: "OBS-14",
              type: "OBSERVABILITY",
              title: "SLO of the filing flow",
              detail: "99.96% availability · no regressions detected.",
              state: "active",
              stateLabel: "Live",
              owner: "JV",
            },
            {
              id: "RBK-03",
              type: "ROLLBACK",
              title: "Snapshot and procedure",
              detail: "Last rehearsal completed in 02:18.",
              state: "approved",
              stateLabel: "Verified",
              owner: "CE",
            },
          ],
          activity: [
            {
              initials: "CE",
              actor: "Cristian E.",
              action: "authorized the move to production",
              time: "16:32",
              state: "ready",
            },
            {
              initials: "LP",
              actor: "Laura P.",
              action: "signed artifact RLS-09",
              time: "16:21",
              state: "approved",
            },
            {
              initials: "MR",
              actor: "Mateo R.",
              action: "verified the rollback path",
              time: "15:48",
              state: "approved",
            },
          ],
          command: "inplux release --production --human-approved",
        },
      ],
    },
  },

  team: {
    eyebrow: "05 / WHO ANSWERS",
    titleLead: "Two directions: ",
    titleEmphasis: "judgment and product.",
    lead: "Based in Medellín, Colombia. One decides what gets built; the other directs how it gets built.",
    profileCta: "See profile",
    linkedInLabel: "LinkedIn",
    roles: {
      "jaime-alonso-cano-pino": "CEO AND FOUNDER",
      "cristian-espinal-maya": "CTO",
    },
    focuses: {
      "jaime-alonso-cano-pino": "Strategy; tax, financial and institutional judgment.",
      "cristian-espinal-maya": "Product, technology architecture and artificial intelligence.",
    },
    bios: {
      "jaime-alonso-cano-pino": "Directs the strategy and the judgment with which INPLUX decides what to build.",
      "cristian-espinal-maya":
        "Leads how the products get built: design, software, data and artificial intelligence as a single system.",
    },
  },

  press: {
    eyebrow: "04 / PRESS AND CONVERSATIONS",
    titleLead: "The work also enters the ",
    titleEmphasis: "conversation.",
    archiveLink: "See the archive",
    storyLang: "es",
    storyNote:
      "Headlines keep their original Spanish; the summaries are ours, in English.",
    sourceAction: "Go to the source",
    externalLabel: "{title} — {outlet} (opens in a new tab)",
    categories: {
      Medios: "Media",
      "Escenarios públicos": "Public forums",
      Investigación: "Research",
      "Ideas firmadas": "Signed ideas",
      Proyectos: "Projects",
    },
    formats: {
      Entrevista: "Interview",
      Prensa: "Press",
      "Selección editorial": "Editorial pick",
      Panel: "Panel",
      Hackathon: "Hackathon",
      Patrocinio: "Sponsorship",
      Cumbre: "Summit",
      Ranking: "Ranking",
      Preprint: "Preprint",
      "Working paper": "Working paper",
      "Columna firmada": "Signed column",
      Lanzamiento: "Launch",
      Charla: "Talk",
    },
    bylines: {
      "Curaduría editorial: The Commonplace":
        "Editorial curation: The Commonplace",
      "Entrevista a Jaime Alonso Cano Pino":
        "Interview with Jaime Alonso Cano Pino",
      "Nota sobre investigación de Cristian Espinal Maya y Santiago Jiménez Londoño":
        "Report on research by Cristian Espinal Maya and Santiago Jiménez Londoño",
    },
    editorialStatuses: {
      "San Francisco · Charla en el Consulado General de Colombia":
        "San Francisco · Talk at the Consulate General of Colombia",
      "Johannesburgo · Plataforma de SE Holdings en producción":
        "Johannesburg · SE Holdings platform in production",
      "Publicación del equipo · no es cobertura independiente":
        "Published by the team · not independent coverage",
      "Participación en panel · programa oficial del evento":
        "Panel participation · official event programme",
      "Selección editorial externa": "External editorial selection",
      "Publicada por Notas Al Poniente": "Published by Notas Al Poniente",
      "Working paper · no revisado por pares":
        "Working paper · not peer reviewed",
      "Preprint · no revisado por pares": "Preprint · not peer reviewed",
      "Nota editorial externa sobre investigación del equipo":
        "External editorial note about the team's research",
      "Oncolife · IPSmedic · Ranking anual de Dinero por ventas de 2025":
        "Oncolife · IPSmedic · Dinero's annual ranking by 2025 sales",
      "Encuentro de Online Dispute Resolution · Boston":
        "Online Dispute Resolution meeting · Boston",
      "Medellín · Patrocinio en la categoría Software":
        "Medellín · Sponsorship in the Software category",
      "San José, California · Cumbre 9 y 10 de diciembre · Government Town Hall el 11":
        "San José, California · Summit on 9 and 10 December · Government Town Hall on the 11th",
    },
    summaries: {
      "balam-labs-lanzamiento":
        "Balam Labs is the lab through which we publish open research on how much real work artificial intelligence can take on today. Its first index, the Agent Delegability Index, covers 433 occupations and 146 countries.",
      "ia-america-latina-san-francisco":
        "On 10 December we presented “The State of the Art of AI in LATAM” at the Consulate General of Colombia in San Francisco: a data-driven reading of the distance between the region and the frontier of artificial intelligence, and of what can be built from there.",
      "seagricolas-sudafrica":
        "For SE Holdings in Johannesburg we built seagricolas.com, the platform they use to hire out their farm machinery fleet, always with an operator. A catalogue of 37 units, per-hectare rates, a map of the areas where the fleet works and online requests made by month, because planting waits for the first rain.",
      "clientes-5000-dinero-2026":
        "The ranking gathers the companies that sold more than COP 62,164 million in 2025. Oncolife, an oncology institution in Bogotá, and IPSmedic, a healthcare provider with 23 sites in Valle del Cauca, are on the list. We work with both.",
      "odr-2026-hackathon-amparo":
        "At the ODR meeting at Harvard Business School we took Amparo.help to the hackathon run by the American Arbitration Association and odr.com at Suffolk University: a prototype for resolving healthcare disputes without lawyers or court costs, with the final decision in human hands.",
      "dia-d-2026-aliado-software":
        "We joined 10ampro's El Día D alongside Veronorte, Universidad EAFIT, Makeno, MBS & Associates, MacroWise and Celsia.",
      "govai-coalition-summit-2026":
        "The summit brings together governments and teams building AI for the public sector: trends, ethical practice, data management and real applications.",
      "ia-arbitraje-congreso-cca":
        "Cristian Espinal took part in panel 11 of the 14th National and International Arbitration Congress, held in Medellín.",
      "commonplace-ia-trabajo":
        "Workforce Futures, an international newsletter, selected two of the team's papers on human capital and people-centred AI.",
      "tribai-cerebro-tributario":
        "A conversation about how Tribai started, the problem of looking for tax knowledge across scattered documents, and how the product was built.",
    },
    visualSignals: {
      "clientes-5000-dinero-2026": "The 5,000 largest companies · Dinero 2026",
      "odr-2026-hackathon-amparo": "Harvard Business School / Boston",
      "dia-d-2026-aliado-software": "El Día D allies",
      "govai-coalition-summit-2026": "San Jose Convention Center",
      "ia-arbitraje-congreso-cca": "14th Congress / Medellín",
      "commonplace-ia-trabajo": "WEEKLY RESEARCH DIGEST",
      "tribai-cerebro-tributario": "TRIBAI / INTERVIEW",
    },
    imageAlts: {
      "odr-2026-hackathon-amparo":
        "Harvard Business School sign at Soldiers Field Park, Boston",
      "ia-arbitraje-congreso-cca":
        "Panel 11 of the 14th National and International Arbitration Congress: four panellists on stage under the screen with the panel title",
      "commonplace-ia-trabajo": "The Commonplace symbol",
      "tribai-cerebro-tributario":
        "Cover of the Tribai interview published by Al Poniente",
    },
    publishedLabels: {
      "balam-labs-lanzamiento": "16 DEC 2026",
      "ia-america-latina-san-francisco": "10 DEC 2026",
      "clientes-5000-dinero-2026": "20 SEP 2026",
      "odr-2026-hackathon-amparo": "JUN 2026",
      "dia-d-2026-aliado-software": "14 OCT 2026",
      "govai-coalition-summit-2026": "09 DEC 2026",
      "ia-arbitraje-congreso-cca": "07 MAY 2026",
      "commonplace-ia-trabajo": "06 APR 2026",
      "tribai-cerebro-tributario": "24 MAR 2026",
    },
    markName: "THE COMMONPLACE",
    statCopy: "of formal employees choose the hours they work",
    statEyebrow: "Finding / Colombia",
    panelScenario: "Public forum",
    panelPlace: "Medellín / CO",
    panelLive: "LIVE",
    paperEyebrow: "INPLUX / RESEARCH",
    paperCode: "OPEN PAPER",
    paperFoot: "Read · compare · cite",
    archiveIdeas: "IDEAS",
    visualCodes: {
      "clientes-5000-dinero-2026": "Clients in the ranking",
      "dia-d-2026-aliado-software": "Software ally",
      "govai-coalition-summit-2026": "09–11 Dec",
    },
    eventEyebrows: {
      "govai-coalition-summit-2026": "Upcoming · December 2026",
    },
  },

  contact: {
    eyebrow: "06 / THE NEXT PRODUCT",
    titleLead: "Let's build what ",
    titleEmphasis: "comes next.",
    lead: "Tell us the problem, who lives with it and what should change.",
    entityStatement:
      "INPLUX LLC is a limited liability company with its office in Miami, Florida. From there we provide software services to clients abroad, with the engineering team of INPLUX S.A.S. in Medellín, Colombia.",
    cta: "Start a project",
    heroCtaAriaLabel: "Start a project",
    email: "gerencia@inplux.co",
    copyAction: "copy",
    copyDone: "copied",
    linkedInLabel: "LinkedIn ↗",
    locations: ["Miami, Florida · United States", "Medellín, Antioquia · Colombia"],
  },

  v5: {
    heroSecondaryCta: "See who with",
    proof: {
      laudosUnit: "documents in the Laudos corpus",
      sourceLabel: "Source: the product's public profile",
      portfolioSourceLabel: "Source: product directory",
      wallSourceLabel: "Source: relationship wall",
    },
    process: {
      eyebrow: "From diagnosis to production",
      title: "From the first workflow to the day it runs on its own.",
      deliverableLabel: "Deliverable",
      phases: [
        {
          title: "Diagnosis",
          detail: "We map the workflow, the data and who decides.",
          deliverable: "Workflow map and prioritized case",
        },
        {
          title: "Pilot",
          detail: "We build on real data with a group of users.",
          deliverable: "Version in use and measured baseline",
        },
        {
          title: "Production",
          detail: "We integrate with the client's systems, with access control and logging.",
          deliverable: "System in operation",
        },
        {
          title: "Operation",
          detail: "We measure, fix and expand with the client's team.",
          deliverable: "Results dashboard and next step",
        },
      ],
    },
    products: {
      eyebrow: "Our own products",
      title: "Six products built by INPLUX.",
      lead: "Each one started with a client's problem.",
      openCta: "See product",
      allCta: "See all products",
    },
    latam: {
      eyebrow: "Where we build",
      title: "From Medellín, for Latin America.",
      lead: "Engineering happens in Medellín; the work happens inside each client's systems and teams.",
    },
    sectors: {
      eyebrow: "Where we work",
      title: "Every sector has its rules. The system follows them.",
      items: [
        {
          title: "Public sector",
          detail: "Municipalities, local governments and municipal finance: fiscal data, procurement and follow-up.",
          href: "/en/sectors/public-sector",
        },
        {
          title: "Healthcare",
          detail: "Healthcare providers: patient app, remote monitoring, clinical record integration.",
          href: "/en/sectors/health",
        },
        {
          title: "Legal and tax",
          detail: "Firms, accountants and legal teams: sourced answers, validity and case law.",
          href: "/en/sectors/legal-tax",
        },
        {
          title: "Companies",
          detail: "Operations, data and digital products for private companies.",
          href: "/en/sectors/business",
        },
      ],
    },
    audit: {
      eyebrow: "Evidence",
      title: "What an institution can review, line by line.",
      items: [
        {
          title: "A source for every answer",
          detail: "Every result keeps the document, article or record that supports it.",
        },
        {
          title: "Traceable model calls",
          detail: "We log which model answered, with what context and when.",
        },
        {
          title: "Governed access",
          detail: "Roles, organizational sign-in and per-user activity logs.",
        },
      ],
      techEyebrow: "Technology we build with",
      techNote:
        "Trademarks of their owners, named to describe our technical stack; no commercial partnership implied.",
    },
    press: {
      eyebrow: "Press and conversations",
      title: "The work also enters the conversation.",
      readCta: "Read",
      archiveCta: "See the press archive",
    },
    team: {
      eyebrow: "Who answers",
      title: "Two directions: judgment and product.",
    },
    contactEyebrow: "The next product",
  },
};
