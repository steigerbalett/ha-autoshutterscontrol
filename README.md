# AutoShuttersControl for HA (ASC)

[![Marketplace / HACS Default](https://img.shields.io/badge/Marketplace%20%7C%20HACS-Default-41BDF5.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=steigerbalett&repository=ha-autoshutterscontrol&category=integration)
[![Home Assistant 2026.10+](https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Release](https://img.shields.io/github/v/release/steigerbalett/ha-autoshutterscontrol?include_prereleases&sort=semver)](https://github.com/steigerbalett/ha-autoshutterscontrol/releases)
[![Downloads](https://img.shields.io/github/downloads/steigerbalett/ha-autoshutterscontrol/total?label=downloads)](https://github.com/steigerbalett/ha-autoshutterscontrol/releases)
[![Downloads of the latest release](https://img.shields.io/github/downloads-pre/steigerbalett/ha-autoshutterscontrol/latest/total?label=downloads%20latest)](https://github.com/steigerbalett/ha-autoshutterscontrol/releases)
[![Tests](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/tests.yml/badge.svg)](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/tests.yml)
[![Validate](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/validate.yml/badge.svg)](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/validate.yml)
[![License GPL-2.0-or-later](https://img.shields.io/github/license/steigerbalett/ha-autoshutterscontrol)](LICENSE)

🇬🇧 [English](#english) · 🇩🇪 [Deutsch](#deutsch) · 🇫🇷 [Aide en français](docs/fr/aide.md)

## English

One integration for all covers in Home Assistant: open in the morning, close in the evening,
detect manual drives, and inherit every setting from global to profile to cover.
It rebuilds the functions of the FHEM module AutoShuttersControl (ASC) developed by CoolTux in Python and
replaces per-cover blueprint automations.

❓ [Help](docs/en/help.md) · 🚀 [Getting started](docs/en/getting-started.md) · 📖 [Setup guide](docs/en/setup.md) · [User guide](docs/en/usage.md) · [Documentation](docs/en/README.md)

### Installation

#### Marketplace (Home Assistant 2026.11 and newer)

Since Home Assistant 2026.11, HACS is part of Home Assistant as the
[Marketplace](https://www.home-assistant.io/integrations/marketplace/). Until AutoShuttersControl for HA (ASC) is in
its community catalog, add it as a custom repository. The button does that for you:

[![Open your Home Assistant instance and open this repository in the Marketplace / HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=steigerbalett&repository=ha-autoshutterscontrol&category=integration)

1. Open *Settings → Marketplace* as an administrator, or press the button above.
2. Without the button: menu (three dots) → *Custom repositories* → `https://github.com/steigerbalett/ha-autoshutterscontrol`, type *Integration*.
3. Install *AutoShuttersControl for HA (ASC)* and restart Home Assistant.
4. *Settings → Devices & services → Add integration → AutoShuttersControl for HA (ASC)*.

Pre-releases (versions like `2026.12.1-beta.1`) bring new functions early for testing: switch on *Show beta versions* for the
repository to get them.

#### HACS (Home Assistant 2026.10)

The same steps in HACS.

#### Manual

Download `autoshutterscontrol.zip` from the [releases](https://github.com/steigerbalett/ha-autoshutterscontrol/releases), unpack it into
`config/custom_components/autoshutterscontrol` and restart Home Assistant.

### Coming from FHEM

The settings of AutoShuttersControl in FHEM can be taken over, also when the devices have other names in Home
Assistant. Only settings (`attr` lines) are imported, no Perl code.

1. In FHEM, enter `list -r TYPE=AutoShuttersControl` and `list -r ASC=[12]` in the command line and copy both
   outputs. The *Raw definition* of the devices or the whole `fhem.cfg` works too.
2. In Home Assistant: *Settings → Devices & services → AutoShuttersControl for HA (ASC) → Configure →
   Import from FHEM*, paste the text.
3. Assign a cover in Home Assistant to every FHEM shutter and an entity to every FHEM device (sensors, window
   contacts, residents). Suggestions come from similar names.
4. Check the list: every value has a check box, untick what you do not want. *Submit* creates the covers and
   saves the global settings.

For one shutter only: on the page of the integration, at the cover *⋮ → Reconfigure → Import from FHEM*, or on
the page *AutoShuttersControl* → *Edit covers* → cover → *Import from FHEM*, with the output of
`list -r <name in FHEM>`. Do not let FHEM and Home Assistant drive the same shutter: set the attribute `ASC` of
the shutter in FHEM to 0 once it runs in Home Assistant. Step by step:
[setup guide](docs/en/setup.md#10-moving-from-fhem).

### Thanks

Based on the FHEM module AutoShuttersControl by **CoolTux**.

> AutoShuttersControl for FHEM
>
> (c) 2018-2026 Copyright: Marko Oldenburg (fhemdevelopment at cooltux dot net)

All thanks, including the projects that gave ideas: [Thanks](docs/en/README.md#thanks).

### License

GPL-2.0-or-later. The icon shows a shutter from the OpenAutomation icon set of FHEM (CC BY-SA 3.0 DE) and the
FHEM logo, see [NOTICE.md](NOTICE.md). No code from FHEM ASC or from the blueprint "Cover Control Automation"
is used; both served as a list of functions.

---

## Deutsch

Eine Integration für alle Rollläden in Home Assistant: morgens öffnen, abends schließen,
Handfahrten erkennen und jede Einstellung von global über Profil bis zum Rollladen erben.
Sie baut die Funktionen des von CoolTux entwickelten FHEM-Moduls AutoShuttersControl (ASC) in Python nach und
ersetzt Blueprint-Automationen je Rollladen.

❓ [Hilfe](docs/de/hilfe.md) · 🚀 [Erste Schritte](docs/de/erste-schritte.md) · 📖 [Einrichtungsanleitung](docs/de/einrichtung.md) · [Bedienungsanleitung](docs/de/bedienung.md) · [Dokumentation](docs/de/README.md)

### Installation

#### Marketplace (ab Home Assistant 2026.11)

Seit Home Assistant 2026.11 ist HACS als [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
fest in Home Assistant enthalten. Bis AutoShuttersControl for HA (ASC) in dessen Community-Katalog steht, wird es als
benutzerdefiniertes Repository hinzugefügt. Der Button erledigt das:

[![Öffne deine Home-Assistant-Instanz und zeige dieses Repository im Marketplace / in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=steigerbalett&repository=ha-autoshutterscontrol&category=integration)

1. Als Administrator *Einstellungen → Marketplace* öffnen oder den Button oben drücken.
2. Ohne Button: Menü (drei Punkte) → *Benutzerdefinierte Repositories* → `https://github.com/steigerbalett/ha-autoshutterscontrol`, Typ *Integration*.
3. *AutoShuttersControl for HA (ASC)* installieren und Home Assistant neu starten.
4. *Einstellungen → Geräte & Dienste → Integration hinzufügen → AutoShuttersControl for HA (ASC)*.

Pre-Releases (Versionen wie `2026.12.1-beta.1`) bringen neue Funktionen vorab zum Testen: Wer sie haben möchte, schaltet beim
Repository *Beta-Versionen anzeigen* ein.

#### HACS (Home Assistant 2026.10)

Die gleichen Schritte in HACS.

#### Von Hand

`autoshutterscontrol.zip` aus den [Releases](https://github.com/steigerbalett/ha-autoshutterscontrol/releases) laden, nach
`config/custom_components/autoshutterscontrol` entpacken und Home Assistant neu starten.

### Umstieg von FHEM

Die Einstellungen von AutoShuttersControl in FHEM lassen sich übernehmen, auch wenn die Geräte in Home Assistant
anders heißen. Übernommen werden nur Einstellungen (`attr`-Zeilen), kein Perl-Code.

1. In FHEM in die Befehlszeile `list -r TYPE=AutoShuttersControl` und `list -r ASC=[12]` eingeben und beide
   Ausgaben kopieren. Die *Raw definition* der Geräte oder die ganze `fhem.cfg` geht auch.
2. In Home Assistant: *Einstellungen → Geräte & Dienste → AutoShuttersControl for HA (ASC) → Konfigurieren →
   Aus FHEM übernehmen*, Text einfügen.
3. Jedem FHEM-Rollladen einen Rollladen in Home Assistant zuordnen und jedem FHEM-Gerät eine Entität
   (Sensoren, Fensterkontakte, Bewohner). Vorschläge kommen aus ähnlichen Namen.
4. Die Liste prüfen: Jeder Wert hat ein Häkchen, ohne Häkchen wird er nicht übernommen. *Absenden* legt die
   Rollläden an und speichert die globalen Einstellungen.

Nur für einen Rollladen: auf der Seite der Integration beim Rollladen *⋮ → Neu konfigurieren → Aus FHEM übernehmen*
oder auf der Seite *AutoShuttersControl* → *Rollläden bearbeiten* → Rollladen → *Aus FHEM importieren*, mit der
Ausgabe von `list -r <Name in FHEM>`. Lass FHEM und Home Assistant nicht denselben Rollladen fahren: Setze in
FHEM das Attribut `ASC` des Rollladens auf 0, sobald er in Home Assistant läuft. Schritt für Schritt:
[Einrichtungsanleitung](docs/de/einrichtung.md#10-umstieg-von-fhem).

### Dank

Nach dem FHEM-Modul AutoShuttersControl von **CoolTux**.

> AutoShuttersControl für FHEM
>
> (c) 2018-2026 Copyright: Marko Oldenburg (fhemdevelopment at cooltux dot net)

Alle Danksagungen, auch an die Projekte mit Ideen: [Dank](docs/de/README.md#dank).

### Lizenz

GPL-2.0-or-later. Das Icon zeigt einen Rollladen aus dem OpenAutomation-Iconset von FHEM (CC BY-SA 3.0 DE) und
das FHEM-Logo, siehe [NOTICE.md](NOTICE.md). Es wird kein Code aus FHEM ASC oder aus dem Blueprint „Cover
Control Automation“ verwendet; beide dienten als Liste der Funktionen.
