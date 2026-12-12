// AutoShuttersControl for HA: tab "Edit covers" of the sidebar page.
// Lists the covers, changes several at once (only the changed fields), adds,
// duplicates and removes covers. The values stay in the subentries.

const DOMAIN = "autoshutterscontrol";
const P = `component.${DOMAIN}.`;

const TEXTS = {
  en: {
    add: "Add covers",
    edit_selected: "Edit selected",
    delete_selected: "Remove selected",
    edit: "Edit",
    duplicate: "Duplicate",
    remove: "Remove",
    name: "Name",
    entity: "Cover",
    profile: "Profile",
    own: "Own values",
    no_profile: "–",
    keep: "unchanged",
    mixed: "different values",
    inherit: "Global",
    undo: "Undo",
    inherited: "inherited",
    from: { global: "global", profile: "profile", default: "default", preset: "preset" },
    save: "Save",
    saving: "Saving …",
    busy_save: "Saving …",
    busy_reload: "The covers are being set up …",
    busy_fhem: "Reading the FHEM values …",
    cancel: "Cancel",
    back: "Back",
    editing: "Edit",
    editing_n: "Edit {covers}",
    bulk_hint: "Only the fields you change are saved, for every selected cover. Everything else stays as it is.",
    condition_hint: "Conditions and actions are changed in the dialog (Reconfigure on the cover).",
    changes: "{n} changes",
    change1: "1 change",
    cover1: "1 cover",
    coverN: "{n} covers",
    saved: "Saved for {covers}.",
    saved_level: "Saved.",
    nothing: "Nothing changed.",
    admin_only: "Only administrators can change covers.",
    add_title: "Add covers",
    add_hint: "Choose the covers. They drive by the global schedule from now on.",
    add_button: "Add",
    added: "{covers} added.",
    dup_title: "Duplicate “{name}”",
    dup_hint:
      "The new covers get the profile and the own values of this cover. Window contacts and room sensors are not copied.",
    dup_button: "Duplicate",
    filter: "Filter",
    none_left: "No other covers in Home Assistant.",
    confirm_remove: "Remove {covers} from AutoShuttersControl? The covers themselves stay in Home Assistant.",
    removed: "{covers} removed.",
    empty: "No covers yet.",
    error: "Error",
    loading: "Loading …",
    on: "on",
    off: "off",
    profiles: "Profiles",
    profile_covers: "Covers",
    edit_global: "Edit global settings",
    editing_global: "Global settings",
    editing_profile: "Profile: {name}",
    to_default: "Default",
    global_hint: "Values set here apply to every cover that has no value of its own (in its profile or on the cover). Changes reload the integration.",
    profile_hint: "Values set here apply to every cover with this profile that has no value of its own.",
    no_profiles: "No profiles yet. Create them on the page of the integration (Add profile).",
    fhem: "Import from FHEM",
    preset_shading_only: "Preset: only shading",
    view_to_expert: "Expert view",
    view_to_easy: "Easy view",
    easy_more: "{n} more settings on this page in the expert view.",
    preset: "Preset",
    preset_normal: "Normal",
    preset_shading_only_name: "Only shading",
    preset_desc: "Only shading: ASC only shades (e.g. an awning): no morning or evening drive (Not by ASC), no residents, self defense, ventilation, lock-out, frost, advent or party. Can be changed afterwards.",
    preset_loaded: "Preset loaded into the fields. Check them and press Save.",
    fhem_title: "Import “{name}” from FHEM",
    fhem_hint:
      "In FHEM enter list -r followed by the name of the shutter, copy the output and paste it here. The define and attr lines from fhem.cfg work too, also with several shutters.",
    fhem_read: "Read",
    fhem_shutter: "FHEM shutter",
    fhem_devices: "FHEM devices and their entities in Home Assistant",
    fhem_used: "used for",
    fhem_take: "Enter values",
    fhem_none: "No shutter with ASC 1 or 2 found in the text.",
    fhem_entered: "{n} values from FHEM entered and marked. Check them, then save.",
    fhem_entered1: "1 value from FHEM entered and marked. Check it, then save.",
    fhem_nothing: "The values from FHEM already match the settings of this cover.",
    fhem_unmapped: "Without entity: {list}.",
    fhem_tilted_lost:
      "In FHEM the window contact knows tilted (ASC_WindowRec_subType threestate), the chosen entity is only an open/closed contact. For tilted choose the sensor of the window handle with the states open / tilted / closed.",
    fhem_not: "Not transferred: {list}.",
    fhem_report: "Taken from FHEM ({n})",
    fhem_preview: "These values come from FHEM ({n})",
    fhem_preview_hint: "Nothing is changed yet. Enter values puts them into the form, Save keeps them.",
    fhem_will_new: "will be entered",
    fhem_will_inherit_own: "will be inherited again (own value removed)",
    fhem_no_values: "No values for this cover in the text.",
    fhem_hide: "Hide",
    fhem_page: "Page",
    fhem_setting: "Setting",
    fhem_value: "Value from FHEM",
    fhem_status: "Status",
    fhem_new: "entered",
    fhem_same: "already so",
    fhem_inherit: "as inherited",
    fhem_inherit_own: "inherited again (own value removed)",
    tip: {
      edit: "Change the settings",
      duplicate: "Add more covers with the settings of this one",
      remove: "Remove from AutoShuttersControl (the cover itself stays in Home Assistant)",
      remove_yes: "Remove now",
      remove_no: "Keep",
      add: "Add covers that AutoShuttersControl should drive",
      add_yes: "Add the selected covers",
      dup_yes: "Add the selected covers with the copied settings",
      save: "Save all changes on every page",
      back: "Back without saving",
      undo: "Undo the change of this field",
      inherit: "Remove the own value: the field takes the value of the profile, the global settings or the default",
      preset: "Fill in the values of this preset (saved only with Save)",
      view: "Easy: only the main settings and everything already changed. Expert: every page and field. Remembered in this browser.",
      fhem: "Read the attributes of this shutter from FHEM ASC",
      fhem_read: "Read the pasted FHEM list",
      fhem_take: "Take over the checked values (saved only with Save)",
      fhem_back: "Back without taking over",
      fhem_goto: "Go to the page of this value",
      fhem_report_hide: "Hide the report",
      section: "Show the settings of this page",
      edit_profile: "Change the settings of this profile",
      drop: "Remove this entity",
      dismiss: "Close the message",
    },
  },
  de: {
    add: "Rollläden hinzufügen",
    edit_selected: "Auswahl bearbeiten",
    delete_selected: "Auswahl entfernen",
    edit: "Bearbeiten",
    duplicate: "Duplizieren",
    remove: "Entfernen",
    name: "Name",
    entity: "Rollladen",
    profile: "Profil",
    own: "Eigene Werte",
    no_profile: "–",
    keep: "unverändert",
    mixed: "verschiedene Werte",
    inherit: "Global",
    undo: "Zurück",
    inherited: "geerbt",
    from: { global: "global", profile: "Profil", default: "Standard", preset: "Vorlage" },
    save: "Speichern",
    saving: "Speichere …",
    busy_save: "Speichere …",
    busy_reload: "Die Rollläden werden eingerichtet …",
    busy_fhem: "Lese die FHEM-Werte …",
    cancel: "Abbrechen",
    back: "Zurück",
    editing: "Bearbeiten",
    editing_n: "{covers} bearbeiten",
    bulk_hint:
      "Gespeichert werden nur die Felder, die du änderst, und zwar bei jedem ausgewählten Rollladen. Alles andere bleibt, wie es ist.",
    condition_hint: "Bedingungen und Aktionen änderst du im Dialog (Neu konfigurieren am Rollladen).",
    changes: "{n} Änderungen",
    change1: "1 Änderung",
    cover1: "1 Rollladen",
    coverN: "{n} Rollläden",
    saved: "Für {covers} gespeichert.",
    saved_level: "Gespeichert.",
    nothing: "Nichts geändert.",
    admin_only: "Nur Administratoren können Rollläden ändern.",
    add_title: "Rollläden hinzufügen",
    add_hint: "Wähle die Rollläden. Sie fahren ab jetzt nach dem globalen Zeitplan.",
    add_button: "Hinzufügen",
    added: "{covers} hinzugefügt.",
    dup_title: "„{name}“ duplizieren",
    dup_hint:
      "Die neuen Rollläden bekommen das Profil und die eigenen Werte dieses Rollladens. Fensterkontakte und Raumsensoren werden nicht kopiert.",
    dup_button: "Duplizieren",
    filter: "Filter",
    none_left: "Keine weiteren Rollläden in Home Assistant.",
    confirm_remove:
      "{covers} aus AutoShuttersControl entfernen? Die Rollläden selbst bleiben in Home Assistant.",
    removed: "{covers} entfernt.",
    empty: "Noch keine Rollläden.",
    error: "Fehler",
    loading: "Lade …",
    on: "an",
    off: "aus",
    profiles: "Profile",
    profile_covers: "Rollläden",
    edit_global: "Globale Einstellungen bearbeiten",
    editing_global: "Globale Einstellungen",
    editing_profile: "Profil: {name}",
    to_default: "Standard",
    global_hint: "Werte hier gelten für jeden Rollladen, der weder im Profil noch am Rollladen einen eigenen Wert hat. Beim Speichern lädt die Integration neu.",
    profile_hint: "Werte hier gelten für jeden Rollladen mit diesem Profil, der keinen eigenen Wert hat.",
    no_profiles: "Noch keine Profile. Du legst sie auf der Seite der Integration an (Profil hinzufügen).",
    fhem: "Aus FHEM importieren",
    preset_shading_only: "Voreinstellung: Nur Beschattung",
    view_to_expert: "Experten-Ansicht",
    view_to_easy: "Einfache Ansicht",
    easy_more: "{n} weitere Einstellungen auf dieser Seite in der Experten-Ansicht.",
    preset: "Voreinstellung",
    preset_normal: "Normal",
    preset_shading_only_name: "Nur Beschattung",
    preset_desc: "Nur Beschattung: ASC beschattet nur (z. B. eine Markise): keine Fahrt morgens und abends (Nicht per ASC), keine Bewohner-, Selbstschutz-, Lüftungs-, Aussperrschutz-, Frost-, Advents- und Party-Funktion. Lässt sich danach ändern.",
    preset_loaded: "Voreinstellung in die Felder geladen. Prüfen und auf Speichern drücken.",
    fhem_title: "„{name}“ aus FHEM importieren",
    fhem_hint:
      "Gib in FHEM list -r und den Namen des Rollladens ein, kopiere die Ausgabe und füge sie hier ein. Die define- und attr-Zeilen aus der fhem.cfg gehen auch, auch mit mehreren Rollläden.",
    fhem_read: "Einlesen",
    fhem_shutter: "Rollladen in FHEM",
    fhem_devices: "FHEM-Geräte und ihre Entitäten in Home Assistant",
    fhem_used: "für",
    fhem_take: "Werte eintragen",
    fhem_none: "Im Text wurde kein Rollladen mit ASC 1 oder 2 gefunden.",
    fhem_entered: "{n} Werte aus FHEM eingetragen und markiert. Prüfe sie und speichere dann.",
    fhem_entered1: "1 Wert aus FHEM eingetragen und markiert. Prüfe ihn und speichere dann.",
    fhem_nothing: "Die Werte aus FHEM stimmen schon mit den Einstellungen dieses Rollladens überein.",
    fhem_unmapped: "Ohne Entität: {list}.",
    fhem_tilted_lost:
      "In FHEM kennt der Fensterkontakt gekippt (ASC_WindowRec_subType threestate), die gewählte Entität ist nur ein Kontakt offen/zu. Für gekippt den Sensor des Fenstergriffs mit den Zuständen offen / gekippt / geschlossen wählen.",
    fhem_not: "Nicht übernommen: {list}.",
    fhem_report: "Aus FHEM übernommen ({n})",
    fhem_preview: "Diese Werte kommen aus FHEM ({n})",
    fhem_preview_hint: "Noch ist nichts geändert. Werte eintragen setzt sie ins Formular, Speichern übernimmt sie.",
    fhem_will_new: "wird eingetragen",
    fhem_will_inherit_own: "wird wieder geerbt (eigener Wert entfällt)",
    fhem_no_values: "Für diesen Rollladen stehen keine Werte im Text.",
    fhem_hide: "Ausblenden",
    fhem_page: "Seite",
    fhem_setting: "Einstellung",
    fhem_value: "Wert aus FHEM",
    fhem_status: "Status",
    fhem_new: "eingetragen",
    fhem_same: "schon so",
    fhem_inherit: "wie geerbt",
    fhem_inherit_own: "wieder geerbt (eigener Wert entfernt)",
    tip: {
      edit: "Einstellungen ändern",
      duplicate: "Weitere Rollläden mit den Einstellungen dieses Rollladens hinzufügen",
      remove: "Aus AutoShuttersControl entfernen (der Rollladen selbst bleibt in Home Assistant)",
      remove_yes: "Jetzt entfernen",
      remove_no: "Behalten",
      add: "Rollläden hinzufügen, die AutoShuttersControl fahren soll",
      add_yes: "Die ausgewählten Rollläden hinzufügen",
      dup_yes: "Die ausgewählten Rollläden mit den kopierten Einstellungen hinzufügen",
      save: "Alle Änderungen auf allen Seiten speichern",
      back: "Zurück ohne Speichern",
      undo: "Änderung dieses Felds zurücknehmen",
      inherit: "Eigenen Wert entfernen: Das Feld übernimmt den Wert des Profils, der globalen Einstellungen oder den Standard",
      preset: "Werte dieser Voreinstellung eintragen (gespeichert erst mit Speichern)",
      view: "Einfach: nur die wichtigsten Einstellungen und alles schon Geänderte. Experte: alle Seiten und Felder. Gemerkt in diesem Browser.",
      fhem: "Attribute dieses Rollladens aus FHEM ASC einlesen",
      fhem_read: "Eingefügte FHEM-Liste einlesen",
      fhem_take: "Angehakte Werte übernehmen (gespeichert erst mit Speichern)",
      fhem_back: "Zurück ohne Übernehmen",
      fhem_goto: "Zur Seite dieses Werts",
      fhem_report_hide: "Bericht ausblenden",
      section: "Einstellungen dieser Seite zeigen",
      edit_profile: "Einstellungen dieses Profils ändern",
      drop: "Diese Entität entfernen",
      dismiss: "Meldung schließen",
    }
  },
};

const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]
  );

const fmt = (text, values) => text.replace(/\{(\w+)\}/g, (_m, k) => values[k] ?? "");

// "1 cover" / "3 covers"
const count = (t, n) => (n === 1 ? t.cover1 : fmt(t.coverN, { n }));

const same = (a, b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);

const MIXED = Symbol("mixed");
// Easy or expert view of the edit form (per browser, else the global setting)
const VIEW_KEY = "autoshutterscontrol-view";
const empty = (v) => v === undefined || v === null || v === "" || (Array.isArray(v) && !v.length);
// Stored times have seconds, the defaults not
const norm = (v) => (typeof v === "string" && /^\d\d:\d\d:\d\d$/.test(v) ? v.slice(0, 5) : v);

class AscEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = null;
    this._tr = {};
    this._selected = new Set();
    this._view = "list";
    this._message = null;
    this.shadowRoot.addEventListener("click", (ev) => this._click(ev));
    this.shadowRoot.addEventListener("change", (ev) => this._change(ev));
    this.shadowRoot.addEventListener("input", (ev) => this._input(ev));
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      if (this._pendingLevel) {
        const [level, id] = this._pendingLevel;
        this._pendingLevel = null;
        this.openLevel(level, id);
      } else this.reload();
    }
  }

  get _lang() {
    return (this._hass?.locale?.language || this._hass?.language || "en").slice(0, 2);
  }

  get _t() {
    return TEXTS[this._lang] || TEXTS.en;
  }

  async reload(tries = 6) {
    if (!this._hass) return;
    try {
      if (!Object.keys(this._tr).length) await this._loadTexts();
      this._data = await this._hass.callWS({ type: `${DOMAIN}/editor/data` });
      if (this._edit?.level) {
        const lv = this._edit.level;
        this._edit.level = await this._hass.callWS({
          type: `${DOMAIN}/editor/level_data`,
          level: lv.level,
          ...(lv.id ? { profile_id: lv.id } : {}),
        });
      }
      this._error = null;
    } catch (err) {
      // While the entry reloads after adding or removing covers
      if (tries > 0) {
        window.setTimeout(() => this.reload(tries - 1), 1500);
        return;
      }
      this._busy = null;
      this._error = err?.message || String(err);
    }
    this._busy = null;
    const known = new Set((this._data?.covers || []).map((c) => c.subentry_id));
    this._selected = new Set([...this._selected].filter((id) => known.has(id)));
    if (this._openTarget && this._data) {
      this._openPending();
      return;
    }
    this._render();
  }

  // Open the edit view of one cover (by cover entity or subentry id)
  openCover(target) {
    this._openTarget = target;
    if (this._data) this._openPending();
  }

  _openPending() {
    const target = this._openTarget;
    this._openTarget = null;
    const cover = this._data.covers.find((c) => c.subentry_id === target || c.cover_entity === target);
    if (cover) this._startEdit([cover.subentry_id]);
    else this._render();
  }

  async _loadTexts() {
    const language = this._hass.locale?.language || this._hass.language || "en";
    for (const category of ["config_subentries", "options", "selector"]) {
      try {
        const res = await this._hass.callWS({
          type: "frontend/get_translations",
          language,
          category,
          integration: [DOMAIN],
        });
        Object.assign(this._tr, res.resources || {});
      } catch (_err) {
        // Labels fall back to the keys
      }
    }
  }

  // --- texts of the integration -------------------------------------------

  _section(sec) {
    return (
      this._tr[`${P}config_subentries.cover.step.${sec}.title`] ||
      this._tr[`${P}options.step.init.menu_options.${sec}`] ||
      sec
    );
  }

  _label(field) {
    return (
      this._tr[`${P}config_subentries.cover.step.${field.texts || field.section}.data.${field.key}`] ||
      this._tr[`${P}options.step.${field.texts || field.section}.data.${field.key}`] ||
      field.key
    );
  }

  _help(field) {
    const text =
      this._tr[`${P}config_subentries.cover.step.${field.texts || field.section}.data_description.${field.key}`] ||
      this._tr[`${P}options.step.${field.texts || field.section}.data_description.${field.key}`] ||
      "";
    return text
      .split("\n")
      .filter((line) => !line.trim().startsWith("↳"))
      .join(" ")
      .replace(/\{[^}]*\}/g, "")
      .trim();
  }

  _option(key, value) {
    return this._tr[`${P}selector.${key}.options.${value}`] || value;
  }

  _show(field, value) {
    const t = this._t;
    if (value === null || value === undefined) return "–";
    switch (field.kind) {
      case "bool":
        return value ? t.on : t.off;
      case "time":
        return String(value).slice(0, 5);
      case "select":
        return this._option(field.key, value);
      case "multi":
        return value.length ? value.map((v) => this._option(field.key, v)).join(", ") : "–";
      case "entities":
        return value.length ? value.join(", ") : "–";
      default:
        return field.unit ? `${value} ${field.unit}` : String(value);
    }
  }

  // --- data helpers --------------------------------------------------------

  _cover(id) {
    return this._data.covers.find((c) => c.subentry_id === id);
  }

  // Fields of what is edited: a cover (default), the global settings or a profile
  get _fields() {
    return this._edit?.level?.fields || this._data.fields;
  }

  get _sections() {
    return this._edit?.level?.sections || this._data.sections;
  }

  _field(key) {
    return this._fields.find((f) => f.key === key);
  }

  get _easy() {
    let stored = null;
    try {
      stored = localStorage.getItem(VIEW_KEY);
    } catch (_err) {
      stored = null;
    }
    return (stored || this._data?.view || "easy") === "easy";
  }

  // Field in the form: in the easy view only the basic ones and those with an own value
  _shown(field) {
    if (!this._easy || field.basic || field.key in this._edit.changes) return true;
    const global = this._edit.level?.level === "global";
    return this._editCovers().some((c) => {
      const v = c.settings[field.key];
      return !empty(v) && !(global && same(norm(v), field.default));
    });
  }

  _editCovers() {
    if (this._edit.level) return [this._edit.level];
    return this._edit.ids.map((id) => this._cover(id)).filter(Boolean);
  }

  // Open the global settings or a profile in the edit form
  async openLevel(level, profileId = null) {
    if (!this._hass) {
      this._pendingLevel = [level, profileId];
      return;
    }
    try {
      if (!Object.keys(this._tr).length) await this._loadTexts();
      if (!this._data) this._data = await this._hass.callWS({ type: `${DOMAIN}/editor/data` });
      const data = await this._hass.callWS({
        type: `${DOMAIN}/editor/level_data`,
        level,
        ...(profileId ? { profile_id: profileId } : {}),
      });
      this._edit = { ids: [], changes: {}, section: data.sections[0], level: data };
      this._view = "edit";
      this._error = null;
    } catch (err) {
      this._message = { ok: false, text: `${this._t.error}: ${err?.message || err}` };
    }
    this._render();
  }

  // Back to the list (when the page switches tabs during an edit of the global settings)
  resetView() {
    if (this._edit?.level?.level !== "global") return;
    this._edit = null;
    this._view = "list";
    this._render();
  }

  _leaveEdit() {
    const global = this._edit?.level?.level === "global";
    this._fhemReport = null;
    this._edit = null;
    this._view = "list";
    // Opened from the tab Global: back there
    if (global) this.dispatchEvent(new CustomEvent("asc-editor-done", { bubbles: true, composed: true }));
  }

  // Own value of the selected covers: the value, undefined (all inherit) or MIXED
  _own(key) {
    const values = this._editCovers().map((c) => c.settings[key]);
    return values.every((v) => same(v, values[0])) ? values[0] : MIXED;
  }

  _inherited(key) {
    const values = this._editCovers().map((c) => c.inherited[key]);
    return values.every((v) => same(v, values[0])) ? values[0] : MIXED;
  }

  // Value shown in the field: a change, the common own value, or MIXED
  _value(key) {
    if (key in this._edit.changes) return this._edit.changes[key];
    const own = this._own(key);
    return own === undefined ? null : own;
  }

  _newCovers() {
    const taken = new Set(this._data.covers.map((c) => c.cover_entity));
    return Object.keys(this._hass.states)
      .filter((id) => id.startsWith("cover."))
      .filter((id) => !taken.has(id) && this._hass.entities?.[id]?.platform !== DOMAIN)
      .sort((a, b) => this._name(a).localeCompare(this._name(b)));
  }

  _name(entityId) {
    return this._hass.states[entityId]?.attributes?.friendly_name || entityId;
  }

  _profileName(id) {
    return this._data.profiles.find((p) => p.id === id)?.title || this._t.no_profile;
  }

  // --- events --------------------------------------------------------------

  _click(ev) {
    const el = ev.target.closest("[data-act]");
    if (!el) return;
    const act = el.dataset.act;
    const id = el.dataset.id;
    const t = this._t;
    this._message = act === "dismiss" ? null : this._message;
    switch (act) {
      case "edit":
        this._startEdit(id ? [id] : [...this._selected]);
        break;
      case "add":
        this._view = "add";
        this._pick = new Set();
        this._filter = "";
        this._addProfile = null;
        this._addPreset = null;
        this._render();
        break;
      case "duplicate":
        this._view = "duplicate";
        this._source = id;
        this._pick = new Set();
        this._filter = "";
        this._render();
        break;
      case "remove":
        this._removeIds = id ? [id] : [...this._selected];
        this._render();
        break;
      case "remove_yes":
        this._run({ type: `${DOMAIN}/editor/delete`, subentry_ids: this._removeIds }, (res) =>
          fmt(t.removed, { covers: count(t, res.removed) })
        );
        this._removeIds = null;
        break;
      case "remove_no":
        this._removeIds = null;
        this._render();
        break;
      case "back":
        if (this._view === "edit" && this._edit?.level) this._leaveEdit();
        else this._view = "list";
        this._render();
        break;
      case "edit_profile":
        this.openLevel("profile", id);
        break;
      case "section":
        this._edit.section = el.dataset.section;
        this._render();
        break;
      case "view":
        try {
          localStorage.setItem(VIEW_KEY, this._easy ? "expert" : "easy");
        } catch (_err) {
          // private mode: stays as it is
        }
        this._render();
        break;
      case "inherit":
        this._edit.changes[el.dataset.key] = null;
        this._renderField(el.dataset.key);
        break;
      case "undo":
        delete this._edit.changes[el.dataset.key];
        this._renderField(el.dataset.key);
        break;
      case "drop": {
        const key = el.dataset.key;
        const list = [...(this._value(key) === MIXED ? [] : this._value(key) || [])];
        list.splice(Number(el.dataset.index), 1);
        this._edit.changes[key] = list;
        this._renderField(key);
        break;
      }
      case "save":
        this._save();
        break;
      case "add_yes":
        this._run(
          {
            type: `${DOMAIN}/editor/add`,
            cover_entities: [...this._pick],
            ...(this._addProfile ? { profile: this._addProfile } : {}),
            ...(this._addPreset ? { preset: this._addPreset } : {}),
          },
          (res) => fmt(t.added, { covers: count(t, res.subentry_ids.length) })
        );
        break;
      case "dup_yes":
        this._run(
          { type: `${DOMAIN}/editor/duplicate`, subentry_id: this._source, cover_entities: [...this._pick] },
          (res) => fmt(t.added, { covers: count(t, res.subentry_ids.length) })
        );
        break;
      case "dismiss":
        this._render();
        break;
      case "preset": {
        const values = this._data.presets?.[el.dataset.preset] || {};
        Object.assign(this._edit.changes, values);
        this._message = { ok: true, text: t.preset_loaded };
        this._render();
        break;
      }
      case "fhem":
        this._fhem = { text: "", info: null, entities: {} };
        this._view = "fhem";
        this._render();
        break;
      case "fhem_report_hide":
        this._fhemReport = null;
        this._render();
        break;
      case "fhem_goto":
        this._edit.section = el.dataset.section;
        this._render();
        break;
      case "fhem_read":
        this._fhemRead();
        break;
      case "fhem_take":
        this._fhemTake();
        break;
      case "fhem_back":
        this._view = "edit";
        this._render();
        break;
      default:
        break;
    }
  }

  _change(ev) {
    const el = ev.target;
    if (el.dataset.select !== undefined) {
      const id = el.dataset.select;
      if (id === "__all") {
        this._selected = el.checked ? new Set(this._data.covers.map((c) => c.subentry_id)) : new Set();
      } else if (el.checked) this._selected.add(id);
      else this._selected.delete(id);
      this._render();
      return;
    }
    if (el.dataset.pick !== undefined) {
      if (el.checked) this._pick.add(el.dataset.pick);
      else this._pick.delete(el.dataset.pick);
      this._updateButtons();
      return;
    }
    if (el.id === "fhem_shutter") {
      this._fhemRead(el.value);
      return;
    }
    if (el.dataset.fhemDev !== undefined) {
      this._fhem.entities[el.dataset.fhemDev] = el.value.trim() || null;
      if (this._fhem.info?.shutter) this._fhemPreview();
      return;
    }
    if (el.id === "add_profile") {
      this._addProfile = el.value || null;
      return;
    }
    if (el.id === "add_preset") {
      this._addPreset = el.value || null;
      return;
    }
    if (el.id === "edit_profile") {
      if (el.value === "__keep") delete this._edit.profile;
      else this._edit.profile = el.value === "__none" ? null : el.value;
      this._updateButtons();
      return;
    }
    if (el.id === "edit_title") {
      this._edit.title = el.value;
      this._updateButtons();
      return;
    }
    const key = el.dataset.key;
    if (!key) return;
    const field = this._field(key);
    const changes = this._edit.changes;
    switch (field.kind) {
      case "bool":
      case "select":
        if (el.value === "__keep") delete changes[key];
        else if (el.value === "__inherit") changes[key] = null;
        else changes[key] = field.kind === "bool" ? el.value === "true" : el.value;
        break;
      case "int":
      case "float":
        changes[key] = el.value === "" ? null : Number(el.value);
        break;
      case "multi": {
        const boxes = this.shadowRoot.querySelectorAll(`input[data-key="${key}"]`);
        changes[key] = [...boxes].filter((b) => b.checked).map((b) => b.value);
        break;
      }
      case "entities": {
        const value = el.value.trim();
        if (!value) return;
        const current = this._value(key);
        const list = current === MIXED || !current ? [] : [...current];
        if (!list.includes(value)) list.push(value);
        changes[key] = list;
        break;
      }
      default:
        changes[key] = el.value.trim() === "" ? null : el.value.trim();
    }
    this._renderField(key);
  }

  _input(ev) {
    if (ev.target.id === "fhem_text") {
      this._fhem.text = ev.target.value;
      return;
    }
    if (ev.target.id === "filter") {
      this._filter = ev.target.value.toLowerCase();
      this.shadowRoot.querySelectorAll("[data-row]").forEach((row) => {
        row.hidden = this._filter && !row.dataset.row.includes(this._filter);
      });
    }
  }

  async _run(msg, done) {
    // The answer comes once the new covers run (or the removed ones are gone)
    this._setBusy(this._t.busy_reload);
    try {
      const res = await this._hass.callWS(msg);
      this._message = { ok: true, text: done(res) };
      this._view = "list";
    } catch (err) {
      this._message = { ok: false, text: `${this._t.error}: ${err?.message || err}` };
      this._busy = null;
    }
    this._render();
    this.reload();
  }

  _setBusy(text) {
    this._busy = text;
    this._render();
  }

  // --- import from FHEM (one cover) ------------------------------------------

  async _fhemRead(shutter) {
    const f = this._fhem;
    if (!f.text.trim()) return;
    this._setBusy(this._t.busy_fhem);
    try {
      f.info = await this._hass.callWS({
        type: `${DOMAIN}/editor/fhem_read`,
        subentry_id: this._edit.ids[0],
        text: f.text,
        ...(shutter ? { shutter } : {}),
      });
      f.entities = Object.fromEntries(f.info.references.map((r) => [r.device, r.suggestion]));
      this._message = f.info.shutter ? null : { ok: false, text: this._t.fhem_none };
      f.preview = null;
      if (f.info.shutter) await this._fhemPreview(false);
    } catch (err) {
      this._message = { ok: false, text: `${this._t.error}: ${err?.message || err}` };
    }
    this._busy = null;
    this._render();
  }

  // Values of the FHEM shutter for this cover with the chosen entities (nothing changes yet)
  async _fhemPreview(render = true) {
    const f = this._fhem;
    try {
      const res = await this._hass.callWS({
        type: `${DOMAIN}/editor/fhem_values`,
        subentry_id: this._edit.ids[0],
        text: f.text,
        shutter: f.info.shutter,
        entities: f.entities,
      });
      f.preview = { res, rows: this._fhemRows(res) };
    } catch (err) {
      f.preview = null;
      this._message = { ok: false, text: `${this._t.error}: ${err?.message || err}` };
    }
    if (render) this._render();
  }

  // Every value from FHEM in the order of the pages, with what happens to it
  _fhemRows(res) {
    const status = {};
    for (const [key, value] of Object.entries(res.values)) status[key] = same(this._own(key), value) ? "same" : "new";
    for (const key of res.inherit) status[key] = this._own(key) !== undefined ? "inherit_own" : "inherit";
    const all = res.all || res.values;
    return this._fields
      .filter((fl) => fl.key in all)
      .map((fl) => ({ key: fl.key, section: fl.section, value: all[fl.key], status: status[fl.key] || "same" }));
  }

  _fhemTable(rows, future) {
    const t = this._t;
    const word = (st) => (future && t[`fhem_will_${st}`]) || t[`fhem_${st}`] || st;
    const body = rows
      .map((row) => {
        const field = this._field(row.key);
        return `<tr class="${row.status}">
          <td>${future ? esc(this._section(row.section)) : `<a class="link" data-act="fhem_goto" data-section="${esc(row.section)}">${esc(this._section(row.section))}</a>`}</td>
          <td>${esc(this._label(field))}</td>
          <td>${esc(this._show(field, row.value))}</td>
          <td>${esc(word(row.status))}</td></tr>`;
      })
      .join("");
    return `<div class="scroll"><table><thead><tr><th>${t.fhem_page}</th><th>${t.fhem_setting}</th>
        <th>${t.fhem_value}</th><th>${t.fhem_status}</th></tr></thead><tbody>${body}</tbody></table></div>`;
  }

  async _fhemTake() {
    const t = this._t;
    const f = this._fhem;
    // The entities may have changed since the preview: read the values again
    await this._fhemPreview(false);
    if (!f.preview) {
      this._render();
      return;
    }
    const res = f.preview.res;
    const changes = this._edit.changes;
    let n = 0;
    for (const [key, value] of Object.entries(res.values)) {
      if (!same(this._own(key), value)) {
        changes[key] = value;
        n += 1;
      }
    }
    // FHEM has the inherited value: an own value of the cover goes
    for (const key of res.inherit) {
      if (this._own(key) !== undefined) {
        changes[key] = null;
        n += 1;
      }
    }
    // Report of every value from FHEM above the form
    this._fhemReport = { cover: this._edit.ids[0], rows: f.preview.rows };
    const notes = [n === 1 ? t.fhem_entered1 : n ? fmt(t.fhem_entered, { n }) : t.fhem_nothing];
    if (res.unmapped.length) notes.push(fmt(t.fhem_unmapped, { list: res.unmapped.join(", ") }));
    if (res.tilted_lost) notes.push(t.fhem_tilted_lost);
    if (f.info.not_transferred.length) notes.push(fmt(t.fhem_not, { list: f.info.not_transferred.join(", ") }));
    this._message = { ok: true, text: notes.join(" ") };
    // Show the first section with a value from FHEM
    const first = this._data.fields.find((fl) => fl.key in changes);
    if (first) this._edit.section = first.section;
    this._view = "edit";
    this._render();
  }

  _fhemReportHtml(cover) {
    // Every value taken from FHEM, also those that stay inherited
    const r = this._fhemReport;
    if (!r || !cover || cover.subentry_id !== r.cover || !r.rows.length) return "";
    const t = this._t;
    return `<details class="report" open><summary>${esc(fmt(t.fhem_report, { n: r.rows.length }))}
        <button class="link" data-act="fhem_report_hide">${t.fhem_hide}</button></summary>
      ${this._fhemTable(r.rows, false)}</details>`;
  }

  _fhemHtml() {
    const t = this._t;
    const f = this._fhem;
    const cover = this._cover(this._edit.ids[0]);
    const info = f.info;
    let found = "";
    if (info?.shutter) {
      const shutters =
        info.shutters.length > 1
          ? `<div class="field"><div class="label">${t.fhem_shutter}</div><div class="input">
              <select id="fhem_shutter">${info.shutters
                .map((s) => `<option value="${esc(s)}" ${s === info.shutter ? "selected" : ""}>${esc(s)}</option>`)
                .join("")}</select></div><div></div></div>`
          : `<p class="dim">${t.fhem_shutter}: ${esc(info.shutter)}</p>`;
      const devices = info.references
        .map((r) => {
          const used = r.keys.map((k) => (this._field(k) ? this._label(this._field(k)) : k)).join(", ");
          const list = `fdl_${r.device.replace(/[^\w-]/g, "_")}`;
          return `<div class="field"><div class="label">${esc(r.device)}</div>
            <div class="input"><input type="text" data-fhem-dev="${esc(r.device)}" list="${list}"
              value="${esc(f.entities[r.device] || "")}">${this._datalist({ key: list, domains: r.domains }, list)}</div>
            <div></div><div class="help">${t.fhem_used}: ${esc(used)}</div></div>`;
        })
        .join("");
      const p = f.preview;
      const notes = p
        ? [
            p.res.unmapped.length ? fmt(t.fhem_unmapped, { list: p.res.unmapped.join(", ") }) : "",
            p.res.tilted_lost ? t.fhem_tilted_lost : "",
            info.not_transferred.length ? fmt(t.fhem_not, { list: info.not_transferred.join(", ") }) : "",
          ].filter(Boolean)
        : [];
      const preview = p
        ? `<div class="report preview"><h3>${esc(fmt(t.fhem_preview, { n: p.rows.length }))}</h3>
            ${p.rows.length ? this._fhemTable(p.rows, true) : `<p class="dim">${t.fhem_no_values}</p>`}
            ${notes.length ? `<p class="dim">${esc(notes.join(" "))}</p>` : ""}
            <p class="dim">${t.fhem_preview_hint}</p></div>`
        : "";
      found = `${shutters}
        ${devices ? `<h3>${t.fhem_devices}</h3><div class="fields">${devices}</div>` : ""}
        ${preview}
        <div class="bar"><button class="primary" data-act="fhem_take">${t.fhem_take}</button></div>`;
    }
    return `
      <div class="card">
        <div class="bar"><button data-act="fhem_back">← ${t.back}</button>
          <h2>${esc(fmt(t.fhem_title, { name: cover?.title || "" }))}</h2></div>
        <p class="hint">${esc(t.fhem_hint)}</p>
        <textarea id="fhem_text" rows="10" spellcheck="false">${esc(f.text)}</textarea>
        <div class="bar"><button data-act="fhem_read">${t.fhem_read}</button>
          <button data-act="fhem_back">${t.cancel}</button></div>
        ${found}
      </div>`;
  }

  get _inheritLabel() {
    return this._edit?.level?.level === "global" ? this._t.to_default : this._t.inherit;
  }

  _profilesHtml() {
    const t = this._t;
    const admin = this._data.admin;
    const rows = this._data.profiles
      .map(
        (p) => `<tr><td><a class="link" data-act="edit_profile" data-id="${esc(p.id)}">${esc(p.title)}</a></td>
          <td>${p.covers ?? "–"}</td><td>${p.own || "–"}</td>
          <td class="row-actions"><button data-act="edit_profile" data-id="${esc(p.id)}">${t.edit}</button></td></tr>`
      )
      .join("");
    return `<div class="card">
        <h2>${t.profiles}</h2>
        ${
          this._data.profiles.length
            ? `<div class="scroll"><table><thead><tr><th>${t.name}</th><th>${t.profile_covers}</th><th>${t.own}</th><th></th></tr></thead>
              <tbody>${rows}</tbody></table></div>`
            : `<p class="dim">${t.no_profiles}</p>`
        }
        ${admin ? "" : `<p class="dim">${t.admin_only}</p>`}
      </div>`;
  }

  _startEdit(ids) {
    if (!ids.length) return;
    this._edit = { ids, changes: {}, section: this._data.sections[0] };
    this._view = "edit";
    this._render();
  }

  _changeCount() {
    const e = this._edit;
    let n = Object.keys(e.changes).length;
    if ("profile" in e) n += 1;
    const title = e.level ? e.level.title : e.ids.length === 1 ? this._cover(e.ids[0])?.title : undefined;
    if (e.title !== undefined && title !== undefined && title !== null && e.title !== title) n += 1;
    return n;
  }

  async _save() {
    const t = this._t;
    const e = this._edit;
    const msg = e.level
      ? {
          type: `${DOMAIN}/editor/level_update`,
          level: e.level.level,
          ...(e.level.id ? { profile_id: e.level.id } : {}),
          set: {},
          clear: [],
        }
      : { type: `${DOMAIN}/editor/update`, subentry_ids: e.ids, set: {}, clear: [] };
    for (const [key, value] of Object.entries(e.changes)) {
      if (value === null) msg.clear.push(key);
      else msg.set[key] = value;
    }
    if ("profile" in e && !e.level) msg.profile = e.profile;
    if (e.title !== undefined && (e.ids.length === 1 || e.level?.id) && e.title.trim()) msg.title = e.title.trim();
    if (!this._changeCount()) {
      this._message = { ok: true, text: t.nothing };
      if (e.level) this._leaveEdit();
      else this._view = "list";
      this._render();
      return;
    }
    this._saving = true;
    this._setBusy(t.busy_save);
    try {
      await this._hass.callWS(msg);
      if (e.level) {
        // The tab Global shows the new values itself
        this._message = e.level.level === "global" ? null : { ok: true, text: t.saved_level };
        this._leaveEdit();
      } else {
        this._message = { ok: true, text: fmt(t.saved, { covers: count(t, e.ids.length) }) };
        this._view = "list";
      }
    } catch (err) {
      this._message = { ok: false, text: `${t.error}: ${err?.message || err}` };
      this._busy = null;
    }
    this._saving = false;
    this._render();
    window.setTimeout(() => this.reload(), 600);
  }

  _updateButtons() {
    const t = this._t;
    const save = this.shadowRoot.querySelector('[data-act="save"]');
    if (save) {
      const n = this._changeCount();
      save.textContent = this._saving ? t.saving : `${t.save}${n ? ` (${n === 1 ? t.change1 : fmt(t.changes, { n })})` : ""}`;
      save.disabled = this._saving || !this._data.admin;
    }
    for (const act of ["add_yes", "dup_yes"]) {
      const button = this.shadowRoot.querySelector(`[data-act="${act}"]`);
      if (button) button.disabled = !this._pick.size || !this._data.admin;
    }
  }

  // --- rendering -----------------------------------------------------------

  _fieldHtml(field) {
    const t = this._t;
    const key = field.key;
    const value = this._value(key);
    const changed = key in this._edit.changes;
    const mixed = value === MIXED;
    const inh = this._inherited(key);
    const inhSource =
      inh === MIXED ? "" : t.from[inh[1]] || (this._field(inh[1]) ? this._label(this._field(inh[1])) : inh[1]);
    const inhText = inh === MIXED ? t.mixed : `${this._show(field, inh[0])} (${inhSource})`;
    const isSet = !mixed && value !== null && value !== undefined;
    const ro = this._data.admin ? "" : "disabled";
    let input;
    // The inherited value is marked in its own entry ("on (default)"), no extra entry;
    // only with different inherited values (several covers) a separate entry remains
    const selectOptions = (options, current) => {
      const out = [];
      const empty = current === null || current === undefined;
      const inhValue = inh === MIXED || !Array.isArray(inh) ? undefined : String(inh[0]);
      const merged = inhValue !== undefined && options.some(([v]) => v === inhValue);
      if (mixed && !changed) out.push(`<option value="__keep" selected>${t.mixed}</option>`);
      if (!merged) {
        out.push(
          `<option value="__inherit" ${!mixed && empty ? "selected" : ""}>${this._inheritLabel} (${esc(inhText)})</option>`
        );
      }
      for (const [v, label] of options) {
        if (merged && v === inhValue) {
          const selected = !mixed && (empty || same(current, v));
          out.push(`<option value="__inherit" ${selected ? "selected" : ""}>${esc(label)} (${esc(inhSource)})</option>`);
        } else {
          out.push(`<option value="${esc(v)}" ${!mixed && same(current, v) ? "selected" : ""}>${esc(label)}</option>`);
        }
      }
      return `<select data-key="${key}" ${ro}>${out.join("")}</select>`;
    };
    const placeholder = "";
    const inherited = mixed
      ? `<span class="unit">${t.mixed}</span>`
      : isSet
        ? ""
        : `<span class="unit">↳ ${esc(inhText)}</span>`;
    switch (field.kind) {
      case "bool":
        input = selectOptions(
          [
            [true, t.on],
            [false, t.off],
          ].map(([v, l]) => [String(v), l]),
          isSet ? String(value) : value
        );
        break;
      case "select":
        input = selectOptions(
          field.options.map((o) => [o, this._option(key, o)]),
          value
        );
        break;
      case "int":
      case "float":
        input = `<input type="number" data-key="${key}" ${ro}
          ${field.min !== null ? `min="${field.min}"` : ""} ${field.max !== null ? `max="${field.max}"` : ""}
          step="${field.kind === "int" ? Math.max(1, field.step || 1) : field.step || "any"}"
          value="${isSet ? esc(value) : ""}" placeholder="${esc(placeholder)}">
          ${field.unit ? `<span class="unit">${esc(field.unit)}</span>` : ""}${inherited}`;
        break;
      case "time":
        input = `<input type="time" data-key="${key}" ${ro} value="${isSet ? esc(String(value).slice(0, 5)) : ""}">
          ${inherited}`;
        break;
      case "multi": {
        const list = isSet ? value : [];
        input = `<div class="boxes">${field.options
          .map(
            (o) => `<label><input type="checkbox" data-key="${key}" value="${esc(o)}" ${ro}
              ${list.includes(o) ? "checked" : ""}> ${esc(this._option(key, o))}</label>`
          )
          .join("")}</div>${inherited}`;
        break;
      }
      case "entity":
        input = `<input type="text" data-key="${key}" list="dl_${key}" ${ro}
          value="${isSet ? esc(value) : ""}" placeholder="${esc(placeholder)}">${inherited}${this._datalist(field)}`;
        break;
      case "entities": {
        const list = isSet ? value : [];
        input = `<div class="chips">${list
          .map(
            (e, i) => `<span class="chip">${esc(this._name(e))}
              <button data-act="drop" data-key="${key}" data-index="${i}" ${ro} title="${esc(e)}">×</button></span>`
          )
          .join("")}</div>
          <input type="text" data-key="${key}" list="dl_${key}" ${ro} value=""
            placeholder="${esc(list.length ? "+" : placeholder)}">${inherited}${this._datalist(field)}`;
        break;
      }
      default:
        input = `<input type="text" data-key="${key}" ${ro} value="${isSet ? esc(value) : ""}"
          placeholder="${esc(placeholder)}">${inherited}`;
    }
    const help = this._help(field);
    const actions = [];
    if (changed) actions.push(`<button class="link" data-act="undo" data-key="${key}">${t.undo}</button>`);
    if (this._data.admin && (isSet || mixed) && !(changed && value === null)) {
      actions.push(`<button class="link" data-act="inherit" data-key="${key}">${this._inheritLabel}</button>`);
    }
    return `
      <div class="field ${changed ? "changed" : ""}" data-field="${key}">
        <div class="label" title="${esc(help)}">${esc(this._label(field))}</div>
        <div class="input">${input}</div>
        <div class="actions">${actions.join("")}</div>
        ${help ? `<div class="help">${esc(help)}</div>` : ""}
      </div>`;
  }

  _datalist(field, id = `dl_${field.key}`) {
    const domains = field.domains || [];
    const ids = Object.keys(this._hass.states)
      .filter((id) => !domains.length || domains.includes(id.split(".")[0]))
      .sort();
    return `<datalist id="${id}">${ids
      .map((id) => `<option value="${esc(id)}">${esc(this._name(id))}</option>`)
      .join("")}</datalist>`;
  }

  _renderField(key) {
    // Replacing the field can fire blur and change again: only once at a time
    if (this._busy) return;
    this._busy = true;
    try {
      const old = this.shadowRoot.querySelector(`[data-field="${key}"]`);
      if (old?.isConnected) {
        const template = document.createElement("template");
        template.innerHTML = this._fieldHtml(this._field(key));
        this._tips(template.content);
        old.replaceWith(template.content);
      }
    } finally {
      this._busy = false;
    }
    this._updateButtons();
  }

  _listHtml() {
    const t = this._t;
    const covers = this._data.covers;
    const admin = this._data.admin;
    const n = this._selected.size;
    const rows = covers
      .map((c) => {
        const own = Object.keys(c.settings).length;
        return `<tr>
          <td><input type="checkbox" data-select="${c.subentry_id}" ${this._selected.has(c.subentry_id) ? "checked" : ""}></td>
          <td><a class="link" data-act="edit" data-id="${c.subentry_id}">${esc(c.title)}</a></td>
          <td class="dim">${esc(c.cover_entity)}</td>
          <td>${esc(this._profileName(c.profile))}</td>
          <td>${own || "–"}</td>
          <td class="row-actions">
            <button data-act="edit" data-id="${c.subentry_id}">${t.edit}</button>
            <button data-act="duplicate" data-id="${c.subentry_id}" ${admin ? "" : "disabled"}>${t.duplicate}</button>
            <button data-act="remove" data-id="${c.subentry_id}" ${admin ? "" : "disabled"}>${t.remove}</button>
          </td>
        </tr>`;
      })
      .join("");
    const all = covers.length && n === covers.length ? "checked" : "";
    let confirm = "";
    if (this._removeIds) {
      confirm = `<div class="confirm">${esc(fmt(t.confirm_remove, { covers: count(t, this._removeIds.length) }))}
        <div class="bar"><button class="warn" data-act="remove_yes">${t.remove}</button>
        <button data-act="remove_no">${t.cancel}</button></div></div>`;
    }
    return `
      <div class="card">
        <div class="bar">
          <button class="primary" data-act="add" ${admin ? "" : "disabled"}>+ ${t.add}</button>
          <button data-act="edit" ${n ? "" : "disabled"}>${t.edit_selected}${n ? ` (${n})` : ""}</button>
          <button data-act="remove" ${n && admin ? "" : "disabled"}>${t.delete_selected}</button>
        </div>
        ${admin ? "" : `<p class="dim">${t.admin_only}</p>`}
        ${confirm}
        ${
          covers.length
            ? `<div class="scroll"><table>
          <thead><tr><th><input type="checkbox" data-select="__all" ${all}></th><th>${t.name}</th>
          <th>${t.entity}</th><th>${t.profile}</th><th>${t.own}</th><th></th></tr></thead>
          <tbody>${rows}</tbody></table></div>`
            : `<p class="dim">${t.empty}</p>`
        }
      </div>`;
  }

  _editHtml() {
    const t = this._t;
    const e = this._edit;
    const covers = this._editCovers();
    const level = e.level;
    const single = covers.length === 1 && !level;
    const head = level
      ? level.level === "global"
        ? esc(t.editing_global)
        : esc(fmt(t.editing_profile, { name: e.title ?? level.title }))
      : single
        ? `${t.editing}: ${esc(covers[0].title)}`
        : esc(fmt(t.editing_n, { covers: count(t, covers.length) }));
    const profiles = this._data.profiles;
    const ownProfile = covers.every((c) => c.profile === covers[0].profile) ? covers[0].profile : MIXED;
    const current = "profile" in e ? e.profile : ownProfile;
    const ro = this._data.admin ? "" : "disabled";
    const profileSelect = `<select id="edit_profile" ${ro}>
      ${!("profile" in e) && ownProfile === MIXED ? `<option value="__keep" selected>${t.mixed}</option>` : ""}
      <option value="__none" ${current === null || current === undefined ? "selected" : ""}>${t.no_profile}</option>
      ${profiles.map((p) => `<option value="${esc(p.id)}" ${current === p.id ? "selected" : ""}>${esc(p.title)}</option>`).join("")}
    </select>`;
    // Slats only when one of the covers is (or becomes) a blind
    const type = "cover_type" in e.changes ? e.changes.cover_type : null;
    const blind =
      !!level || type === "blind" || (type === null && this._editCovers().some((c) => c.settings.cover_type === "blind"));
    const easy = this._easy;
    const sections = this._sections
      .filter((sec) => sec !== "tilt" || blind)
      .filter((sec) => !easy || this._fields.some((f) => f.section === sec && this._shown(f)));
    if (sections.length && !sections.includes(e.section)) e.section = sections[0];
    const tabs = sections
      .map(
        (sec) =>
          `<button class="sec ${sec === e.section ? "active" : ""}" data-act="section" data-section="${sec}">${esc(this._section(sec))}${
            this._fields.some((f) => f.section === sec && f.key in e.changes) ? " •" : ""
          }</button>`
      )
      .join("");
    const page = this._fields.filter((f) => f.section === e.section);
    const fields = page.filter((f) => this._shown(f)).map((f) => this._fieldHtml(f));
    const more = page.length - fields.length;
    return `
      <div class="card">
        <div class="bar"><button data-act="back">← ${t.back}</button><h2>${head}</h2>
          ${!level && this._data.admin && this._data.presets?.shading_only ? `<button class="right" data-act="preset" data-preset="shading_only">${t.preset_shading_only}</button>` : ""}
          ${single && this._data.admin && !easy ? `<button class="right" data-act="fhem">${t.fhem}</button>` : ""}
          <button class="right" data-act="view">${easy ? t.view_to_expert : t.view_to_easy}</button></div>
        ${
          level
            ? `<p class="hint">${esc(level.level === "global" ? t.global_hint : t.profile_hint)}</p>`
            : single
              ? ""
              : `<p class="dim">${esc(covers.map((c) => c.title).join(", "))}</p><p class="hint">${t.bulk_hint}</p>`
        }
        ${single || level?.id ? `<div class="field"><div class="label">${t.name}</div><div class="input"><input type="text" id="edit_title" ${ro} value="${esc(e.title ?? covers[0].title)}"></div><div></div></div>` : ""}
        ${level ? "" : `<div class="field"><div class="label">${t.profile}</div><div class="input">${profileSelect}</div><div></div></div>`}
        ${this._fhemReportHtml(single ? covers[0] : null)}
        <div class="tabs">${tabs}</div>
        <div class="fields">${fields.join("")}</div>
        ${easy && more ? `<p class="dim">${esc(fmt(t.easy_more, { n: more }))}</p>` : ""}
        ${easy ? "" : `<p class="dim">${t.condition_hint}</p>`}
        <div class="bar sticky">
          <button class="primary" data-act="save" ${this._data.admin ? "" : "disabled"}>${t.save}</button>
          <button data-act="back">${t.cancel}</button>
        </div>
        ${this._data.admin ? "" : `<p class="dim">${t.admin_only}</p>`}
      </div>`;
  }

  _pickHtml(title, hint, button) {
    const t = this._t;
    const covers = this._newCovers();
    const rows = covers
      .map(
        (id) => `<label class="pick" data-row="${esc(`${id} ${this._name(id)}`.toLowerCase())}">
          <input type="checkbox" data-pick="${esc(id)}" ${this._pick.has(id) ? "checked" : ""}>
          ${esc(this._name(id))} <span class="dim">${esc(id)}</span></label>`
      )
      .join("");
    const profile =
      this._view === "add"
        ? `<div class="field"><div class="label">${t.profile}</div><div class="input"><select id="add_profile">
          <option value="">${t.no_profile}</option>
          ${this._data.profiles.map((p) => `<option value="${esc(p.id)}">${esc(p.title)}</option>`).join("")}
          </select></div><div></div></div>
          <div class="field"><div class="label">${t.preset}</div><div class="input"><select id="add_preset">
          <option value="">${t.preset_normal}</option>
          ${Object.keys(this._data.presets || {}).map((p) => `<option value="${esc(p)}" ${this._addPreset === p ? "selected" : ""}>${esc(t[`preset_${p}_name`] || p)}</option>`).join("")}
          </select></div><div class="actions"></div><div class="help">${esc(t.preset_desc)}</div></div>`
        : "";
    return `
      <div class="card">
        <div class="bar"><button data-act="back">← ${t.back}</button><h2>${esc(title)}</h2></div>
        <p class="hint">${esc(hint)}</p>
        ${profile}
        ${
          covers.length
            ? `<input type="search" id="filter" placeholder="${t.filter}" value="${esc(this._filter)}">
               <div class="picks">${rows}</div>`
            : `<p class="dim">${t.none_left}</p>`
        }
        <div class="bar"><button class="primary" data-act="${button}" disabled>${
          button === "add_yes" ? t.add_button : t.dup_button
        }</button><button data-act="back">${t.cancel}</button></div>
      </div>`;
  }

  _render() {
    const t = this._t;
    let body;
    if (this._error) body = `<div class="card"><p class="err">${t.error}: ${esc(this._error)}</p></div>`;
    else if (!this._data) body = `<div class="card"><p class="dim">${t.loading}</p></div>`;
    else if (this._view === "edit" && this._edit) body = this._editHtml();
    else if (this._view === "fhem" && this._edit) body = this._fhemHtml();
    else if (this._view === "add") body = this._pickHtml(t.add_title, t.add_hint, "add_yes");
    else if (this._view === "duplicate") {
      const source = this._cover(this._source);
      body = this._pickHtml(fmt(t.dup_title, { name: source?.title || "" }), t.dup_hint, "dup_yes");
    } else body = `${this._listHtml()}<div class="gap"></div>${this._profilesHtml()}`;
    const message = this._message
      ? `<div class="msg ${this._message.ok ? "ok" : "err"}" data-act="dismiss">${esc(this._message.text)}</div>`
      : "";
    // While something is saved or the integration reloads: block the page, show it works
    const busy = this._busy
      ? `<div class="busy" role="status" aria-live="polite"><div class="busybox"><div class="spinner"></div>
          <div>${esc(this._busy)}</div><div class="bar-anim"><div></div></div></div></div>`
      : "";
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; }
        .busy { position: fixed; inset: 0; z-index: 10; display: flex; align-items: center; justify-content: center;
          background: rgba(0, 0, 0, .25); cursor: progress; }
        .busybox { display: grid; justify-items: center; gap: 12px; max-width: min(420px, 90vw); padding: 20px 24px;
          border-radius: 12px; background: var(--card-background-color, #fff); color: var(--primary-text-color);
          box-shadow: 0 4px 16px rgba(0, 0, 0, .25); text-align: center; }
        .spinner { width: 36px; height: 36px; border-radius: 50%; border: 4px solid var(--divider-color);
          border-top-color: var(--primary-color); animation: asc-spin .8s linear infinite; }
        .bar-anim { width: 100%; height: 4px; border-radius: 2px; overflow: hidden; background: var(--divider-color); }
        .bar-anim div { width: 40%; height: 100%; background: var(--primary-color); animation: asc-bar 1.2s ease-in-out infinite; }
        @keyframes asc-spin { to { transform: rotate(360deg); } }
        @keyframes asc-bar { from { transform: translateX(-100%); } to { transform: translateX(250%); } }
        @media (prefers-reduced-motion: reduce) { .spinner, .bar-anim div { animation-duration: 3s; } }
        .card { background: var(--card-background-color, #fff); border-radius: var(--ha-card-border-radius, 12px);
          border: 1px solid var(--divider-color); padding: 16px; display: grid; gap: 12px; }
        h2 { margin: 0; font-size: 18px; font-weight: 500; }
        .gap { height: 16px; }
        h3 { margin: 4px 0 0; font-size: 15px; font-weight: 500; }
        .bar .right { margin-left: auto; }
        textarea { font: 13px/1.4 var(--code-font-family, monospace); width: 100%; box-sizing: border-box;
          background: var(--secondary-background-color, #f5f5f5); color: var(--primary-text-color);
          border: 1px solid var(--divider-color); border-radius: 6px; padding: 8px; resize: vertical; }
        .bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
        .sticky { position: sticky; bottom: 0; background: var(--card-background-color, #fff); padding: 8px 0; }
        button, select, input { font: inherit; font-size: 14px; color: var(--primary-text-color); }
        button { cursor: pointer; border-radius: 8px; padding: 6px 12px; border: 1px solid var(--divider-color);
          background: var(--card-background-color, #fff); }
        button:hover:not([disabled]) { border-color: var(--primary-color); }
        button[disabled] { opacity: .45; cursor: default; }
        button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
        button.warn { background: var(--error-color, #db4437); color: #fff; border-color: transparent; }
        button.link, a.link { border: 0; background: none; padding: 0 4px; color: var(--primary-color); cursor: pointer; }
        select, input[type=text], input[type=number], input[type=time], input[type=search] {
          background: var(--secondary-background-color, #f5f5f5); border: 1px solid var(--divider-color);
          border-radius: 6px; padding: 6px 8px; max-width: 100%; box-sizing: border-box; }
        input[type=text], input[type=search], select { min-width: 220px; }
        input[type=number] { width: 110px; }
        .scroll { overflow-x: auto; }
        table { border-collapse: collapse; width: 100%; font-size: 14px; }
        th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--divider-color); white-space: nowrap; }
        th { font-weight: 500; color: var(--secondary-text-color); }
        .row-actions button { padding: 2px 8px; font-size: 13px; }
        .dim, .unit, .help { color: var(--secondary-text-color); font-size: 13px; }
        .hint { margin: 0; font-size: 14px; }
        .tabs { display: flex; flex-wrap: wrap; gap: 4px; border-bottom: 1px solid var(--divider-color); padding-bottom: 8px; }
        .sec { font-size: 13px; padding: 4px 10px; border-radius: 14px; }
        .sec.active { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
        .fields { display: grid; gap: 4px; max-width: 1400px; }
        .field { display: grid; grid-template-columns: minmax(160px, 260px) 1fr auto; gap: 4px 12px;
          align-items: center; padding: 6px 4px; border-radius: 6px; }
        .field.changed { background: rgba(3, 169, 244, .1); }
        .field .help { grid-column: 2 / 4; }
        .label { font-size: 14px; }
        .input { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; min-width: 0; }
        .boxes { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 14px; }
        .chips { display: flex; flex-wrap: wrap; gap: 4px; }
        .chip { font-size: 13px; padding: 2px 4px 2px 10px; border-radius: 12px; border: 1px solid var(--divider-color); }
        .chip button { border: 0; padding: 0 6px; background: none; }
        .picks { display: grid; gap: 2px; max-height: 50vh; overflow: auto; }
        .pick { display: flex; gap: 8px; align-items: center; padding: 4px; font-size: 14px; }
        .confirm { padding: 10px; border-radius: 8px; background: rgba(219, 68, 55, .12); display: grid; gap: 8px; }
        .msg { padding: 10px 14px; border-radius: 8px; margin-bottom: 12px; cursor: pointer; }
        .report { border: 1px solid var(--divider-color); border-radius: 8px; padding: 8px 12px; margin: 8px 0 12px; }
        .report summary { cursor: pointer; font-weight: 500; }
        .report h3 { margin: 4px 0; font-size: 15px; font-weight: 500; }
        .report summary button { float: right; }
        .report table { margin-top: 6px; }
        .report td { white-space: normal; overflow-wrap: break-word; }
        .report summary::after { content: ""; display: block; clear: both; }
        /* Phones: one block per value instead of four columns */
        @media (max-width: 600px) {
          .report thead { display: none; }
          .report tr { display: grid; grid-template-columns: 1fr auto; gap: 0 8px; padding: 4px 0;
            border-bottom: 1px solid var(--divider-color); }
          .report td { display: block; border: 0; padding: 1px 4px; overflow-wrap: anywhere; }
          .report td:first-child { grid-column: 1 / 3; font-size: 12px; }
          .report td:nth-child(2) { grid-column: 1 / 3; }
        }
        .report tr.new td:last-child, .report tr.inherit_own td:last-child { color: var(--primary-color); font-weight: 500; }
        .report tr.same td:last-child, .report tr.inherit td:last-child { color: var(--secondary-text-color); }
        .msg.ok { background: rgba(67, 160, 71, .15); }
        .msg.err, .err { color: var(--error-color, #db4437); }
        .msg.err { background: rgba(219, 68, 55, .12); }
        @media (max-width: 700px) {
          .field { grid-template-columns: 1fr; }
          .field .help { grid-column: 1; }
          input[type=text], input[type=search], select { min-width: 0; width: 100%; }
        }
      </style>
      ${message}${body}${busy}`;
    this._tips(this.shadowRoot);
    this._updateButtons();
  }

  // Tooltips: every button and link by its action (unless it has its own)
  _tips(root) {
    const tips = this._t.tip || {};
    for (const el of root.querySelectorAll("[data-act]")) {
      if (!el.title && tips[el.dataset.act]) el.title = tips[el.dataset.act];
    }
  }
}

if (!customElements.get("asc-editor")) customElements.define("asc-editor", AscEditor);
