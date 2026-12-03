# AutoShuttersControl for HA (ASC)

[![Marketplace / HACS Custom](https://img.shields.io/badge/Marketplace%20%7C%20HACS-Custom-41BDF5.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=steigerbalett&repository=ha-autoshutterscontrol&category=integration)
[![Home Assistant 2026.10+](https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Release](https://img.shields.io/github/v/release/steigerbalett/ha-autoshutterscontrol?include_prereleases&sort=semver)](https://github.com/steigerbalett/ha-autoshutterscontrol/releases)
[![Downloads](https://img.shields.io/github/downloads/steigerbalett/ha-autoshutterscontrol/total?label=downloads)](https://github.com/steigerbalett/ha-autoshutterscontrol/releases)
[![Downloads of the latest release](https://img.shields.io/github/downloads-pre/steigerbalett/ha-autoshutterscontrol/latest/total?label=downloads%20latest)](https://github.com/steigerbalett/ha-autoshutterscontrol/releases)
[![Tests](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/tests.yml/badge.svg)](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/tests.yml)
[![Validate](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/validate.yml/badge.svg)](https://github.com/steigerbalett/ha-autoshutterscontrol/actions/workflows/validate.yml)
[![License GPL-2.0-or-later](https://img.shields.io/github/license/steigerbalett/ha-autoshutterscontrol)](LICENSE)

🇬🇧 [English](#english) · 🇩🇪 [Deutsch](#deutsch)

## English

One integration for all covers in Home Assistant: open in the morning, close in the evening,
detect manual drives, and inherit every setting from global to profile to cover.
It rebuilds the functions of the FHEM module AutoShuttersControl (ASC) developed by CoolTux in Python and
replaces per-cover blueprint automations.

📖 [Setup guide](docs/en/setup.md) · [Documentation](docs/en/README.md)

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

Pre-releases (versions like `1.1.0b1`) bring new functions early for testing: switch on *Show beta versions* for the
repository to get them.

#### HACS (Home Assistant 2026.10)

The same steps in HACS.

#### Manual

Download `autoshutterscontrol.zip` from the [releases](https://github.com/steigerbalett/ha-autoshutterscontrol/releases), unpack it into
`config/custom_components/autoshutterscontrol` and restart Home Assistant.

### Thanks

Based on the FHEM module AutoShuttersControl by **CoolTux**.

> AutoShuttersControl for FHEM
>
> (c) 2018-2026 Copyright: Marko Oldenburg (fhemdevelopment at cooltux dot net)

More thanks at the end of the [documentation](docs/en/README.md#thanks).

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

📖 [Einrichtungsanleitung](docs/de/einrichtung.md) · [Dokumentation](docs/de/README.md)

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

Pre-Releases (Versionen wie `1.1.0b1`) bringen neue Funktionen vorab zum Testen: Wer sie haben möchte, schaltet beim
Repository *Beta-Versionen anzeigen* ein.

#### HACS (Home Assistant 2026.10)

Die gleichen Schritte in HACS.

#### Von Hand

`autoshutterscontrol.zip` aus den [Releases](https://github.com/steigerbalett/ha-autoshutterscontrol/releases) laden, nach
`config/custom_components/autoshutterscontrol` entpacken und Home Assistant neu starten.

### Dank

Nach dem FHEM-Modul AutoShuttersControl von **CoolTux**.

> AutoShuttersControl für FHEM
>
> (c) 2018-2026 Copyright: Marko Oldenburg (fhemdevelopment at cooltux dot net)

Weiterer Dank am Ende der [Dokumentation](docs/de/README.md#dank).

### Lizenz

GPL-2.0-or-later. Das Icon zeigt einen Rollladen aus dem OpenAutomation-Iconset von FHEM (CC BY-SA 3.0 DE) und
das FHEM-Logo, siehe [NOTICE.md](NOTICE.md). Es wird kein Code aus FHEM ASC oder aus dem Blueprint „Cover
Control Automation“ verwendet; beide dienten als Liste der Funktionen.
