// AutoShuttersControl for HA: overview page (as the ASC Configuration and
// Information Summary in FHEM). Plain web component, no build step.

const TEXTS = {
  en: {
    title: "AutoShuttersControl",
    summary: "Configuration and information summary",
    linked: "Linked sensors and values",
    link_remove: "Remove link",
    link_hint: "Moves the entity for every cover, profile and the global settings that use it in this field.",
    refresh: "Refresh",
    updated: "Updated",
    covers: "Cover",
    profile: "Profile",
    next_up: "Next morning drive",
    next_down: "Next night drive",
    up_mode: "Morning by",
    down_mode: "Evening by",
    presence: "Residents up / down",
    shading_mode: "Shading",
    party: "Party mode",
    lockout: "Lock-out",
    last: "Last drive",
    position: "Position",
    target: "Target",
    blocked: "Not driven because",
    shading: "Shading info",
    window: "Window",
    residents: "Residents",
    state: "State",
    entity: "Entity",
    value: "Value",
    setting: "Setting",
    used_by: "Used by",
    changed: "Changed",
    global: "Global",
    on: "on",
    off: "off",
    sun: "Sun",
    azimuth: "azimuth",
    elevation: "elevation",
    forecast: "Forecast today",
    house: "House status",
    switches: "Switches",
    protections: "Protection",
    none: "–",
    missing: "missing",
    override: "manual until",
    paused: "pause",
    automatic_off: "control by ASC off",
    simulation: "simulation",
    hot_day: "hot day",
    holiday_day: "holiday (weekend times)",
    tv: "TV privacy",
    interval: "next drive after the minimum interval",
    quiet: "quiet hours",
    error: "AutoShuttersControl is not loaded.",
    tab_overview: "Overview",
    tab_edit: "Edit covers",
    tab_globals: "Globals",
    quick: "Control",
    quick_show: "Show control",
    quick_hide: "Hide control",
    q_automatic: "Automatic",
    q_pause: "Pause",
    q_lock: "Lock",
    sun_in: "sun on the window",
    sun_off: {
      direction: "sun not in the window direction",
      low: "sun too low",
      high: "sun too high",
      hidden: "sun behind an obstacle",
      unknown: "sun position unknown",
    },
    window_dir: "window",
    sun_range: "sun",
    compass: ["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
    sun_out: "sun not on the window",
    shading_off: {
      global: "INFO: shading is switched off globally",
      cover: "shading is off for this cover",
      residents: "no shading for the current residents status",
      time: "outside the shading time",
      night: "no shading at night",
    },
    since: "since",
    until: "until",
    globals: "Global settings",
    globals_hint: "Values without the mark “default” are set in the global settings. Covers and profiles can have their own values.",
    globals_change: "Change: integration → Configure",
    globals_edit: "Edit",
    default_value: "default",
    onb: {
      title: "Getting started",
      optional: "optional",
      later: "Later",
      hide: "Hide",
      show: "Show the getting started checklist",
      more: "Next: profiles, shading, import from FHEM",
      guide: "Getting started guide",
      usage: "User guide",
      docs_lang: "en/getting-started.md",
      usage_lang: "en/usage.md",
      steps: {
        covers: ["Add covers", "Choose the covers AutoShuttersControl drives. From then on they open in the morning and close in the evening by the sun.", "Add covers"],
        sensors: ["Sensors of the house", "Workday, brightness, weather: with them the covers know about weekends, light and heat. Without them they drive by the sun.", "Open the integration"],
        first_drive: ["First drive", "Wait for the next drive, or switch on Simulation to see every decision in the logbook without anything moving.", "Simulation"],
        card: ["Card on the dashboard", "Edit dashboard → Add card → Custom → AutoShuttersControl. Reload the page once if it is missing.", ""],
        windows: ["Window contacts", "With contacts a cover ventilates when the window is open and does not lock you out at the patio door.", "Edit covers"],
      },
    },
    sw: {
      automatic: "Automatic",
      weekend_times: "Weekend times",
      morning: "Morning drive",
      evening: "Night drive",
      pause: "Pause",
      comfort: "Comfort",
      shading: "Shading",
      self_defense: "Self defense",
      party: "Party",
      advent: "Advent",
      hardware_lock: "Hardware lock",
      simulation: "Simulation",
      holiday: "Holiday",
    },
    prot: { rain: "waterdrops", wind: "wind", frost: "frost", rain_window: "rain" },
    brightness: "Brightness",
    columns: "Columns",
    columns_default: "Default",
    bar: "Info bar",
    temperature: "Outside",
    wind: "Wind",
    rain: "Rain",
    day: "Today",
    season: "Season",
    sun_times: "Sun times",
    sunrise: "sunrise",
    sunset: "sunset",
    winter_on: "winter",
    winter_off: "no winter",
    paused_until: "Pause until",
    act_apply: "All to target",
    act_override: "End all overrides",
    act_advent: "Release deferred drives",
    act_pause: "Pause 1 h",
    rain_state: { on: "rain", rain: "rain", off: "dry", dry: "dry", soon: "soon" },
    day_type: { workday: "workday", free: "day off", holiday: "calendar holiday", vacation: "Holiday" },
    help: "Help",
    help_page: "en/help.md",
    tip: {
      version: "Installed version of AutoShuttersControl",
      menu: "Show or hide the Home Assistant sidebar",
      help: "Step-by-step help on GitHub (opens in a new tab)",
      refresh: "Load the values again",
      tab_overview: "All covers with their settings and current states",
      tab_globals: "Settings that apply to all covers unless a profile or cover has its own value",
      tab_edit: "Change the settings of one or several covers",
      columns: "Choose the columns of the table (stored in this browser)",
      bar: "Choose the values of the info bar (stored in this browser)",
      temperature: "Outdoor temperature now",
      wind: "Wind speed now",
      rain: "Rain sensor now",
      day: "Kind of today: workday, day off (weekend or public holiday), calendar holiday or Holiday (switch)",
      season: "Winter (24 hour mean below the winter limit) and covers on their alternative profile",
      sun_times: "Sunrise and sunset today",
      act_apply: "Drive every cover to its target now",
      act_override: "End the manual override of every cover; they drive to their target",
      act_advent: "Advent: do the deferred evening drives now",
      act_pause: "Pause all automatic drives for one hour",
      quick: "Show or hide the switches of every cover, the buttons for all covers and the choice of columns and info bar",
      sun: "Position of the sun now: direction (azimuth, 180° = south) and height above the horizon",
      forecast: "Highest temperature of the weather forecast for today (used for hot days and smart shading)",
      house: "Residents status of the whole house (from the residents sensors)",
      protections: "Protections active now: rain (at an open window), wind, frost",
      brightness: "Current brightness of the global brightness sensors",
      sw: {
        automatic: "Off: ASC does not drive any cover",
        weekend_times: "Off: the workday times apply on every day, also at weekends and on public holidays",
        morning: "Off: no opening in the morning",
        evening: "Off: no closing in the evening",
        pause: "No automatic drives; when it ends the covers drive to their target",
        comfort: "A fully open window drives its cover to the comfort position",
        shading: "Off: no shading for all covers",
        self_defense: "Covers with an open window close when nobody is at home",
        party: "Covers with Respect party mode do not drive automatically while it is on (protections do)",
        advent: "Advent to January: the evening closing waits until it is released",
        hardware_lock: "Off: the actuator lock at the open door (lock-out protection hard) is not used",
        simulation: "Decisions are written to the logbook, nothing moves",
        holiday: "Holiday: morning and evening drives shift by random minutes, counts as nobody at home",
      },
      cols: {
        covers: "Name and profile of the cover; below: special states such as manual, pause or protections",
        quick: "Switches of this cover: automatic, pause, lock",
        next_up: "When the cover opens next",
        next_down: "When the cover closes next",
        up_mode: "What decides the opening: time, brightness, sun, entity or schedule",
        down_mode: "What decides the closing: time, brightness, sun, entity or schedule",
        presence: "What the residents status does in the morning / evening",
        shading_mode: "When the cover shades; below: window direction and sun range",
        party: "Party mode for this cover",
        lockout: "Lock-out protection: the cover does not close while the door is open",
        last: "Reason and position of the last drive",
        position: "Current position (100 % = open); below: slats and last change",
        target: "Where ASC wants the cover now, and why",
        blocked: "Why the cover is not at the target",
        shading: "Shading state; below: brightness, threshold and sun",
        window: "Window state from the contacts",
        residents: "Residents status for this cover and its sensors",
        entity: "Linked entity; click for its details",
        value: "Current state of the entity",
        setting: "Field the entity is used in",
        used_by: "Covers and profiles that use the entity",
        changed: "Last change of the state",
      },
      q_automatic: "Off: ASC does not drive this cover",
      q_pause: "No automatic drives of this cover for a while",
      q_lock: "Hold the cover or force it open or closed",
      globals_edit: "Edit the global settings",
    },
  },
  de: {
    title: "AutoShuttersControl",
    summary: "Übersicht der Einstellungen und Zustände",
    linked: "Verknüpfte Sensoren und Werte",
    link_remove: "Verknüpfung entfernen",
    link_hint: "Verschiebt die Entität bei allen Rollläden, Profilen und den globalen Einstellungen, die sie in diesem Feld nutzen.",
    refresh: "Aktualisieren",
    updated: "Stand",
    covers: "Rollladen",
    profile: "Profil",
    next_up: "Nächstes Öffnen",
    next_down: "Nächstes Schließen",
    up_mode: "Morgens nach",
    down_mode: "Abends nach",
    presence: "Bewohner auf / zu",
    shading_mode: "Beschattung",
    party: "Partymodus",
    lockout: "Aussperrschutz",
    last: "Letzte Fahrt",
    position: "Position",
    target: "Ziel",
    blocked: "Nicht gefahren wegen",
    shading: "Beschattung Info",
    window: "Fenster",
    residents: "Bewohner",
    state: "Zustand",
    entity: "Entität",
    value: "Wert",
    setting: "Einstellung",
    used_by: "Verwendet von",
    changed: "Geändert",
    global: "Global",
    on: "an",
    off: "aus",
    sun: "Sonne",
    azimuth: "Richtung",
    elevation: "Höhe",
    forecast: "Vorhersage heute",
    house: "Haus-Status",
    switches: "Schalter",
    protections: "Schutz",
    none: "–",
    missing: "fehlt",
    override: "Hand bis",
    paused: "Pause",
    automatic_off: "Steuerung per ASC aus",
    simulation: "Simulation",
    hot_day: "heißer Tag",
    holiday_day: "Ferientag (Wochenendzeiten)",
    tv: "TV-Sichtschutz",
    interval: "nächste Fahrt nach dem Mindestabstand",
    quiet: "Ruhezeit",
    error: "AutoShuttersControl ist nicht geladen.",
    tab_overview: "Übersicht",
    tab_edit: "Rollläden bearbeiten",
    tab_globals: "Global",
    quick: "Steuern",
    quick_show: "Steuern einblenden",
    quick_hide: "Steuern ausblenden",
    q_automatic: "Automatik",
    q_pause: "Pause",
    q_lock: "Sperre",
    sun_in: "Sonne im Fensterbereich",
    sun_off: {
      direction: "Sonne nicht in Fensterrichtung",
      low: "Sonne zu tief",
      high: "Sonne zu hoch",
      hidden: "Sonne hinter einem Hindernis",
      unknown: "Sonnenstand unbekannt",
    },
    window_dir: "Fenster",
    sun_range: "Sonne",
    compass: ["N", "NO", "O", "SO", "S", "SW", "W", "NW"],
    sun_out: "Sonne nicht im Fensterbereich",
    shading_off: {
      global: "INFO: Beschattung ist global ausgeschaltet",
      cover: "Beschattung für diesen Rollladen aus",
      residents: "keine Beschattung beim aktuellen Bewohnerstatus",
      time: "außerhalb der Beschattungszeit",
      night: "keine Beschattung in der Nacht",
    },
    since: "seit",
    until: "bis",
    globals: "Globale Einstellungen",
    globals_hint: "Werte ohne den Zusatz „Standard“ sind in den globalen Einstellungen gesetzt. Rollläden und Profile können eigene Werte haben.",
    globals_change: "Ändern: Integration → Konfigurieren",
    globals_edit: "Bearbeiten",
    default_value: "Standard",
    onb: {
      title: "Erste Schritte",
      optional: "optional",
      later: "Später",
      hide: "Ausblenden",
      show: "Checkliste „Erste Schritte“ zeigen",
      more: "Weiter: Profile, Beschattung, Umstieg von FHEM",
      guide: "Anleitung Erste Schritte",
      usage: "Bedienungsanleitung",
      docs_lang: "de/erste-schritte.md",
      usage_lang: "de/bedienung.md",
      steps: {
        covers: ["Rollläden hinzufügen", "Wähle die Rollläden, die AutoShuttersControl fahren soll. Ab dann öffnen sie morgens und schließen abends nach der Sonne.", "Rollläden hinzufügen"],
        sensors: ["Sensoren des Hauses", "Arbeitstag, Helligkeit, Wetter: Damit kennen die Rollläden Wochenende, Licht und Hitze. Ohne fahren sie nach der Sonne.", "Integration öffnen"],
        first_drive: ["Erste Fahrt", "Warte auf die nächste Fahrt oder schalte die Simulation ein: Dann steht jede Entscheidung im Logbuch, ohne dass sich etwas bewegt.", "Simulation"],
        card: ["Karte aufs Dashboard", "Dashboard bearbeiten → Karte hinzufügen → Benutzerdefiniert → AutoShuttersControl. Fehlt sie, die Seite einmal neu laden.", ""],
        windows: ["Fensterkontakte", "Mit Kontakten lüftet ein Rollladen bei offenem Fenster und sperrt dich an der Terrassentür nicht aus.", "Rollläden bearbeiten"],
      },
    },
    sw: {
      automatic: "Automatik",
      weekend_times: "Wochenendzeiten",
      morning: "Öffnen morgens",
      evening: "Schließen abends",
      pause: "Pause",
      comfort: "Komfort",
      shading: "Beschattung",
      self_defense: "Selbstschutz",
      party: "Party",
      advent: "Advent",
      hardware_lock: "Hardware-Sperre",
      simulation: "Simulation",
      holiday: "Urlaub",
    },
    prot: { rain: "Wassertropfen", wind: "Wind", frost: "Frost", rain_window: "Regen" },
    brightness: "Helligkeit",
    columns: "Spalten",
    columns_default: "Standard",
    bar: "Leiste",
    temperature: "Außen",
    wind: "Wind",
    rain: "Regen",
    day: "Heute",
    season: "Saison",
    sun_times: "Sonnenzeiten",
    sunrise: "Aufgang",
    sunset: "Untergang",
    winter_on: "Winter",
    winter_off: "kein Winter",
    paused_until: "Pause bis",
    act_apply: "Alle zum Ziel",
    act_override: "Alle Übersteuerungen beenden",
    act_advent: "Aufgeschobene Fahrten freigeben",
    act_pause: "Pause 1 h",
    rain_state: { on: "Regen", rain: "Regen", off: "trocken", dry: "trocken", soon: "bald" },
    day_type: { workday: "Arbeitstag", free: "frei", holiday: "Ferientag", vacation: "Urlaub" },
    help: "Hilfe",
    help_page: "de/hilfe.md",
    tip: {
      version: "Installierte Version von AutoShuttersControl",
      menu: "Seitenleiste von Home Assistant ein- oder ausblenden",
      help: "Schritt-für-Schritt-Hilfe auf GitHub (öffnet einen neuen Tab)",
      refresh: "Werte neu laden",
      tab_overview: "Alle Rollläden mit Einstellungen und aktuellem Zustand",
      tab_globals: "Einstellungen für alle Rollläden, solange ein Profil oder Rollladen keinen eigenen Wert hat",
      tab_edit: "Einstellungen eines oder mehrerer Rollläden ändern",
      columns: "Spalten der Tabelle auswählen (in diesem Browser gespeichert)",
      bar: "Werte der Leiste auswählen (in diesem Browser gespeichert)",
      temperature: "Außentemperatur jetzt",
      wind: "Windgeschwindigkeit jetzt",
      rain: "Regensensor jetzt",
      day: "Art des Tages: Arbeitstag, frei (Wochenende oder Feiertag), Ferientag (Kalender) oder Urlaub (Schalter)",
      season: "Winter (24-Stunden-Mittel unter der Wintergrenze) und Rollläden im Alternativprofil",
      sun_times: "Sonnenaufgang und -untergang heute",
      act_apply: "Alle Rollläden jetzt auf ihr Ziel fahren",
      act_override: "Handübersteuerung aller Rollläden beenden; sie fahren auf ihr Ziel",
      act_advent: "Advent: die aufgeschobenen Abendfahrten jetzt fahren",
      act_pause: "Alle automatischen Fahrten eine Stunde pausieren",
      quick: "Schalter jedes Rollladens, Knöpfe für alle Rollläden und die Auswahl von Spalten und Leiste ein- oder ausblenden",
      sun: "Sonnenstand jetzt: Richtung (Azimut, 180° = Süden) und Höhe über dem Horizont",
      forecast: "Höchsttemperatur der Wettervorhersage für heute (für heiße Tage und die smarte Beschattung)",
      house: "Bewohner-Status des ganzen Hauses (aus den Bewohner-Sensoren)",
      protections: "Gerade aktive Schutzfunktionen: Regen (bei offenem Fenster), Wind, Frost",
      brightness: "Aktuelle Helligkeit der globalen Helligkeitssensoren",
      sw: {
        automatic: "Aus: ASC fährt keinen Rollladen",
        weekend_times: "Aus: an jedem Tag die Arbeitstag-Zeiten, auch am Wochenende und an Feiertagen",
        morning: "Aus: kein Öffnen am Morgen",
        evening: "Aus: kein Schließen am Abend",
        pause: "Keine automatischen Fahrten; danach fahren die Rollläden in ihren Zielzustand",
        comfort: "Ein ganz offenes Fenster fährt seinen Rollladen auf die Position Komfort",
        shading: "Aus: keine Beschattung für alle Rollläden",
        self_defense: "Rollläden mit offenem Fenster schließen, wenn niemand zu Hause ist",
        party: "Rollläden mit Respect Partymode fahren nicht automatisch, solange an (Schutzfunktionen schon)",
        advent: "Advent bis Januar: Das Schließen am Abend wartet, bis es freigegeben wird",
        hardware_lock: "Aus: die Aktor-Sperre bei offener Tür (Aussperrschutz hart) wird nicht genutzt",
        simulation: "Entscheidungen kommen ins Logbuch, nichts fährt",
        holiday: "Urlaub: Morgen- und Abendfahrt verschieben sich zufällig, zählt als niemand zu Hause",
      },
      cols: {
        covers: "Name und Profil des Rollladens; darunter besondere Zustände wie Hand, Pause oder Schutz",
        quick: "Schalter dieses Rollladens: Automatik, Pause, Sperre",
        next_up: "Wann der Rollladen als Nächstes öffnet",
        next_down: "Wann der Rollladen als Nächstes schließt",
        up_mode: "Was das Öffnen bestimmt: Zeit, Helligkeit, Sonne, Entität oder Zeitplan",
        down_mode: "Was das Schließen bestimmt: Zeit, Helligkeit, Sonne, Entität oder Zeitplan",
        presence: "Was der Bewohner-Status morgens / abends bewirkt",
        shading_mode: "Wann der Rollladen beschattet; darunter Fensterrichtung und Sonnenbereich",
        party: "Partymodus für diesen Rollladen",
        lockout: "Aussperrschutz: Der Rollladen schließt nicht, solange die Tür offen ist",
        last: "Grund und Position der letzten Fahrt",
        position: "Aktuelle Position (100 % = offen); darunter Lamellen und letzte Änderung",
        target: "Wo ASC den Rollladen gerade haben will, und warum",
        blocked: "Warum der Rollladen nicht auf dem Ziel steht",
        shading: "Beschattungszustand; darunter Helligkeit, Schwelle und Sonne",
        window: "Fensterzustand aus den Kontakten",
        residents: "Bewohner-Status für diesen Rollladen und seine Sensoren",
        entity: "Verknüpfte Entität; Klick zeigt Details",
        value: "Aktueller Zustand der Entität",
        setting: "Feld, in dem die Entität genutzt wird",
        used_by: "Rollläden und Profile, die die Entität nutzen",
        changed: "Letzte Änderung des Zustands",
      },
      q_automatic: "Aus: ASC fährt diesen Rollladen nicht",
      q_pause: "Eine Zeit lang keine automatischen Fahrten dieses Rollladens",
      q_lock: "Rollladen halten oder auf bzw. zu erzwingen",
      globals_edit: "Globale Einstellungen bearbeiten",
    },
  },
};

// Columns of the cover table that can be switched off (the name is always shown)
const COLUMNS = [
  "next_up", "next_down", "up_mode", "down_mode", "presence", "shading_mode", "party", "lockout",
  "last", "position", "target", "blocked", "shading", "window", "residents",
];
const COLUMNS_DEFAULT = COLUMNS.filter((k) => k !== "party" && k !== "residents");
const COLUMNS_KEY = "autoshutterscontrol-columns";

// Items of the info bar above the table; day, season and sun times only on request
const BAR_ITEMS = [
  "sun", "forecast", "house", "brightness", "protections", "temperature", "wind", "rain",
  "day", "season", "sun_times",
];
const BAR_DEFAULT = BAR_ITEMS.filter((k) => !["day", "season", "sun_times"].includes(k));
const BAR_KEY = "autoshutterscontrol-bar";

// Documentation on GitHub (help, guides)
const DOCS = "https://github.com/steigerbalett/ha-autoshutterscontrol/blob/main/docs/";

// The editor tab lives in its own file (same version as this one)
let editorLoaded = null;
function loadEditor() {
  if (!editorLoaded) {
    editorLoaded = import(new URL(`./editor.js${new URL(import.meta.url).search}`, import.meta.url).href);
  }
  return editorLoaded;
}

// --- formats of the user profile (language, number, time and date format, time zone)

function userLang(hass) {
  return hass?.locale?.language || hass?.language || navigator.language || "en";
}

function numberLocale(hass) {
  const format = hass?.locale?.number_format;
  return (
    {
      system: undefined,
      comma_decimal: "en-US",
      decimal_comma: "de",
      space_comma: "fr",
      none: "en-US",
    }[format] ?? userLang(hass)
  );
}

function formatNumber(hass, value, digits = 1) {
  if (value === null || value === undefined || value === "" || isNaN(Number(value))) return null;
  const options = { maximumFractionDigits: digits };
  if (hass?.locale?.number_format === "none") options.useGrouping = false;
  return new Intl.NumberFormat(numberLocale(hass), options).format(Number(value));
}

function hour12(hass) {
  const format = hass?.locale?.time_format;
  if (format === "12") return true;
  if (format === "24") return false;
  const locale = format === "system" ? undefined : userLang(hass);
  const cycle = new Intl.DateTimeFormat(locale, { hour: "numeric" }).resolvedOptions().hourCycle;
  return cycle === "h12" || cycle === "h11";
}

function timeZone(hass) {
  return hass?.locale?.time_zone === "server" ? hass?.config?.time_zone : undefined;
}

// withDate: numeric date in the date format of the profile; weekday: short weekday instead
function formatDateTime(hass, date, { withDate = true, weekday = false } = {}) {
  const dateFormat = hass?.locale?.date_format;
  const locale = dateFormat === "system" ? undefined : userLang(hass);
  const options = { hour: "2-digit", minute: "2-digit", hour12: hour12(hass), timeZone: timeZone(hass) };
  if (weekday) options.weekday = "short";
  if (!withDate || weekday) return date.toLocaleString(locale, options);
  const time = date.toLocaleTimeString(locale, options);
  const dateOptions = { day: "2-digit", month: "2-digit", year: "numeric", timeZone: timeZone(hass) };
  const order = { DMY: ["day", "month", "year"], MDY: ["month", "day", "year"], YMD: ["year", "month", "day"] }[
    dateFormat
  ];
  let day;
  if (order) {
    const parts = new Intl.DateTimeFormat(locale, dateOptions).formatToParts(date);
    const part = (type) => parts.find((p) => p.type === type)?.value;
    const sep = order[0] === "year" ? "-" : part("literal") || ".";
    day = order.map(part).join(sep.trim() || sep);
  } else {
    day = date.toLocaleDateString(locale, dateOptions);
  }
  return `${day}, ${time}`;
}

function temperatureUnit(hass) {
  return hass?.config?.unit_system?.temperature || "°C";
}

const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]
  );

class AscSummaryPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = null;
    this._error = null;
    this._timer = null;
    this.shadowRoot.addEventListener("click", (ev) => this._click(ev));
    this.shadowRoot.addEventListener("change", (ev) => this._change(ev));
    // The editor is done with the global settings: back to the tab Global
    this.shadowRoot.addEventListener("asc-editor-done", () => {
      this._globalsEditing = false;
      this._loadGlobals();
    });
  }

  _change(ev) {
    const el = ev.target;
    if (el.dataset.bar) {
      const items = new Set(this._barItems());
      if (el.checked) items.add(el.dataset.bar);
      else items.delete(el.dataset.bar);
      this._bar = BAR_ITEMS.filter((k) => items.has(k));
      try {
        localStorage.setItem(BAR_KEY, JSON.stringify(this._bar));
      } catch (_err) {
        // Private mode: the choice lasts until the page is reloaded
      }
      this._render();
      return;
    }
    if (el.dataset.column) {
      this._setColumn(el.dataset.column, el.checked);
      return;
    }
    if (el.dataset.switch) {
      this._hass
        .callService("switch", el.checked ? "turn_on" : "turn_off", { entity_id: el.dataset.switch })
        .then(() => this._load());
    } else if (el.dataset.linkEntity) {
      el.disabled = true;
      this._hass
        .callWS({
          type: "autoshutterscontrol/editor/link_move",
          entity_id: el.dataset.linkEntity,
          setting: el.dataset.linkFrom,
          to: el.value || null,
        })
        .catch((err) => console.error("AutoShuttersControl:", err))
        .finally(() => window.setTimeout(() => this._load(), 500));
    } else if (el.dataset.lock) {
      this._hass
        .callService("select", "select_option", { entity_id: el.dataset.lock, option: el.value })
        .then(() => this._load());
    }
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (this._editor) this._editor.hass = hass;
    if (first) {
      this._checkLink();
      this._load();
    }
  }

  set route(route) {
    this._route = route;
    if (this._hass) this._checkLink();
  }

  // Link from the device page: /autoshutterscontrol?edit=<cover entity or subentry id>
  _checkLink() {
    const params = new URLSearchParams(window.location.search);
    const target = params.get("edit");
    if (!target) return;
    params.delete("edit");
    const rest = params.toString();
    window.history.replaceState(window.history.state, "", window.location.pathname + (rest ? `?${rest}` : ""));
    this._tab = "edit";
    loadEditor().then(() => {
      if (this._editor) this._editor.openCover(target);
      else this._linkTarget = target;
      this._render();
    });
  }

  get hass() {
    return this._hass;
  }

  set narrow(value) {
    this._narrow = value;
    this._render();
  }

  connectedCallback() {
    // no requests while the browser tab is hidden, fresh data when it is shown again
    this._timer = window.setInterval(
      () => this._tab === "overview" && !document.hidden && this._load(),
      10000
    );
    this._onVisible = () => {
      if (!document.hidden && this._tab === "overview" && this._hass) this._load();
    };
    document.addEventListener("visibilitychange", this._onVisible);
    if (this._hass) this._load();
  }

  disconnectedCallback() {
    window.clearInterval(this._timer);
    this._timer = null;
    document.removeEventListener("visibilitychange", this._onVisible);
  }

  get _t() {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").slice(0, 2);
    return TEXTS[lang] || TEXTS.en;
  }

  async _load() {
    if (!this._hass) return;
    try {
      this._data = await this._hass.callWS({
        type: "autoshutterscontrol/summary",
        language: userLang(this._hass),
      });
      this._error = null;
    } catch (err) {
      this._error = err?.message || String(err);
    }
    this._render();
  }

  // Columns of the cover table: chosen per browser (default all but party mode and residents)
  _columns() {
    if (!this._cols) {
      let saved = null;
      try {
        saved = JSON.parse(localStorage.getItem(COLUMNS_KEY) || "null");
      } catch (_err) {
        saved = null;
      }
      this._cols = Array.isArray(saved) ? saved.filter((k) => COLUMNS.includes(k)) : COLUMNS_DEFAULT;
    }
    return COLUMNS.filter((k) => this._cols.includes(k));
  }

  _setColumn(key, on) {
    const cols = new Set(this._columns());
    if (on) cols.add(key);
    else cols.delete(key);
    this._cols = COLUMNS.filter((k) => cols.has(k));
    try {
      localStorage.setItem(COLUMNS_KEY, JSON.stringify(this._cols));
    } catch (_err) {
      // Private mode: the choice lasts until the page is reloaded
    }
    this._render();
  }

  _columnBox() {
    const t = this._t;
    const shown = new Set(this._columns());
    return `<div class="colbox" title="${esc(t.tip.columns)}"><b>${esc(t.columns)}</b>${COLUMNS.map(
      (k) => `<label class="q" title="${esc(t.tip.cols[k])}"><input type="checkbox" data-column="${k}" ${
        shown.has(k) ? "checked" : ""
      }> ${esc(t[k])}</label>`
    ).join("")}<button class="link" id="cols_default">${esc(t.columns_default)}</button></div>`;
  }

  // Items of the info bar: chosen per browser (default: weather on, day, season, sun times off)
  _barItems() {
    if (!this._bar) {
      let saved = null;
      try {
        saved = JSON.parse(localStorage.getItem(BAR_KEY) || "null");
      } catch (_err) {
        saved = null;
      }
      this._bar = Array.isArray(saved) ? saved.filter((k) => BAR_ITEMS.includes(k)) : BAR_DEFAULT;
    }
    return BAR_ITEMS.filter((k) => this._bar.includes(k));
  }

  _barBox() {
    const t = this._t;
    const shown = new Set(this._barItems());
    return `<div class="colbox" title="${esc(t.tip.bar)}"><b>${esc(t.bar)}</b>${BAR_ITEMS.map(
      (k) => `<label class="q" title="${esc(t.tip[k])}"><input type="checkbox" data-bar="${k}" ${
        shown.has(k) ? "checked" : ""
      }> ${esc(t[k])}</label>`
    ).join("")}<button class="link" id="bar_default">${esc(t.columns_default)}</button></div>`;
  }

  // A sensor of the header: number with unit, or rain as text (rain / soon / dry)
  _reading(r, rain = false) {
    if (!r) return null;
    const t = this._t;
    if (r.state === null || r.state === undefined) return `<span class="missing">${esc(t.missing)}</span>`;
    const text = String(r.state).toLowerCase();
    if (rain && t.rain_state[text]) return esc(t.rain_state[text]);
    if (!isNaN(Number(r.state)) && r.state !== "") return this._num(r.state, r.unit ? ` ${esc(r.unit)}` : "");
    return esc(r.state);
  }

  _season(g) {
    const t = this._t;
    const parts = [];
    if (g.winter) {
      parts.push(
        `${g.winter.active ? t.winter_on : t.winter_off}${
          g.winter.mean !== null && g.winter.mean !== undefined
            ? ` (Ø ${this._num(g.winter.mean, ` ${temperatureUnit(this._hass)}`)})`
            : ""
        }`
      );
    }
    for (const a of g.alt_profiles || []) parts.push(`${esc(a.cover)}: ${esc(a.profile || "")}`);
    return parts.length ? parts.join(" · ") : null;
  }

  // Buttons for all covers (with "Show control"): only when they have something to do
  _actions() {
    const t = this._t;
    const g = this._data.global;
    const out = [`<button class="act" data-action="apply_target" title="${esc(t.tip.act_apply)}">${esc(t.act_apply)}</button>`];
    if (this._data.covers.some((c) => c.override_until)) {
      out.push(`<button class="act" data-action="clear_override" title="${esc(t.tip.act_override)}">${esc(t.act_override)}</button>`);
    }
    if (g.switches?.advent) {
      out.push(`<button class="act" data-action="release_deferred" title="${esc(t.tip.act_advent)}">${esc(t.act_advent)}</button>`);
    }
    if (!g.switches?.pause) {
      out.push(`<button class="act" data-pause="60" title="${esc(t.tip.act_pause)}">${esc(t.act_pause)}</button>`);
    } else if (g.pause_until) {
      out.push(`<span class="chip">${esc(t.paused_until)} ${this._time(g.pause_until, false)}</span>`);
    }
    return out.join("");
  }

  _click(ev) {
    const target = ev.target.closest("[data-entity]");
    if (target) {
      const event = new Event("hass-more-info", { bubbles: true, composed: true });
      event.detail = { entityId: target.dataset.entity };
      this.dispatchEvent(event);
      return;
    }
    const action = ev.target.closest("[data-action]");
    if (action) {
      this._hass
        .callService("autoshutterscontrol", action.dataset.action, {})
        .catch((err) => {
          this._error = err?.message || String(err);
        })
        .finally(() => window.setTimeout(() => this._load(), 500));
      return;
    }
    const pause = ev.target.closest("[data-pause]");
    if (pause) {
      this._hass
        .callWS({ type: "autoshutterscontrol/pause", minutes: Number(pause.dataset.pause) })
        .catch((err) => {
          this._error = err?.message || String(err);
        })
        .finally(() => this._load());
      return;
    }
    if (ev.target.closest("#bar_default")) {
      this._bar = BAR_DEFAULT;
      try {
        localStorage.removeItem(BAR_KEY);
      } catch (_err) {
        // nothing stored
      }
      this._render();
      return;
    }
    if (ev.target.closest("#cols_default")) {
      this._cols = COLUMNS_DEFAULT;
      try {
        localStorage.removeItem(COLUMNS_KEY);
      } catch (_err) {
        // nothing stored
      }
      this._render();
      return;
    }
    if (ev.target.closest("#toggle_quick")) {
      // The quick switches only after a click, so nothing is switched by accident
      this._showQuick = !this._showQuick;
      this._render();
      return;
    }
    if (ev.target.closest("#edit_globals")) {
      loadEditor().then(() => {
        this._globalsEditing = true;
        this._render();
        this._editor.openLevel("global");
      });
      return;
    }
    const tab = ev.target.closest("[data-tab]");
    if (tab) {
      this._tab = tab.dataset.tab;
      this._globalsEditing = false;
      if (this._editor) this._editor.resetView();
      if (this._tab === "edit") {
        loadEditor().then(() => this._render());
      } else if (this._tab === "globals") {
        this._loadGlobals();
      } else {
        this._load();
      }
      this._render();
      return;
    }
    const nav = ev.target.closest("[data-nav]");
    if (nav) {
      window.history.pushState(null, "", nav.dataset.nav);
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
      return;
    }
    const onb = ev.target.closest("[data-onboarding]");
    if (onb) {
      const view = onb.dataset.onboarding;
      if (this._data?.onboarding) this._data.onboarding.view = view;
      this._render();
      this._hass.callWS({ type: "autoshutterscontrol/onboarding", view }).catch(() => this._load());
      return;
    }
    if (ev.target.closest("#refresh")) {
      if (this._tab === "edit" && this._editor) this._editor.reload();
      else if (this._tab === "globals") this._loadGlobals();
      else this._load();
    }
    if (ev.target.closest("#menu")) {
      this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
    }
  }

  _time(iso, withDate = true) {
    if (!iso) return this._t.none;
    return formatDateTime(this._hass, new Date(iso), { withDate });
  }

  _bool(value) {
    return value ? this._t.on : this._t.off;
  }

  _num(value, unit = "") {
    const text = formatNumber(this._hass, value);
    return text === null ? this._t.none : `${text}${unit}`;
  }

  _state(value) {
    // Numbers in the number format of the profile, other states as they are
    if (value === "" || isNaN(Number(value))) return value;
    return formatNumber(this._hass, value, 3);
  }

  // Quick switches of one cover: automatic, pause, lock
  _quick(c) {
    const t = this._t;
    const ids = c.entities || {};
    const st = (id) => (id ? this._hass.states[id]?.state : undefined);
    const box = (id, label, tip) =>
      id && st(id) !== undefined
        ? `<label class="q" title="${esc(tip)}"><input type="checkbox" data-switch="${esc(id)}" ${st(id) === "on" ? "checked" : ""}> ${esc(label)}</label>`
        : "";
    const options = this._data.global.lock_options || [];
    const lock =
      ids.lock && st(ids.lock) !== undefined
        ? `<label class="q" title="${esc(t.tip.q_lock)}">${esc(t.q_lock)} <select data-lock="${esc(ids.lock)}">${options
            .map((o) => `<option value="${esc(o.value)}" ${st(ids.lock) === o.value ? "selected" : ""}>${esc(o.label)}</option>`)
            .join("")}</select></label>`
        : "";
    return `<div class="quick">${box(ids.automatic, t.q_automatic, t.tip.q_automatic)}${box(ids.pause, t.q_pause, t.tip.q_pause)}${lock}</div>`;
  }

  // Thresholds of a brightness / sun elevation mode, small below the mode
  _light(limits, sign) {
    if (!limits) return "";
    const parts = [];
    if (limits.lux !== undefined) parts.push(`${sign} ${this._num(limits.lux, " lx")}`);
    if (limits.elevation !== undefined) parts.push(`${sign} ${this._num(limits.elevation, "°")}`);
    return `<br><small>${esc(parts.join(" · "))}</small>`;
  }

  // Value of a global setting as text
  _globalValue(row) {
    const t = this._t;
    const v = row.value;
    switch (row.kind) {
      case "bool":
        return esc(v ? t.on : t.off);
      case "int":
      case "float":
        return esc(this._num(v, row.unit ? ` ${row.unit}` : ""));
      case "select":
        return esc(row.text ?? t.none);
      case "multi":
        return esc(row.text?.length ? row.text.join(", ") : t.none);
      case "entity":
      case "entities":
        return row.text?.length
          ? row.text
              .map((e) => (e.name ? this._entity(e.entity_id, e.name) : `<span class="missing">${esc(e.entity_id)}</span>`))
              .join(", ")
          : esc(t.none);
      case "condition":
      case "action":
        return esc(v ? `${v} ×` : t.none);
      default:
        return esc(v === null || v === undefined || v === "" ? t.none : v);
    }
  }

  _globalsHtml() {
    const t = this._t;
    if (!this._globals) return "";
    const admin = this._hass?.user?.is_admin !== false;
    const sections = this._globals
      .map(
        (sec) => `<div class="gsec"><h3>${esc(sec.title)}</h3><table><tbody>${sec.rows
          .map(
            (r) => `<tr class="${r.own ? "own" : ""}"><td title="${esc(r.help || "")}">${esc(r.label)}</td><td>${this._globalValue(r)}${
              r.own ? "" : ` <small>(${esc(t.default_value)})</small>`
            }</td></tr>`
          )
          .join("")}</tbody></table></div>`
      )
      .join("");
    return `<div class="card">
        <h2>${t.globals}</h2>
        <p class="hint"><small>${esc(t.globals_hint)}</small>${
          admin ? ` <button class="link" id="edit_globals" title="${esc(t.tip.globals_edit)}">${esc(t.globals_edit)}</button>` : ""
        }</p>
        <div class="gsecs">${sections}</div>
      </div>`;
  }

  async _loadGlobals() {
    try {
      const res = await this._hass.callWS({ type: "autoshutterscontrol/globals", language: userLang(this._hass) });
      this._globals = res.sections;
      this._error = null;
    } catch (err) {
      this._error = err?.message || String(err);
    }
    this._render();
  }

  _entity(id, name) {
    return `<a class="entity" data-entity="${esc(id)}">${esc(name || id)}</a>`;
  }

  _sunWhy(si) {
    // Sun on the window, or why not (with the values that decide it)
    const t = this._t;
    if (si.sun_on_window) return t.sun_in;
    const why = si.sun_off;
    const text = (why && t.sun_off[why]) || t.sun_out;
    if (why === "low") return `${text} (${this._num(si.elevation, "°")} < ${this._num(si.elevation_min, "°")})`;
    if (why === "high") return `${text} (${this._num(si.elevation, "°")} > ${this._num(si.elevation_max, "°")})`;
    if (why === "direction") return `${text} (${this._num(si.azimuth, "°")})`;
    return text;
  }

  _direction(d) {
    // Window direction and the azimuth range of the sun on the window
    if (!d || d.azimuth === null || d.azimuth === undefined) return "";
    const t = this._t;
    const point = t.compass[Math.round(((d.azimuth % 360) + 360) % 360 / 45) % 8];
    return `<br><small>${esc(`${t.window_dir} ${d.azimuth}° ${point} · ${t.sun_range} ${d.start}–${d.end}°`)}</small>`;
  }

  _coverRows() {
    const t = this._t;
    return this._data.covers
      .map((c) => {
        const flags = [];
        if (!c.automatic) flags.push(t.automatic_off);
        if (c.paused) flags.push(t.paused);
        if (c.simulation) flags.push(t.simulation);
        if (c.override_until) flags.push(`${t.override} ${this._time(c.override_until, false)}`);
        if (c.hot_day) flags.push(t.hot_day);
        if (c.holiday_day) flags.push(t.holiday_day);
        if (c.tv) flags.push(t.tv);
        if (c.interval_until) flags.push(`${t.interval} ${this._time(c.interval_until, false)}`);
        if (c.quiet) flags.push(t.quiet);
        for (const p of c.protections) flags.push(t.prot[p] || p);
        let shading = c.shading_since
          ? `${esc(c.shading)} – ${this._time(c.shading_since, false)}`
          : esc(c.shading);
        const si = c.shading_info;
        if (si?.off) {
          shading += `<br><small class="${si.off === "global" ? "shading-off" : ""}">${esc(t.shading_off[si.off] || si.off)}</small>`;
        }
        if (si && si.off !== "cover") {
          const lux =
            si.brightness !== null && si.brightness !== undefined
              ? `${this._num(si.brightness, "")}${si.limit !== null && si.limit !== undefined ? ` / ${this._num(si.limit, "")}` : ""} lx`
              : null;
          shading += `<br><small>${esc([lux, this._sunWhy(si)].filter(Boolean).join(" · "))}</small>`;
        }
        const sub = (text) => (text ? `<br><small>${esc(text)}</small>` : "");
        const window_ = `${esc(c.window ?? t.none)}${c.window_since ? sub(`${t.since} ${this._time(c.window_since)}`) : ""}`;
        const blocked = `${esc(c.blocked_by ?? t.none)}${c.blocked_by && c.blocked_until ? sub(`${t.until} ${this._time(c.blocked_until)}`) : ""}`;
        const residents = `${esc(c.residents ?? t.none)}${
          c.residents_sources?.length ? sub(c.residents_sources.map((e) => e.name || e.entity_id).join(", ")) : ""
        }`;
        const last = c.last_reason
          ? `${esc(c.last_reason)} → ${this._num(c.last_position, " %")}<br><small>${this._time(
              c.last_time
            )}</small>`
          : t.none;
        const target = `${esc(c.target ?? t.none)} ${this._num(c.target_position, " %")}<br><small>${esc(
          c.target_reason ?? ""
        )}</small>`;
        const cells = {
          next_up: this._time(c.next_up),
          next_down: this._time(c.next_down),
          up_mode: `${esc(c.up_mode)}${this._light(c.up_light, "≥")}`,
          down_mode: `${esc(c.down_mode)}${this._light(c.down_light, "≤")}`,
          presence: `${esc(c.presence_up)} / ${esc(c.presence_down)}`,
          shading_mode: `${esc(c.shading_mode)}${this._direction(c.window_direction)}`,
          party: this._bool(c.party),
          lockout: esc(c.lockout),
          last,
          position: `${this._num(c.position, " %")}${
            c.tilt !== null && c.tilt !== undefined ? `<br><small>${this._num(c.tilt, " %")}</small>` : ""
          }${c.position_changed ? sub(this._time(c.position_changed)) : ""}`,
          target,
          blocked,
          shading,
          window: window_,
          residents,
        };
        return `<tr>
          <td class="name">${this._entity(c.entity_id, c.name)}${
          c.profile ? `<br><small>${esc(c.profile)}</small>` : ""
        }${flags.length ? `<br><span class="flags">${esc(flags.join(", "))}</span>` : ""}</td>
          ${this._showQuick ? `<td>${this._quick(c)}</td>` : ""}
          ${this._columns()
            .map((k) => `<td>${cells[k]}</td>`)
            .join("")}
        </tr>`;
      })
      .join("");
  }

  _entityRows() {
    const t = this._t;
    return this._data.entities
      .map((e) => {
        const value =
          e.state === null
            ? `<span class="missing">${t.missing}</span>`
            : `${esc(this._state(e.state))}${e.unit ? " " + esc(e.unit) : ""}`;
        const names = (list) => list.map((u) => (u === "" ? t.global : u)).join(", ");
        const settings = e.settings || [{ setting_name: e.setting_name, used_by: e.used_by }];
        // Same users for every setting: once; else one line per setting
        const shared = settings.every((x) => names(x.used_by) === names(settings[0].used_by));
        const editable = this._showQuick && this._hass?.user?.is_admin !== false;
        const settingCell = settings
          .map((x) => (editable && x.targets ? this._linkSelect(e.entity_id, x) : esc(x.setting_name)))
          .join("<br>");
        const usersCell = shared
          ? esc(names(e.used_by))
          : settings.map((x) => esc(names(x.used_by))).join("<br>");
        return `<tr>
          <td>${this._entity(e.entity_id, e.name)}<br><small>${esc(e.entity_id)}</small></td>
          <td class="value">${value}</td>
          <td>${settingCell}</td>
          <td class="users">${usersCell}</td>
          <td>${this._time(e.changed)}</td>
        </tr>`;
      })
      .join("");
  }

  // Field of a linked entity: move it to another field of the page or remove the link
  _linkSelect(entityId, item) {
    const t = this._t;
    const options = [
      `<option value="${esc(item.setting)}" selected>${esc(item.setting_name)}</option>`,
      ...item.targets.map((o) => `<option value="${esc(o.setting)}">${esc(o.setting_name)}</option>`),
      `<option value="">${esc(t.link_remove)}</option>`,
    ];
    return `<select class="link-field" title="${esc(t.link_hint)}" data-link-entity="${esc(entityId)}" data-link-from="${esc(item.setting)}">${options.join("")}</select>`;
  }

  _onboarding() {
    const o = this._data.onboarding;
    if (!o || this._hass?.user?.is_admin === false) return "";
    const t = this._t.onb;
    if (o.view === "hidden") return "";
    if (o.view === "later") {
      return `<p class="updated"><button class="link" data-onboarding="open">${esc(t.show)}</button></p>`;
    }
    const optional = new Set(["sensors", "windows"]);
    const actions = {
      covers: `data-tab="edit"`,
      sensors: `data-nav="/config/integrations/integration/autoshutterscontrol"`,
      first_drive: o.simulation_entity ? `data-entity="${esc(o.simulation_entity)}"` : "",
      card: "",
      windows: `data-tab="edit"`,
    };
    const steps = Object.entries(o.steps)
      .map(([key, done]) => {
        const [title, text, button] = t.steps[key] || [key, "", ""];
        const action =
          !done && button && actions[key] ? `<button class="action" ${actions[key]}>${esc(button)}</button>` : "";
        return `<li class="${done ? "done" : ""}">
          <span class="mark">${done ? "✓" : "○"}</span>
          <div><b>${esc(title)}</b>${optional.has(key) ? ` <small>(${esc(t.optional)})</small>` : ""}
            ${done ? "" : `<br><small>${esc(text)}</small>`}</div>
          ${action}
        </li>`;
      })
      .join("");
    const base = DOCS;
    return `<div class="card onboarding">
        <h2>${esc(t.title)}</h2>
        <ol>${steps}</ol>
        <div class="onb-foot">
          <a href="${base}${t.docs_lang}" target="_blank" rel="noreferrer">${esc(t.guide)}</a>
          <a href="${base}${t.usage_lang}" target="_blank" rel="noreferrer">${esc(t.usage)}</a>
          <span class="grow">${esc(t.more)}</span>
          <button class="link" data-onboarding="later">${esc(t.later)}</button>
          <button class="link" data-onboarding="hidden">${esc(t.hide)}</button>
        </div>
      </div>`;
  }

  _globalInfo() {
    const t = this._t;
    const g = this._data.global;
    // With "Show control" (administrators): toggles instead of the plain states
    const toggles = this._showQuick && this._hass?.user?.is_admin !== false;
    const ids = g.switch_entities || {};
    const switches = Object.entries(g.switches)
      .map(([k, v]) => {
        const id = ids[k];
        if (toggles && id && this._hass.states[id]) {
          const on = this._hass.states[id].state === "on";
          return `<label class="chip toggle ${on ? "on" : ""}" title="${esc(t.tip.sw[k] || "")}"><input type="checkbox" role="switch" data-switch="${esc(id)}" ${on ? "checked" : ""}><span class="knob"></span>${esc(t.sw[k] || k)}</label>`;
        }
        return `<span class="chip ${v ? "on" : ""}" title="${esc(t.tip.sw[k] || "")}">${esc(t.sw[k] || k)}: ${this._bool(v)}</span>`;
      })
      .join("");
    const prot = Object.entries(g.protections)
      .filter(([, v]) => v)
      .map(([k]) => t.prot[k] || k)
      .join(", ");
    const items = {
      sun: `${t.azimuth} ${this._num(g.sun_azimuth, "°")}, ${t.elevation} ${this._num(g.sun_elevation, "°")}`,
      forecast: `${this._num(g.forecast, ` ${temperatureUnit(this._hass)}`)}${
        g.forecast_condition ? " " + esc(g.forecast_condition) : ""
      }`,
      house: esc(g.house_status ?? t.none),
      brightness: g.brightness !== null && g.brightness !== undefined ? this._num(g.brightness, " lx") : null,
      protections: esc(prot || t.none),
      temperature: this._reading(g.weather?.temperature),
      wind: this._reading(g.weather?.wind),
      rain: this._reading(g.weather?.rain, true),
      day: g.day ? esc(t.day_type[g.day] || g.day) : null,
      season: this._season(g),
      sun_times: g.sun_times
        ? `${t.sunrise} ${this._time(g.sun_times.rise, false)} · ${t.sunset} ${this._time(g.sun_times.set, false)}`
        : null,
    };
    const shown = new Set(this._barItems());
    const info = BAR_ITEMS.filter((k) => shown.has(k) && items[k] !== null && items[k] !== undefined)
      .map((k) => `<span title="${esc(t.tip[k])}"><b>${t[k]}</b> ${items[k]}</span>`)
      .join("");
    return `<div class="info">${info}</div>
      ${this._showQuick ? `<div class="choose">${this._barBox()}${this._columnBox()}</div>` : ""}
      <div class="chips">${switches}${toggles ? this._actions() : ""}</div>`;
  }

  _render() {
    if (!this.shadowRoot) return;
    const t = this._t;
    // Keep the horizontal scroll position of the tables
    const scroll = [...this.shadowRoot.querySelectorAll(".scroll")].map((el) => el.scrollLeft);
    let body;
    if (this._error) {
      body = `<div class="card"><p class="missing">${esc(t.error)} ${esc(this._error)}</p></div>`;
    } else if (!this._data) {
      body = "";
    } else {
      body = `
        ${this._onboarding()}
        <div class="card">
          <div class="head"><h2>${t.summary}</h2>
            <span><button class="link" id="toggle_quick" title="${esc(t.tip.quick)}" aria-pressed="${this._showQuick ? "true" : "false"}">${
              this._showQuick ? t.quick_hide : t.quick_show
            }</button></span></div>
          ${this._globalInfo()}
          <div class="scroll"><table class="covers">
            <thead><tr>
              <th title="${esc(t.tip.cols.covers)}">${t.covers}</th>${this._showQuick ? `<th title="${esc(t.tip.cols.quick)}">${t.quick}</th>` : ""}${this._columns()
                .map((k) => `<th title="${esc(t.tip.cols[k])}">${t[k]}</th>`)
                .join("")}
            </tr></thead>
            <tbody>${this._coverRows()}</tbody>
          </table></div>
        </div>
        <div class="card">
          <h2>${t.linked}</h2>
          <div class="scroll"><table>
            <thead><tr>
              <th title="${esc(t.tip.cols.entity)}">${t.entity}</th><th title="${esc(t.tip.cols.value)}">${t.value}</th><th title="${esc(t.tip.cols.setting)}">${t.setting}</th><th title="${esc(t.tip.cols.used_by)}">${t.used_by}</th>
              <th title="${esc(t.tip.cols.changed)}">${t.changed}</th>
            </tr></thead>
            <tbody>${this._entityRows()}</tbody>
          </table></div>
          <p class="updated foot"><span>${t.updated}: ${this._time(this._data.time)}</span>${
            this._data.version ? `<span title="${esc(t.tip.version)}">ASC ${esc(this._data.version)}</span>` : ""
          }</p>
        </div>`;
    }
    // Editing the covers is for administrators only
    const admin = this._hass?.user?.is_admin !== false;
    if (!admin && this._tab === "edit") this._tab = "overview";
    const editing = this._tab === "edit";
    // The editor element: tab Edit covers, or the global settings in edit mode
    const showEditor = editing || (this._tab === "globals" && this._globalsEditing && admin);
    if (showEditor) body = "";
    else if (this._tab === "globals") body = this._error ? body : this._globalsHtml();
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; min-height: 100vh; background: var(--primary-background-color);
          color: var(--primary-text-color); font-family: var(--paper-font-body1_-_font-family, sans-serif); }
        header { display: flex; flex-wrap: wrap; align-items: center; gap: 0 8px; min-height: 56px; padding: 0 16px;
          background: var(--app-header-background-color, var(--primary-color));
          color: var(--app-header-text-color, #fff); font-size: 20px; }
        header .grow { flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        nav { display: flex; gap: 4px; overflow-x: auto; scrollbar-width: none; }
        nav button { white-space: nowrap; }
        a.help { color: inherit; font-size: 14px; padding: 8px; border-radius: 4px; text-decoration: none;
          white-space: nowrap; align-self: center; }
        a.help:hover { background: rgba(255,255,255,.15); }
        /* Phones: the tabs in their own row below the title, scrollable */
        @media (max-width: 700px) {
          header { padding: 0 8px; }
          header .grow { line-height: 56px; }
          nav { flex-basis: 100%; margin: 0 -8px; padding: 0 4px; }
          main { padding: 8px; gap: 8px; }
          .card { padding: 12px; }
        }
        button { background: none; border: 0; color: inherit; cursor: pointer; font: inherit;
          font-size: 14px; padding: 8px; border-radius: 4px; }
        button:hover { background: rgba(255,255,255,.15); }
        #menu { display: ${this._narrow ? "inline-block" : "none"}; font-size: 22px; }
        main { padding: 16px; display: grid; gap: 16px; max-width: 2400px; margin: 0 auto; }
        .card { background: var(--card-background-color, #fff); border-radius: var(--ha-card-border-radius, 12px);
          box-shadow: var(--ha-card-box-shadow, none); border: 1px solid var(--divider-color);
          padding: 16px; overflow: hidden; }
        h2 { margin: 0 0 12px; font-size: 18px; font-weight: 500; }
        .head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0 12px; }
        .head button.link { border: 1px solid var(--primary-color); margin-bottom: 12px; }
        .scroll { overflow-x: auto; }
        table { border-collapse: collapse; width: 100%; font-size: 13px; }
        th, td { text-align: left; vertical-align: top; padding: 6px 8px;
          border-bottom: 1px solid var(--divider-color); white-space: nowrap; }
        th { font-weight: 500; color: var(--secondary-text-color); }
        tbody tr:nth-child(odd) { background: var(--table-row-alternative-background-color, rgba(127,127,127,.06)); }
        /* The cover name stays visible while the overview scrolls sideways */
        table.covers td.name, table.covers th:first-child { position: sticky; left: 0; z-index: 1;
          background: var(--card-background-color, #fff); box-shadow: 1px 0 0 var(--divider-color); }
        table.covers tbody tr:nth-child(odd) td.name { background: linear-gradient(
          var(--table-row-alternative-background-color, rgba(127,127,127,.06)),
          var(--table-row-alternative-background-color, rgba(127,127,127,.06))), var(--card-background-color, #fff); }
        small, .updated { color: var(--secondary-text-color); }
        .foot { display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
        .entity { color: var(--primary-color); cursor: pointer; }
        .flags { color: var(--warning-color, #db7c00); font-size: 12px; }
        small.shading-off { color: var(--warning-color, #db7c00); }
        .missing { color: var(--error-color, #db4437); }
        .value { font-weight: 500; }
        .info { display: flex; flex-wrap: wrap; gap: 8px 24px; margin-bottom: 8px; font-size: 14px; }
        .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
        .chip { font-size: 12px; padding: 2px 8px; border-radius: 10px; border: 1px solid var(--divider-color);
          color: var(--secondary-text-color); }
        .chip.on { color: var(--primary-text-color); border-color: var(--primary-color); }
        .chip.toggle { position: relative; display: inline-flex; align-items: center; gap: 6px; cursor: pointer; font-size: 13px;
          padding: 4px 10px 4px 6px; }
        .chip.toggle input { position: absolute; opacity: 0; width: 1px; height: 1px; }
        .chip.toggle .knob { position: relative; width: 28px; height: 16px; border-radius: 8px; flex: none;
          background: var(--disabled-text-color, #bdbdbd); transition: background 0.2s; }
        .chip.toggle .knob::after { content: ""; position: absolute; top: 2px; left: 2px; width: 12px; height: 12px;
          border-radius: 50%; background: #fff; transition: left 0.2s; }
        .chip.toggle input:checked + .knob { background: var(--primary-color, #03a9f4); }
        .chip.toggle input:checked + .knob::after { left: 14px; }
        .chip.toggle input:focus-visible + .knob { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 2px; }
        .onboarding ol { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
        .onboarding li { display: flex; align-items: flex-start; gap: 10px; padding: 8px;
          border: 1px solid var(--divider-color); border-radius: 8px; }
        .onboarding li > div { flex: 1; }
        .onboarding li.done { opacity: .7; }
        .onboarding .mark { font-size: 18px; width: 20px; color: var(--primary-color); }
        .onboarding .action { color: var(--primary-color); border: 1px solid var(--primary-color);
          white-space: nowrap; }
        .onboarding .action:hover, button.link:hover { background: rgba(127,127,127,.12); }
        .onb-foot { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; margin-top: 12px;
          font-size: 13px; }
        .onb-foot a { color: var(--primary-color); }
        .onb-foot .grow { flex: 1; color: var(--secondary-text-color); }
        button.link { color: var(--primary-color); padding: 4px 8px; }
        .quick { display: grid; gap: 2px; font-size: 12px; }
        .q { display: flex; align-items: center; gap: 4px; white-space: nowrap; }
        .colbox { display: flex; flex-wrap: wrap; gap: 4px 16px; align-items: center; font-size: 13px;
          padding: 8px 0; border-bottom: 1px solid var(--divider-color); }
        .colbox .q { font-size: 13px; }
        .colbox b { font-weight: 500; margin-right: 4px; }
        .choose { margin: 4px 0 8px; }
        button.act { font-size: 12px; padding: 4px 10px; border: 1px solid var(--primary-color); border-radius: 12px;
          color: var(--primary-color); }
        select.link-field { font: inherit; font-size: 13px; padding: 1px 2px; max-width: 100%;
          background: var(--card-background-color); color: var(--primary-text-color);
          border: 1px solid var(--divider-color); border-radius: 4px; }
        .q select { font: inherit; font-size: 12px; padding: 1px 2px; background: var(--card-background-color);
          color: var(--primary-text-color); border: 1px solid var(--divider-color); border-radius: 4px; }
        .gsecs { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 16px; }
        .gsec h3 { margin: 0 0 6px; font-size: 15px; font-weight: 500; }
        .gsec td { white-space: normal; }
        /* Long lists of covers wrap instead of making the row very wide */
        td.users { white-space: normal; min-width: 12em; max-width: 32em; }
        .gsec td:first-child { width: 55%; color: var(--secondary-text-color); }
        .gsec tr.own td:last-child { font-weight: 500; }
        .hint { margin: 0 0 12px; }
        @media (max-width: 500px) { .gsecs { grid-template-columns: 1fr; } }
        .tab { opacity: .75; border-bottom: 2px solid transparent; border-radius: 0; }
        .tab.active { opacity: 1; border-bottom-color: currentColor; }
      </style>
      <header>
        <button id="menu" title="${esc(t.tip.menu)}">☰</button>
        <span class="grow">${t.title}</span>
        <a class="help" href="${DOCS}${userLang(this._hass).toLowerCase().startsWith("fr") ? "fr/aide.md" : t.help_page}" target="_blank" rel="noreferrer" title="${esc(t.tip.help)}">? ${t.help}</a>
        <nav>
          <button class="tab ${this._tab === "overview" ? "active" : ""}" data-tab="overview" title="${esc(t.tip.tab_overview)}">${t.tab_overview}</button>
          <button class="tab ${this._tab === "globals" ? "active" : ""}" data-tab="globals" title="${esc(t.tip.tab_globals)}">${t.tab_globals}</button>
          ${admin ? `<button class="tab ${editing ? "active" : ""}" data-tab="edit" title="${esc(t.tip.tab_edit)}">${t.tab_edit}</button>` : ""}
          <button id="refresh" title="${esc(t.tip.refresh)}">${t.refresh}</button>
        </nav>
      </header>
      <main>${body}</main>`;
    if (showEditor && customElements.get("asc-editor")) {
      if (!this._editor) this._editor = document.createElement("asc-editor");
      if (this._linkTarget) {
        this._editor.openCover(this._linkTarget);
        this._linkTarget = null;
      }
      this._editor.hass = this._hass;
      this.shadowRoot.querySelector("main").appendChild(this._editor);
    }
    this.shadowRoot.querySelectorAll(".scroll").forEach((el, i) => {
      el.scrollLeft = scroll[i] || 0;
    });
  }
}

if (!customElements.get("asc-summary-panel")) {
  customElements.define("asc-summary-panel", AscSummaryPanel);
}
