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
    tab_sun: "Sun",
    wake: "wake-up light",
    presence_sim: "presence simulation",
    maintenance: "service due",
    view: "View",
    view_tiles: "Room tiles",
    view_table: "Table",
    bar_icons: "Icons in the info bar",
    no_area: "No room",
    rooms_row: "Rooms side by side",
    linked_hint: "{n} entities",
    timeline: "Day",
    tl: {
      up: "Morning drive", down: "Evening drive", privacy: "Privacy", sun: "Sun on the window",
      now: "Now", night: "Night",
    },
    why: "Why?",
    why_title: "Why this target?",
    why_wishes: "What the functions want (highest priority first)",
    why_winner: "decides",
    why_blocked: "Not driven because",
    why_none: "No function wants anything at the moment.",
    why_priority: "Priority",
    why_function: "Function",
    close: "Close",
    sun_title: "Sun and windows",
    sun_hint: "The outer circle is the horizon, the middle is straight overhead. The orange line is the path of the sun today, the dot is the sun now. The coloured areas show where the sun is on a window (direction and elevation limits of the shading).",
    sun_cover: "Window",
    sun_all: "All covers",
    sun_below: "The sun is below the horizon.",
    sun_now: "Sun now",
    sun_on: "Sun on the window now",
    tab_globals: "Globals",
    quick: "Control",
    quick_show: "Show control",
    mode_to_expert: "Expert view",
    mode_to_easy: "Easy view",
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
    prot: { rain: "waterdrops", wind: "wind", frost: "frost", rain_window: "rain", storm: "storm warning", hail: "hail warning" },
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
      tab_sun: "Path of the sun today and the sun range of every window",
      view: "Room tiles or the table with all details (stored in this browser). Default: room tiles in the easy view, table in the expert view",
      rooms_row: "Put the rooms next to each other to fill the page; the covers of a room stay in one row as long as there is room (stored in this browser)",
      bar_icons: "Show the values of the info bar with icons (stored in this browser)",
      why: "Which functions want what, and what holds the cover back",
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
      mode: "Switch between the easy and the expert view (this browser, also for Edit covers): easy shows room tiles and the main settings, expert the table and every setting",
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
        timeline: "The day of the cover: night, privacy, sun on the window, drives and now",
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
    tab_sun: "Sonne",
    wake: "Wecklicht",
    presence_sim: "Anwesenheitssimulation",
    maintenance: "Wartung fällig",
    view: "Ansicht",
    view_tiles: "Raum-Kacheln",
    view_table: "Tabelle",
    bar_icons: "Symbole in der Infoleiste",
    no_area: "Ohne Raum",
    rooms_row: "Räume nebeneinander",
    linked_hint: "{n} Entitäten",
    timeline: "Tagesablauf",
    tl: {
      up: "Morgens öffnen", down: "Abends schließen", privacy: "Sichtschutz", sun: "Sonne am Fenster",
      now: "Jetzt", night: "Nacht",
    },
    why: "Warum?",
    why_title: "Warum dieses Ziel?",
    why_wishes: "Was die Funktionen wollen (höchste Priorität zuerst)",
    why_winner: "entscheidet",
    why_blocked: "Nicht gefahren, weil",
    why_none: "Gerade will keine Funktion etwas.",
    why_priority: "Priorität",
    why_function: "Funktion",
    close: "Schließen",
    sun_title: "Sonne und Fenster",
    sun_hint: "Der äußere Kreis ist der Horizont, die Mitte ist senkrecht über dir. Die orange Linie ist die Sonnenbahn heute, der Punkt die Sonne jetzt. Die farbigen Flächen zeigen, wo die Sonne auf ein Fenster scheint (Richtung und Höhengrenzen der Beschattung).",
    sun_cover: "Fenster",
    sun_all: "Alle Rollläden",
    sun_below: "Die Sonne ist unter dem Horizont.",
    sun_now: "Sonne jetzt",
    sun_on: "Sonne jetzt am Fenster",
    tab_globals: "Global",
    quick: "Steuern",
    quick_show: "Steuern einblenden",
    mode_to_expert: "Experten-Ansicht",
    mode_to_easy: "Einfache Ansicht",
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
    prot: { rain: "Wassertropfen", wind: "Wind", frost: "Frost", rain_window: "Regen", storm: "Sturmwarnung", hail: "Hagelwarnung" },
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
      tab_sun: "Sonnenbahn heute und der Sonnenbereich jedes Fensters",
      view: "Raum-Kacheln oder die Tabelle mit allen Details (in diesem Browser gespeichert). Standard: Raum-Kacheln in der einfachen Ansicht, Tabelle in der Experten-Ansicht",
      rooms_row: "Räume nebeneinander, damit die Seite gefüllt wird; die Rollläden eines Raums bleiben in einer Reihe, solange der Platz reicht (in diesem Browser gespeichert)",
      bar_icons: "Werte der Infoleiste mit Symbolen zeigen (in diesem Browser gespeichert)",
      why: "Welche Funktion was will und was den Rollladen zurückhält",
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
      mode: "Zwischen einfacher und Experten-Ansicht wechseln (dieser Browser, auch für Rollläden bearbeiten): einfach zeigt Raum-Kacheln und die Haupteinstellungen, Experte die Tabelle und alle Einstellungen",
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
        timeline: "Der Tag des Rollladens: Nacht, Sichtschutz, Sonne am Fenster, Fahrten und jetzt",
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
  "last", "position", "target", "blocked", "shading", "window", "residents", "timeline",
];
const COLUMNS_DEFAULT = COLUMNS.filter((k) => !["party", "residents", "timeline"].includes(k));
const COLUMNS_KEY = "autoshutterscontrol-columns";

// Items of the info bar above the table; day, season and sun times only on request
const BAR_ITEMS = [
  "sun", "forecast", "house", "brightness", "protections", "temperature", "wind", "rain",
  "day", "season", "sun_times",
];
const BAR_DEFAULT = BAR_ITEMS.filter((k) => !["day", "season", "sun_times"].includes(k));
const BAR_KEY = "autoshutterscontrol-bar";
// Icons of the info bar (Material Design Icons, shown with ha-icon)
const BAR_ICONS = {
  sun: "mdi:weather-sunny", forecast: "mdi:thermometer-lines", house: "mdi:home-account",
  brightness: "mdi:brightness-6", protections: "mdi:shield-check", temperature: "mdi:thermometer",
  wind: "mdi:weather-windy", rain: "mdi:weather-rainy", day: "mdi:calendar-today",
  season: "mdi:snowflake-thermometer", sun_times: "mdi:weather-sunset",
};
const BAR_ICONS_KEY = "autoshutterscontrol-bar-icons";
// Room tiles or the table (per browser)
// Tiles or table of the overview (the editor keeps its easy/expert view under EDIT_VIEW_KEY)
const VIEW_KEY = "autoshutterscontrol-overview-view";
const EDIT_VIEW_KEY = "autoshutterscontrol-view";
const ROOMS_ROW_KEY = "autoshutterscontrol-rooms-row";
const LINKED_KEY = "autoshutterscontrol-linked-open";

// Local storage that may be missing (private mode): the choice lasts until a reload
function loadSetting(key, fallback) {
  try {
    const value = localStorage.getItem(key);
    return value === null ? fallback : value;
  } catch (_err) {
    return fallback;
  }
}

function saveSetting(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch (_err) {
    // nothing stored
  }
}

// Minutes since local midnight in the time zone of Home Assistant (or of the browser)
function dayMinutes(hass, iso) {
  if (!iso) return null;
  const parts = new Intl.DateTimeFormat("en-GB", {
    hour: "2-digit", minute: "2-digit", hourCycle: "h23", timeZone: timeZone(hass),
  }).formatToParts(new Date(iso));
  const get = (type) => Number(parts.find((p) => p.type === type)?.value || 0);
  return get("hour") * 60 + get("minute");
}

// A cover as a small picture: 0 % closed, 100 % open (same look as the dashboard card)
function shutterSvg(position, target, awning) {
  const pos = Math.max(0, Math.min(100, Number(position ?? 0)));
  const hasTarget = target !== null && target !== undefined;
  if (awning) {
    const len = 10 + pos * 0.8;
    const tx = hasTarget ? 10 + Number(target) * 0.8 : null;
    return `<svg viewBox="0 0 100 70" class="shutter" aria-hidden="true">
      <rect x="2" y="4" width="6" height="62" rx="1" class="wall"/>
      <rect x="6" y="6" width="8" height="6" rx="2" class="box"/>
      <line x1="10" y1="10" x2="${len}" y2="${10 + pos * 0.25}" class="cloth"/>
      <line x1="10" y1="40" x2="${len}" y2="${10 + pos * 0.25}" class="arm"/>
      ${tx === null ? "" : `<circle cx="${tx}" cy="${10 + Number(target) * 0.25}" r="2.2" class="target"/>`}
    </svg>`;
  }
  const top = 10;
  const height = 54;
  const curtain = (height * (100 - pos)) / 100;
  const slats = [];
  for (let y = top + curtain - 4; y > top; y -= 4.5) {
    slats.push(`<line x1="12" x2="88" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" class="slat"/>`);
  }
  const ty = hasTarget ? top + (height * (100 - Math.max(0, Math.min(100, Number(target))))) / 100 : null;
  return `<svg viewBox="0 0 100 70" class="shutter" aria-hidden="true">
    <rect x="8" y="4" width="84" height="64" rx="3" class="frame"/>
    <rect x="12" y="${top}" width="76" height="${height}" class="glass"/>
    <line x1="50" x2="50" y1="${top}" y2="${top + height}" class="mullion"/>
    <rect x="12" y="${top}" width="76" height="${curtain.toFixed(1)}" class="cloth"/>
    ${slats.join("")}
    <rect x="6" y="2" width="88" height="8" rx="2" class="box"/>
    ${ty === null ? "" : `<line x1="4" x2="96" y1="${ty.toFixed(1)}" y2="${ty.toFixed(1)}" class="target"/>`}
  </svg>`;
}

// Point of the compass: azimuth clockwise from north, elevation 90° in the middle
const COMPASS_R = 150;
function compassPoint(azimuth, elevation) {
  const r = (COMPASS_R * (90 - Math.max(0, Math.min(90, elevation)))) / 90;
  const a = (azimuth * Math.PI) / 180;
  return [r * Math.sin(a), -r * Math.cos(a)];
}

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
    // Linked sensors and values folded or open (toggle does not bubble)
    this.shadowRoot.addEventListener(
      "toggle",
      (ev) => {
        if (ev.target?.id !== "linked") return;
        this._linkedOpen = ev.target.open;
        saveSetting(LINKED_KEY, ev.target.open ? "open" : "closed");
      },
      true
    );
    // The editor is done with the global settings: back to the tab Global
    this.shadowRoot.addEventListener("asc-editor-done", () => {
      this._globalsEditing = false;
      this._loadGlobals();
    });
  }

  _change(ev) {
    const el = ev.target;
    if (el.dataset.view !== undefined) {
      this._view = el.value;
      saveSetting(VIEW_KEY, el.value);
      this._render();
      return;
    }
    if (el.dataset.roomsRow !== undefined) {
      this._roomsRow = el.checked;
      saveSetting(ROOMS_ROW_KEY, el.checked ? "on" : "off");
      this._render();
      return;
    }
    if (el.dataset.barIcons !== undefined) {
      this._barIcons = el.checked;
      saveSetting(BAR_ICONS_KEY, el.checked ? "on" : "off");
      this._render();
      return;
    }
    if (el.dataset.sunCover !== undefined) {
      this._sunCover = el.value;
      this._render();
      return;
    }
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
      () => this._overviewData() && !document.hidden && this._load(),
      10000
    );
    this._onVisible = () => {
      if (!document.hidden && this._overviewData() && this._hass) this._load();
    };
    document.addEventListener("visibilitychange", this._onVisible);
    if (this._hass) this._load();
  }

  disconnectedCallback() {
    window.clearInterval(this._timer);
    this._timer = null;
    document.removeEventListener("visibilitychange", this._onVisible);
  }

  // Tabs that show the data of the overview
  _overviewData() {
    return !this._tab || this._tab === "overview" || this._tab === "sun";
  }

  // Easy or expert view: as chosen in the editor of this browser, else the global setting
  get _easy() {
    const stored = loadSetting(EDIT_VIEW_KEY, null);
    const mode = stored === "easy" || stored === "expert" ? stored : this._data?.global?.view;
    return (mode || "easy") === "easy";
  }

  get _view() {
    if (this._viewChoice) return this._viewChoice;
    const stored = loadSetting(VIEW_KEY, null);
    if (stored === "tiles" || stored === "table") return stored;
    return this._easy ? "tiles" : "table";
  }

  get _roomsRow() {
    if (this._roomsRowChoice === undefined) this._roomsRowChoice = loadSetting(ROOMS_ROW_KEY, "on") !== "off";
    return this._roomsRowChoice;
  }

  set _roomsRow(value) {
    this._roomsRowChoice = Boolean(value);
  }

  // Linked sensors and values: folded with the room tiles or in the easy view, unless opened here
  get _linkedOpen() {
    if (this._linkedChoice === undefined) {
      const stored = loadSetting(LINKED_KEY, null);
      if (stored === "open" || stored === "closed") return stored === "open";
      return !(this._view === "tiles" || this._easy);
    }
    return this._linkedChoice;
  }

  set _linkedOpen(value) {
    this._linkedChoice = Boolean(value);
  }

  set _view(value) {
    this._viewChoice = value === "table" ? "table" : "tiles";
  }

  get _barIcons() {
    if (this._barIconsChoice === undefined) this._barIconsChoice = loadSetting(BAR_ICONS_KEY, "on") !== "off";
    return this._barIconsChoice;
  }

  set _barIcons(value) {
    this._barIconsChoice = value;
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
    const why = ev.target.closest("[data-why]");
    if (why) {
      this._why = why.dataset.why;
      this._render();
      return;
    }
    if (ev.target.closest("#why_close") || ev.target.classList?.contains("backdrop")) {
      this._why = null;
      this._render();
      return;
    }
    if (ev.target.closest("#toggle_mode")) {
      // Easy or expert view: stored like the editor does; the tiles/table follow it
      saveSetting(EDIT_VIEW_KEY, this._easy ? "expert" : "easy");
      this._viewChoice = undefined;
      this._linkedChoice = undefined;
      try {
        localStorage.removeItem(VIEW_KEY);
        localStorage.removeItem(LINKED_KEY);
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
        this._why = null;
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
        const flags = this._flags(c);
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
          timeline: this._timeline(c, true),
        };
        return `<tr>
          <td class="name">${this._entity(c.entity_id, c.name)} ${this._whyButton(c)}${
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
      .map((k) =>
        this._barIcons
          ? `<span class="ico" title="${esc(t[k])}: ${esc(t.tip[k])}"><ha-icon icon="${esc(this._barIcon(k, g))}"></ha-icon>${items[k]}</span>`
          : `<span title="${esc(t.tip[k])}"><b>${t[k]}</b> ${items[k]}</span>`
      )
      .join("");
    return `<div class="info">${info}</div>
      ${this._showQuick ? `<div class="choose">${this._viewBox()}${this._barBox()}${this._view === "table" ? this._columnBox() : ""}</div>` : ""}
      <div class="chips">${switches}${toggles ? this._actions() : ""}</div>`;
  }

  // Icon of an item of the info bar; protections and residents with the icon of their state
  _barIcon(key, g) {
    if (key === "protections") {
      const active = Object.entries(g.protections || {}).find(([, v]) => v);
      if (active && g.icons?.protections?.[active[0]]) return g.icons.protections[active[0]];
    }
    if (key === "house" && g.icons?.house) return g.icons.house;
    if (key === "rain") {
      const state = String(g.weather?.rain?.state ?? "").toLowerCase();
      if (["off", "dry", "0"].includes(state)) return "mdi:weather-partly-cloudy";
    }
    if (key === "sun" && Number(g.sun_elevation) <= 0) return "mdi:weather-night";
    return BAR_ICONS[key];
  }

  // Show control: tiles or table, icons in the info bar
  _viewBox() {
    const t = this._t;
    const view = this._view;
    const radio = (value, label) =>
      `<label class="q"><input type="radio" name="asc-view" data-view value="${value}" ${view === value ? "checked" : ""}> ${esc(label)}</label>`;
    return `<div class="colbox" title="${esc(t.tip.view)}"><b>${esc(t.view)}</b>${radio("tiles", t.view_tiles)}${radio(
      "table",
      t.view_table
    )}${
      view === "tiles"
        ? `<label class="q" title="${esc(t.tip.rooms_row)}"><input type="checkbox" data-rooms-row ${
            this._roomsRow ? "checked" : ""
          }> ${esc(t.rooms_row)}</label>`
        : ""
    }<label class="q" title="${esc(t.tip.bar_icons)}"><input type="checkbox" data-bar-icons ${
      this._barIcons ? "checked" : ""
    }> ${esc(t.bar_icons)}</label></div>`;
  }

  // The day of a cover as a bar from midnight to midnight
  _timeline(c, wide = false) {
    const tl = c.timeline;
    if (!tl) return "";
    const t = this._t;
    const m = (iso) => dayMinutes(this._hass, iso);
    const pct = (min) => `${((Math.max(0, Math.min(1440, min)) / 1440) * 100).toFixed(2)}%`;
    const seg = (from, to, cls, title) =>
      from === null || to === null || to <= from
        ? ""
        : `<span class="seg ${cls}" style="left:${pct(from)};width:calc(${pct(to)} - ${pct(from)})" title="${esc(title)}"></span>`;
    const span = (a, b) => `${this._time(a, false)}–${this._time(b, false)}`;
    const up = m(tl.up);
    const down = m(tl.down);
    const parts = [];
    if (up !== null) parts.push(seg(0, up, "night", `${t.tl.night} – ${this._time(tl.up, false)}`));
    if (down !== null) parts.push(seg(down, 1440, "night", `${t.tl.night} ${this._time(tl.down, false)} –`));
    for (const [a, b] of tl.sun || []) {
      const from = m(a);
      let to = m(b);
      if (to !== null && from !== null && to < from) to = 1440;
      parts.push(seg(from, to, "sun", `${t.tl.sun} ${span(a, b)}`));
    }
    if (tl.privacy_up && up !== null) parts.push(seg(m(tl.privacy_up), up, "privacy", `${t.tl.privacy} ${span(tl.privacy_up, tl.up)}`));
    if (tl.privacy_down && down !== null)
      parts.push(seg(m(tl.privacy_down), down, "privacy", `${t.tl.privacy} ${span(tl.privacy_down, tl.down)}`));
    const mark = (min, cls, title) =>
      min === null ? "" : `<span class="mark ${cls}" style="left:${pct(min)}" title="${esc(title)}"></span>`;
    parts.push(mark(up, "up", `${t.tl.up} ${this._time(tl.up, false)}`));
    parts.push(mark(down, "down", `${t.tl.down} ${this._time(tl.down, false)}`));
    parts.push(mark(m(this._data.time), "now", `${t.tl.now} ${this._time(this._data.time, false)}`));
    const hours = [0, 6, 12, 18, 24].map((h) => `<span style="left:${pct(h * 60)}">${h}</span>`).join("");
    return `<div class="timeline ${wide ? "wide" : ""}" title="${esc(t.tip.cols.timeline)}"><div class="bar">${parts.join(
      ""
    )}</div><div class="hours">${hours}</div></div>`;
  }

  _flags(c) {
    const t = this._t;
    const flags = [];
    if (!c.automatic) flags.push(t.automatic_off);
    if (c.paused) flags.push(t.paused);
    if (c.simulation) flags.push(t.simulation);
    if (c.override_until) flags.push(`${t.override} ${this._time(c.override_until, false)}`);
    if (c.hot_day) flags.push(t.hot_day);
    if (c.holiday_day) flags.push(t.holiday_day);
    if (c.tv) flags.push(t.tv);
    if (c.wake) flags.push(t.wake);
    if (c.presence_sim) flags.push(t.presence_sim);
    if (c.maintenance) flags.push(t.maintenance);
    if (c.interval_until) flags.push(`${t.interval} ${this._time(c.interval_until, false)}`);
    if (c.quiet) flags.push(t.quiet);
    for (const p of c.protections) flags.push(t.prot[p] || p);
    return flags;
  }

  _whyButton(c) {
    return `<button class="why" data-why="${esc(c.subentry_id)}" title="${esc(this._t.tip.why)}">?</button>`;
  }

  // One cover as a tile: picture, position and target, reason, timeline
  _tile(c) {
    const t = this._t;
    const icon = (name) => (name ? `<ha-icon icon="${esc(name)}"></ha-icon>` : "");
    const chips = [];
    if (c.target_reason) chips.push(`<span class="chip on">${icon(c.icons?.target)}${esc(c.target_reason)}</span>`);
    if (c.blocked_by) {
      chips.push(
        `<span class="chip warn">${icon(c.icons?.blocked)}${esc(c.blocked_by)}${
          c.blocked_until ? ` ${esc(t.until)} ${this._time(c.blocked_until, false)}` : ""
        }</span>`
      );
    }
    if (c.window && c.window_since) chips.push(`<span class="chip">${icon(c.icons?.window)}${esc(c.window)}</span>`);
    if (c.shading_info?.shaded) chips.push(`<span class="chip">${icon(c.icons?.shading)}${esc(c.shading)}</span>`);
    for (const f of this._flags(c)) chips.push(`<span class="chip warn">${esc(f)}</span>`);
    const next = [
      c.next_up ? `▲ ${this._time(c.next_up, false)}` : "",
      c.next_down ? `▼ ${this._time(c.next_down, false)}` : "",
    ].filter(Boolean);
    return `<div class="tile">
      <div class="tile-head">${this._entity(c.entity_id, c.name)}${this._whyButton(c)}</div>
      ${c.profile ? `<small>${esc(c.profile)}</small>` : ""}
      <div class="tile-body">
        ${shutterSvg(c.position, c.target_position, c.awning)}
        <div class="tile-info">
          <div class="pos">${this._num(c.position, " %")}${
            c.target_position !== null && c.target_position !== undefined && c.target_position !== c.position
              ? ` <span class="arrow">→</span> ${this._num(c.target_position, " %")}`
              : ""
          }</div>
          ${next.length ? `<small>${esc(next.join("  "))}</small>` : ""}
          <div class="tile-chips">${chips.join("")}</div>
        </div>
      </div>
      ${this._timeline(c)}
      ${this._showQuick ? this._quick(c) : ""}
    </div>`;
  }

  // All covers as tiles, grouped by the rooms of Home Assistant
  _tiles() {
    const t = this._t;
    const rooms = new Map();
    for (const c of this._data.covers) {
      const room = c.area || "";
      if (!rooms.has(room)) rooms.set(room, []);
      rooms.get(room).push(c);
    }
    const names = [...rooms.keys()].sort((a, b) => (a === "" ? 1 : b === "" ? -1 : a.localeCompare(b)));
    // Side by side: a room is as wide as its covers in one row (--n), the rows fill the page
    return `<div class="rooms ${this._roomsRow ? "row" : ""}">${names
      .map(
        (room) =>
          `<section class="room" style="--n:${rooms.get(room).length}"><h3>${esc(room || t.no_area)}</h3><div class="tiles">${rooms
            .get(room)
            .map((c) => this._tile(c))
            .join("")}</div></section>`
      )
      .join("")}</div>`;
  }

  // "Why?": the wishes of the last decision, kept open over the refreshes
  _whyDialog() {
    if (!this._why || !this._data) return "";
    const c = this._data.covers.find((x) => x.subentry_id === this._why);
    if (!c) return "";
    const t = this._t;
    const w = c.why || {};
    const icon = (name) => (name ? `<ha-icon icon="${esc(name)}"></ha-icon>` : "");
    const rows = (w.wishes || [])
      .map(
        (x) => `<tr class="${x.winner ? "winner" : ""}"><td>${icon(x.icon)}</td><td>${esc(x.reason || x.source)}${
          x.winner ? ` <b>(${esc(t.why_winner)})</b>` : ""
        }</td><td>${this._num(x.position, " %")}</td><td>${esc(x.priority)}</td></tr>`
      )
      .join("");
    return `<div class="backdrop"><div class="dialog" role="dialog" aria-modal="true" aria-label="${esc(t.why_title)}">
      <div class="dialog-head"><h2>${esc(c.name)} – ${esc(t.why_title)}</h2><button id="why_close" title="${esc(t.close)}">✕</button></div>
      <p>${icon(c.icons?.target)} <b>${esc(t.target)}:</b> ${esc(c.target ?? t.none)} ${this._num(c.target_position, " %")} · ${esc(
        c.target_reason ?? ""
      )}</p>
      ${
        w.blocked
          ? `<p class="warn">${icon(w.blocked_icon)} <b>${esc(t.why_blocked)}:</b> ${esc(w.blocked)}${
              w.blocked_until ? ` (${esc(t.until)} ${this._time(w.blocked_until)})` : ""
            }</p>`
          : ""
      }
      <h3>${esc(t.why_wishes)}</h3>
      ${
        rows
          ? `<table><thead><tr><th></th><th>${esc(t.why_function)}</th><th>${esc(t.position)}</th><th>${esc(
              t.why_priority
            )}</th></tr></thead><tbody>${rows}</tbody></table>`
          : `<p>${esc(t.why_none)}</p>`
      }
    </div></div>`;
  }

  // Tab Sun: compass with the path of the sun and the sun range of the windows
  _sunHtml() {
    const t = this._t;
    const g = this._data.global;
    const covers = this._data.covers.filter((c) => c.window_direction && c.shading_info?.off !== "cover");
    const chosen = this._sunCover && covers.some((c) => c.subentry_id === this._sunCover) ? this._sunCover : "";
    const shown = chosen ? covers.filter((c) => c.subentry_id === chosen) : covers;
    const color = (i) => `hsl(${(i * 137) % 360} 65% 50%)`;
    const R = COMPASS_R;
    const xy = ([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`;
    const sectors = shown
      .map((c, i) => {
        const d = c.window_direction;
        const start = Number(d.start);
        let span = (((Number(d.end) - start) % 360) + 360) % 360;
        if (span === 0) span = 359.9;
        const end = start + span;
        const low = Math.max(0, Number(d.elevation_min ?? 0));
        const high = Math.min(90, Number(d.elevation_max ?? 90));
        const large = span > 180 ? 1 : 0;
        const ro = (R * (90 - low)) / 90;
        const ri = (R * (90 - high)) / 90;
        const path = `M ${xy(compassPoint(start, low))} A ${ro.toFixed(1)} ${ro.toFixed(1)} 0 ${large} 1 ${xy(
          compassPoint(end, low)
        )} L ${xy(compassPoint(end, high))} A ${ri.toFixed(1)} ${ri.toFixed(1)} 0 ${large} 0 ${xy(
          compassPoint(start, high)
        )} Z`;
        const [wx, wy] = compassPoint(d.azimuth, 0);
        const col = color(covers.indexOf(c));
        return `<path d="${path}" fill="${col}" fill-opacity="${chosen ? 0.35 : 0.18}" stroke="${col}" stroke-width="1"><title>${esc(
          c.name
        )}</title></path><line x1="0" y1="0" x2="${wx.toFixed(1)}" y2="${wy.toFixed(1)}" stroke="${col}" stroke-width="2"/>`;
      })
      .join("");
    // The path of the sun above the horizon, with the full hours every two hours
    const points = (g.sun_path || []).filter((p) => p.el >= 0);
    const line = points.map((p) => xy(compassPoint(p.az, p.el))).join(" ");
    const hours = points
      .filter((p) => {
        const min = dayMinutes(this._hass, p.t);
        return min !== null && min % 120 === 0;
      })
      .map((p) => {
        const [x, y] = compassPoint(p.az, p.el);
        return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2" class="hour"/><text x="${(x + 5).toFixed(1)}" y="${(y - 4).toFixed(
          1
        )}" class="hourtext">${esc(this._time(p.t, false))}</text>`;
      })
      .join("");
    const up = Number(g.sun_elevation) > 0;
    const [sx, sy] = up ? compassPoint(Number(g.sun_azimuth), Number(g.sun_elevation)) : [0, 0];
    const rings = [0, 30, 60]
      .map((el) => `<circle r="${((R * (90 - el)) / 90).toFixed(1)}" class="ring"/>`)
      .join("");
    const labels = [0, 2, 4, 6]
      .map((i) => {
        const a = (i * Math.PI) / 4;
        const x = (R + 14) * Math.sin(a);
        const y = -(R + 14) * Math.cos(a);
        return `<text x="${x.toFixed(1)}" y="${(y + 5).toFixed(1)}" class="dir">${esc(t.compass[i])}</text>`;
      })
      .join("");
    const svg = `<svg class="compass" viewBox="-175 -175 350 350" role="img" aria-label="${esc(t.sun_title)}">
      ${rings}<line x1="-${R}" y1="0" x2="${R}" y2="0" class="ring"/><line x1="0" y1="-${R}" x2="0" y2="${R}" class="ring"/>
      ${labels}${sectors}
      ${line ? `<polyline points="${line}" class="sunpath"/>` : ""}${hours}
      ${up ? `<circle cx="${sx.toFixed(1)}" cy="${sy.toFixed(1)}" r="8" class="sunnow"><title>${esc(t.sun_now)}</title></circle>` : ""}
    </svg>`;
    const legend = covers
      .map((c, i) => {
        const d = c.window_direction;
        const on = c.shading_info?.sun_on_window;
        return `<li class="${chosen && chosen !== c.subentry_id ? "dim" : ""}"><span class="dot" style="background:${color(i)}"></span>${this._entity(
          c.entity_id,
          c.name
        )}<small>${esc(`${t.window_dir} ${d.azimuth}° · ${t.sun_range} ${d.start}–${d.end}° · ${d.elevation_min ?? 0}–${d.elevation_max ?? 90}°`)}</small>${
          on ? `<span class="chip on">${esc(t.sun_on)}</span>` : ""
        }</li>`;
      })
      .join("");
    const options = [`<option value="">${esc(t.sun_all)}</option>`]
      .concat(covers.map((c) => `<option value="${esc(c.subentry_id)}" ${chosen === c.subentry_id ? "selected" : ""}>${esc(c.name)}</option>`))
      .join("");
    return `<div class="card"><h2>${esc(t.sun_title)}</h2>
      <p class="hint"><small>${esc(t.sun_hint)}</small></p>
      <p>${esc(t.sun_now)}: ${t.azimuth} ${this._num(g.sun_azimuth, "°")}, ${t.elevation} ${this._num(g.sun_elevation, "°")}${
        up ? "" : ` · ${esc(t.sun_below)}`
      }</p>
      <label class="q">${esc(t.sun_cover)} <select data-sun-cover>${options}</select></label>
      <div class="sunwrap">${svg}<ul class="legend">${legend}</ul></div></div>`;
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
            <span><button class="link" id="toggle_mode" title="${esc(t.tip.mode)}">${
              this._easy ? t.mode_to_expert : t.mode_to_easy
            }</button> <button class="link" id="toggle_quick" title="${esc(t.tip.quick)}" aria-pressed="${this._showQuick ? "true" : "false"}">${
              this._showQuick ? t.quick_hide : t.quick_show
            }</button></span></div>
          ${this._globalInfo()}
          ${this._view === "tiles" ? this._tiles() : `<div class="scroll"><table class="covers">
            <thead><tr>
              <th title="${esc(t.tip.cols.covers)}">${t.covers}</th>${this._showQuick ? `<th title="${esc(t.tip.cols.quick)}">${t.quick}</th>` : ""}${this._columns()
                .map((k) => `<th title="${esc(t.tip.cols[k])}">${t[k]}</th>`)
                .join("")}
            </tr></thead>
            <tbody>${this._coverRows()}</tbody>
          </table></div>`}
        </div>
        <div class="card">
          <details id="linked" ${this._linkedOpen ? "open" : ""}><summary><h2>${t.linked}</h2> <small>${esc(
            t.linked_hint.replace("{n}", String((this._data.entities || []).length))
          )}</small></summary>
          <div class="scroll"><table>
            <thead><tr>
              <th title="${esc(t.tip.cols.entity)}">${t.entity}</th><th title="${esc(t.tip.cols.value)}">${t.value}</th><th title="${esc(t.tip.cols.setting)}">${t.setting}</th><th title="${esc(t.tip.cols.used_by)}">${t.used_by}</th>
              <th title="${esc(t.tip.cols.changed)}">${t.changed}</th>
            </tr></thead>
            <tbody>${this._entityRows()}</tbody>
          </table></div></details>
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
    else if (this._tab === "sun") body = this._error || !this._data ? body : this._sunHtml();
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
        /* Room tiles */
        .rooms { display: grid; gap: 10px; margin-top: 10px; }
        .room { border: 1px solid var(--divider-color); border-radius: 12px; padding: 0 10px 10px; min-width: 0; }
        .room h3 { margin: 8px 0 6px; font-size: 15px; font-weight: 500; color: var(--secondary-text-color); }
        .tiles { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
        /* Side by side: rows of rooms; the covers of a room only wrap when the room is narrower than the page */
        .rooms.row { display: flex; flex-wrap: wrap; align-items: stretch; }
        .rooms.row .room { flex: 1 1 calc(var(--n) * 270px + 12px); max-width: 100%; box-sizing: border-box; }
        .rooms.row .tiles { display: flex; flex-wrap: wrap; }
        .rooms.row .tile { flex: 1 1 260px; min-width: 0; }
        details#linked > summary { cursor: pointer; list-style-position: inside; display: list-item; margin: 4px 0; }
        details#linked > summary h2 { display: inline; }
        details#linked > summary small { color: var(--secondary-text-color); margin-left: 6px; }
        .tile { border: 1px solid var(--divider-color); border-radius: 10px; padding: 10px; display: grid; gap: 6px;
          align-content: start; background: var(--card-background-color, #fff); }
        .tile-head { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-weight: 500; }
        .tile-body { display: flex; gap: 10px; align-items: flex-start; }
        .tile-info { display: grid; gap: 4px; flex: 1; min-width: 0; }
        .tile .pos { font-size: 20px; font-weight: 500; }
        .tile .arrow { color: var(--warning-color, #db7c00); }
        .tile-chips { display: flex; flex-wrap: wrap; gap: 4px; }
        .chip ha-icon, .ico ha-icon, .dialog ha-icon { --mdc-icon-size: 16px; margin-right: 3px; vertical-align: -3px; }
        .chip.warn { color: var(--warning-color, #db7c00); border-color: var(--warning-color, #db7c00); }
        .info .ico { display: inline-flex; align-items: center; gap: 2px; }
        .info .ico ha-icon { --mdc-icon-size: 18px; color: var(--state-icon-color, var(--secondary-text-color)); }
        .shutter { width: 72px; flex: none; }
        .frame { fill: var(--secondary-background-color, #eee); stroke: var(--divider-color); }
        .glass { fill: rgba(120, 170, 220, .25); }
        .mullion { stroke: var(--divider-color); stroke-width: 1; }
        .box, .wall { fill: var(--secondary-text-color); opacity: .55; }
        .cloth { fill: var(--primary-color); opacity: .85; stroke: var(--primary-color); stroke-width: 3; stroke-linecap: round; }
        .arm { stroke: var(--secondary-text-color); stroke-width: 1.2; }
        .slat { stroke: rgba(0, 0, 0, .25); stroke-width: .8; }
        .target { stroke: var(--warning-color, #db7c00); stroke-width: 1.4; stroke-dasharray: 3 2; fill: var(--warning-color, #db7c00); }
        button.why { width: 22px; height: 22px; padding: 0; border-radius: 50%; border: 1px solid var(--primary-color);
          color: var(--primary-color); font-size: 12px; line-height: 20px; flex: none; }
        td.name button.why { width: 14px; height: 14px; line-height: 13px; font-size: 9px; margin-left: 2px;
          border-color: var(--divider-color); color: var(--secondary-text-color); background: none; opacity: .7;
          vertical-align: 1px; }
        td.name button.why:hover, td.name button.why:focus-visible { opacity: 1; color: var(--primary-color);
          border-color: var(--primary-color); }
        /* Timeline: night, privacy, sun on the window, drives, now */
        .timeline { min-width: 180px; }
        .timeline.wide { min-width: 240px; }
        .timeline .bar { position: relative; height: 12px; border-radius: 6px; overflow: hidden;
          background: rgba(127, 190, 255, .25); }
        .timeline .seg { position: absolute; top: 0; bottom: 0; }
        .timeline .night { background: rgba(40, 50, 90, .55); }
        .timeline .privacy { background: repeating-linear-gradient(45deg, rgba(150, 90, 200, .7) 0 3px, transparent 3px 6px); }
        .timeline .sun { background: rgba(255, 193, 7, .85); top: 3px; bottom: 3px; }
        .timeline .mark { position: absolute; top: 0; bottom: 0; width: 2px; margin-left: -1px; }
        .timeline .mark.up, .timeline .mark.down { background: var(--primary-color); }
        .timeline .mark.now { background: var(--error-color, #db4437); width: 3px; }
        .timeline .hours { position: relative; height: 12px; font-size: 9px; color: var(--secondary-text-color); }
        .timeline .hours span { position: absolute; transform: translateX(-50%); }
        .timeline .hours span:first-child { transform: none; }
        .timeline .hours span:last-child { transform: translateX(-100%); }
        /* Why? */
        .backdrop { position: fixed; inset: 0; background: rgba(0, 0, 0, .45); display: flex; align-items: center;
          justify-content: center; z-index: 10; padding: 16px; }
        .dialog { background: var(--card-background-color, #fff); color: var(--primary-text-color); border-radius: 12px;
          padding: 16px; max-width: 560px; width: 100%; max-height: 90vh; overflow: auto; }
        .dialog-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
        .dialog h3 { font-size: 14px; font-weight: 500; margin: 12px 0 4px; }
        .dialog tr.winner td { font-weight: 500; color: var(--primary-color); }
        .dialog .warn { color: var(--warning-color, #db7c00); }
        /* Tab Sun */
        .sunwrap { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; margin-top: 8px; }
        svg.compass { width: 100%; max-width: 420px; flex: none; }
        .compass .ring { fill: none; stroke: var(--divider-color); stroke-width: 1; }
        .compass .dir { fill: var(--secondary-text-color); font-size: 13px; text-anchor: middle; }
        .compass .sunpath { fill: none; stroke: #ff9800; stroke-width: 2.5; }
        .compass .hour { fill: #ff9800; }
        .compass .hourtext { fill: var(--secondary-text-color); font-size: 9px; }
        .compass .sunnow { fill: #ffc107; stroke: #ff9800; stroke-width: 2; }
        .legend { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; flex: 1; min-width: 240px; font-size: 13px; }
        .legend li { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; }
        .legend li.dim { opacity: .45; }
        .legend small { flex-basis: 100%; padding-left: 18px; }
        .legend .dot { width: 10px; height: 10px; border-radius: 50%; flex: none; }
      </style>
      <header>
        <button id="menu" title="${esc(t.tip.menu)}">☰</button>
        <span class="grow">${t.title}</span>
        <a class="help" href="${DOCS}${userLang(this._hass).toLowerCase().startsWith("fr") ? "fr/aide.md" : t.help_page}" target="_blank" rel="noreferrer" title="${esc(t.tip.help)}">? ${t.help}</a>
        <nav>
          <button class="tab ${this._tab === "overview" ? "active" : ""}" data-tab="overview" title="${esc(t.tip.tab_overview)}">${t.tab_overview}</button>
          <button class="tab ${this._tab === "globals" ? "active" : ""}" data-tab="globals" title="${esc(t.tip.tab_globals)}">${t.tab_globals}</button>
          <button class="tab ${this._tab === "sun" ? "active" : ""}" data-tab="sun" title="${esc(t.tip.tab_sun)}">${t.tab_sun}</button>
          ${admin ? `<button class="tab ${editing ? "active" : ""}" data-tab="edit" title="${esc(t.tip.tab_edit)}">${t.tab_edit}</button>` : ""}
          <button id="refresh" title="${esc(t.tip.refresh)}">${t.refresh}</button>
        </nav>
      </header>
      <main>${body}</main>${this._tab === "overview" || !this._tab ? this._whyDialog() : ""}`;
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
