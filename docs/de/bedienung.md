# Bedienungsanleitung

Diese Anleitung ist für den Alltag, auch für Mitbewohner, die nichts einrichten. Sie erklärt, was die
Rollläden von selbst tun, wie du jederzeit eingreifst und wie du typische Situationen löst. Wie man
AutoShuttersControl einrichtet, steht in der [Einrichtungsanleitung](einrichtung.md). Jede Einstellung im
Detail findest du in der [Dokumentation](README.md).

**Inhalt**

1. [Was die Rollläden von selbst tun](#1-was-die-rollläden-von-selbst-tun)
2. [Wo du etwas bedienst](#2-wo-du-etwas-bedienst)
3. [Von Hand fahren](#3-von-hand-fahren)
4. [Die wichtigsten Schalter](#4-die-wichtigsten-schalter)
5. [Typische Situationen](#5-typische-situationen)
6. [Warum fährt der Rollladen (nicht)?](#6-warum-fährt-der-rollladen-nicht)
7. [Schutzfunktionen, die immer gelten](#7-schutzfunktionen-die-immer-gelten)

## 1. Was die Rollläden von selbst tun

Ein normaler Tag sieht so aus:

- **Morgens** öffnen die Rollläden. Je nach Einstellung zu einer festen Zeit, mit der Sonne, ab einer
  bestimmten Helligkeit oder wenn die Bewohner aufwachen. Am Wochenende und an Feiertagen gelten eigene Zeiten.
- **Tagsüber** schließen sie auf der Sonnenseite bis zur Beschattungsposition, wenn die Sonne aufs Fenster
  scheint, es hell und warm genug ist. Geht die Sonne weg, öffnen sie wieder.
- **Ist ein Fenster offen**, fährt der Rollladen auf die Lüftungsposition. Vor einer offenen Terrassentür
  schließt er nicht, damit niemand ausgesperrt wird.
- **Abends** schließen sie, wieder nach Zeit, Sonne, Helligkeit oder wenn die Bewohner schlafen gehen.
- **Bei Regen, Sturm oder Frost** schützen sie sich selbst, je nachdem, was eingerichtet ist.

Damit nicht alle Rollläden auf die Sekunde gleichzeitig fahren, kann es eine kleine Verzögerung geben.

## 2. Wo du etwas bedienst

- **Dashboard-Karte *AutoShuttersControl***: zeigt jeden Rollladen mit Position, Ziel und Grund sowie den
  nächsten Fahrten. Darunter liegen die Knöpfe:
  - ▲ Auf, ■ Stopp, ▼ Zu: fährt sofort, wie ein Taster;
  - *Zielzustand anfahren*: fährt dorthin, wo ASC den Rollladen jetzt haben möchte;
  - **A** bzw. **✋**: *A* heißt, ASC steuert den Rollladen. *✋* heißt, ASC steuert ihn gerade nicht: entweder
    wartet die Automatik nach einer Handfahrt, oder *Steuerung per ASC* ist aus. Ein Klick beendet die Wartezeit
    nach der Handfahrt bzw. schaltet *Steuerung per ASC* um.
  - Steht eine Tür offen und ist der Aussperrschutz aktiv, fragt die Karte vor dem Schließen nach.
- **Gerät des Rollladens** (*Einstellungen → Geräte & Dienste → Geräte*): Schalter, Knöpfe und Sensoren. Die
  Einstellungen liegen auf den Untergeräten je Seite, z. B. „Wohnzimmer · Zeitplan“ oder „Wohnzimmer · Beschattung“.
- **Zentrales Gerät *AutoShuttersControl***: die Schalter für das ganze Haus, z. B. *Automatik*, *Party* und
  *Urlaub*.
- **Seite *AutoShuttersControl* in der Seitenleiste** (wenn eingeschaltet): die Übersicht über alle Rollläden.
  Mit *Steuern einblenden* erscheint die Spalte *Steuern* mit den Schaltern *Automatik* und *Pause* und der
  Auswahl *Sperre* je Rollladen. Sie ist zunächst aus, damit nichts aus Versehen umgeschaltet wird. Der
  Reiter *Global* zeigt alle globalen Einstellungen. Administratoren ändern sie dort mit *Bearbeiten*, im
  Reiter *Rollläden bearbeiten* die Rollläden und die Profile.
- **Sprachassistent und Automationen**: Es gibt die Gruppe *Alle Rollläden* und eine Gruppe je Profil mit dem
  Namen des Profils, z. B. „Südseite“. Außerdem gibt es Aktionen wie `autoshutterscontrol.set_lock` (siehe
  [Dokumentation](README.md#aktionen)).

## 3. Von Hand fahren

Du kannst jeden Rollladen jederzeit ganz normal fahren: mit dem Wandtaster, der Fernbedienung, der App des
Herstellers oder in Home Assistant. AutoShuttersControl erkennt das als **Handfahrt** und hält sich dann eine
Weile zurück:

- Standardmäßig 20 Minuten lang gibt es keine Beschattung und kein Lüften. Die Morgen- und Abendfahrt
  kommen trotzdem.
- Danach übernimmt die Automatik wieder.
- Sofort zurück zur Automatik: Knopf *Übersteuerung beenden* am Rollladen oder ✋ auf der Karte.
- Öffnest du morgens von Hand, bevor die Morgenfahrt kommt, zählt das als Morgenfahrt. Der Rollladen
  fährt an diesem Tag nicht noch einmal auf. Abends gilt das genauso.

Wie lange die Pause dauert und was sie sperrt, legt die Seite *Manuelle Übersteuerung* fest.

## 4. Die wichtigsten Schalter

| Schalter | Wo | Was er tut |
|---|---|---|
| **Automatik** | zentrales Gerät | Aus: ASC fährt keinen Rollladen. Beim Wiedereinschalten passiert nichts, erst die nächste Fahrt kommt. |
| **Steuerung per ASC** | Rollladen | Dasselbe für einen Rollladen. Notfall und Zwangsfunktionen wirken trotzdem. |
| **Pause (danach nachfahren)** | zentrales Gerät oder Rollladen | Es wird nicht gefahren, ASC merkt sich aber das Ziel. Endet die Pause, fährt der Rollladen dorthin. Mit *Pause endet nach* schaltet sie sich selbst aus. |
| **Öffnen morgens / Schließen abends** | zentrales Gerät | Schaltet nur die Morgen- bzw. Abendfahrt für alle aus. |
| **Beschattung** | zentrales Gerät | Schaltet die Beschattung für alle aus. |
| **Party** | zentrales Gerät | Rollläden mit *Respect Partymode* fahren nicht automatisch. Danach fahren sie in ihren Zielzustand. |
| **Urlaub** | zentrales Gerät | Verschiebt Morgen- und Abendfahrt jeden Tag zufällig, damit das Haus bewohnt aussieht. |
| **Gast anwesend** | Rollladen | Im Gästezimmer öffnet der Rollladen morgens nicht von selbst. |
| **Sperre** | Rollladen | *Halten*, *Auf erzwingen* oder *Zu erzwingen*, bis du *Keine* wählst oder von Hand fährst. |
| **Simulation (nur protokollieren)** | zentrales Gerät oder Rollladen | ASC fährt nicht, schreibt aber ins Logbuch, was es getan hätte. Gut zum Ausprobieren. |

## 5. Typische Situationen

**Heute länger schlafen.** Am Abend vorher am Rollladen *Pause* einschalten. Morgens fährt er nicht. Schaltest
du die Pause aus, öffnet er. Oder du schaltest am zentralen Gerät *Öffnen morgens* für einen Tag aus.

**Filmabend am Nachmittag.** Rollladen von Hand schließen. Damit er nicht nach 20 Minuten wieder aufgeht,
wählst du unter *Sperre* den Wert *Zu erzwingen*. Mit *Keine* ist er wieder frei. Per Automation geht das auch
mit Dauer: Aktion `autoshutterscontrol.set_lock` mit `mode: closed` und `duration: 120`.

**Fenster putzen oder Blumen gießen.** Am Rollladen *Steuerung per ASC* ausschalten, dann fährt er nicht von
selbst. Danach wieder einschalten.

**Party auf der Terrasse.** Schalter *Party* am zentralen Gerät einschalten. Die Rollläden mit *Respect
Partymode* bleiben, wie sie sind, bis du *Party* wieder ausschaltest.

**Besuch im Gästezimmer.** Am Rollladen dort *Gast anwesend* einschalten.

**Urlaub.** Schalter *Urlaub* einschalten. Die Rollläden fahren weiter, aber jeden Tag zu leicht anderen Zeiten.

**Advent.** Mit dem Schalter *Advent* wartet das abendliche Schließen, bis du es freigibst: Knopf
*Aufgeschobene Fahrten freigeben*. So bleiben die Lichterketten im Fenster sichtbar. Ist eine *Position im
Advent* eingestellt, schließt der Rollladen nur bis dorthin.

**Gewitter im Anzug.** Sind ein Regen- und ein Windsensor eingerichtet, reagiert ASC selbst. Willst du sofort
alles zu haben: Gruppe *Alle Rollläden* schließen und, damit nichts gleich wieder aufgeht, *Pause* am
zentralen Gerät einschalten.

**Alles wieder normal.** Knopf *Alle Rollläden in den Zielzustand* am zentralen Gerät. Am einzelnen Rollladen
heißt der Knopf *Zielzustand anfahren*.

## 6. Warum fährt der Rollladen (nicht)?

- **Logbuch des Rollladens**: Jede Fahrt steht dort mit Grund, z. B. „Morgenfahrt → 100 %“. Fährt ASC nicht,
  steht auch das dort mit Grund, z. B. „nicht gefahren: Fenster offen“.
- **Sensor *Letzter Fahrgrund***: was zuletzt gefahren ist, z. B. *Morgenfahrt* oder *Von Hand*.
- **Sensoren *Nächstes Öffnen* und *Nächstes Schließen***: wann die nächsten Fahrten kommen.
- **Binärsensor *Manuelle Übersteuerung***: ist er an, wartet die Automatik nach einer Handfahrt.
- **Karte und Übersicht** zeigen das aktuelle Ziel mit Grund und, falls er nicht fährt, warum. Das **?**
  neben dem Namen in der Übersicht zeigt alle Funktionen, die gerade etwas wollen, und welche entscheidet.

Häufige Gründe, warum nichts passiert: Fenster offen (Aussperrschutz), Handfahrt kurz vorher, Pause, Party,
Ruhezeit, *Steuerung per ASC* aus, oder der Rollladen steht schon richtig.

## 7. Schutzfunktionen, die immer gelten

Einige Fahrten gehen der Handfahrt und den Fahrplänen vor. Welche davon bei dir aktiv sind, hängt von der
Einrichtung ab:

- **Notfall / Rauch / Alarm** (Alarm-Eingang sofort, Rauchmelder nach einigen Minuten): Alle Rollläden fahren auf, Markisen ein, auch bei
  Pause, Sperre oder *Steuerung per ASC* aus. Das bleibt so, bis jemand am zentralen Gerät *Notfall
  zurücksetzen* drückt.
- **Panik** (z. B. Panik-Taster): Alle Rollläden schließen sofort; eine offene Tür mit Aussperrschutz bleibt
  offen. Das bleibt so, bis jemand am zentralen Gerät *Panik zurücksetzen* drückt.
- **Regen am Fenster** (Standard an): Regnet es bei gekipptem oder offenem Fenster, fährt der Rollladen zu,
  bei einer Tür mit Aussperrschutz nur bis zur Lüftungsposition. Ist es wieder trocken oder das Fenster zu,
  fährt er zurück.
- **Regen** (Markisen, Dachfenster): Markisen fahren ein, Dachfenster-Rollläden schließen.
- **Wind** (Jalousien, Markisen): Ab der eingestellten Windstärke fahren sie auf die Wind-Position bzw. ein.
- **Frost**: Je nach Einstellung fährt der Rollladen bei Frost nur ein Stück oder gar nicht, damit er nicht
  festfriert.
- **Zwangsfunktionen**: Ein dafür eingerichteter Schalter hält den Rollladen auf einer festen Position.

Was gerade wirkt, zeigen am Rollladen die Binärsensoren *Schutz: …* und am zentralen Gerät *Wetter: …*.
