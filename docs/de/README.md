# AutoShuttersControl for HA (ASC)

## Installation

1. *Einstellungen → Marketplace* (ab Home Assistant 2026.11, vorher HACS) → nach *AutoShuttersControl* suchen.
   Oder den Button in der [README](../../README.md#installation-1) drücken.
2. *AutoShuttersControl for HA (ASC)* installieren und Home Assistant neu starten.
3. *Einstellungen → Geräte & Dienste → Integration hinzufügen → AutoShuttersControl for HA (ASC)*.

Nötig ist Home Assistant 2026.10 oder neuer. Pre-Releases (Versionen wie `2026.12.1-beta.1`) bringen neue Funktionen vorab zum Testen: Wer sie haben möchte, schaltet beim
Repository *Beta-Versionen anzeigen* ein.

## Einrichtung

Neu hier? [Erste Schritte](erste-schritte.md) bringt dich in zehn Minuten zum ersten Rollladen. Die
[Einrichtungsanleitung](einrichtung.md) erklärt alles Schritt für Schritt, mit Rezepten für
typische Räume. Für den Alltag gibt es die [Bedienungsanleitung](bedienung.md). Kurze Anleitungen für
häufige Aufgaben stehen in der [Hilfe](hilfe.md).

Es gibt **einen** Eintrag für das ganze Haus.

1. **Haupteintrag**: die Sensoren des Hauses wählen (Arbeitstag, Helligkeit, Wetter, alles optional). Ohne
   Arbeitstag-Sensor gelten Montag bis Freitag als Arbeitstage.
2. **Optionen** (Zahnrad am Eintrag): globale Einstellungen, je eine Seite für Zeitplan, Sensoren,
   Helligkeit und Sonnenhöhe, Bewohner und Selbstschutz, Positionen, Fenster, Beschattung,
   Lamellen, Sichtschutz, Regen/Wind/Frost, Sonderfunktionen, Fahrverhalten, manuelle Übersteuerung,
   Zusatzbedingungen und -aktionen sowie *Aus FHEM übernehmen*.
3. **Profile** (optional, *Profil hinzufügen*): Einstellungen für eine Gruppe von Rollläden, z. B. „Südseite“.
4. **Rollläden** (*Rollläden hinzufügen*): einen oder mehrere Rollläden und ein Profil wählen. Abweichungen
   trägst du über *Neu konfigurieren* am Rollladen ein.
5. Jede Seite wird mit *Absenden* gespeichert. **✔ Fertig** schließt den Dialog. Nur ein neues Profil oder ein neuer Rollladen wird erst mit **✔ Fertig** angelegt.

### Einfache Ansicht und Experten-Ansicht

Am Anfang zeigt ASC die **einfache Ansicht**: nur die wichtigsten Einstellungen (Zeiten, Positionen,
Fensterkontakt, Helligkeit, Beschattung, Regen-, Wassertropfen-, Wind- und Frostschutz, Übersteuerung) auf neun
Seiten. Alles, was schon vom Standard abweicht oder an einem Profil oder Rollladen eigens gesetzt ist, bleibt
sichtbar. Ausgeblendete Werte bleiben, wie sie sind.

- Im Dialog: Menüpunkt **Experten-Ansicht einschalten** bzw. **Einfache Ansicht einschalten**. Das gilt für
  alle Dialoge (global, Profile, Rollläden).
- Im Reiter *Rollläden bearbeiten*: Knopf **Experten-Ansicht** / **Einfache Ansicht** oben. Der Browser merkt
  sich die Wahl.

Die Experten-Ansicht zeigt zusätzlich Bewohner und Selbstschutz, Lamellen, Sonderfunktionen, Fahrverhalten,
Zusatzbedingungen und *Aus FHEM übernehmen* sowie alle Feinheiten der übrigen Seiten.

### Erben

Jeder Wert wird so aufgelöst: **Rollladen → Profil → global → Standard**. Auf den Seiten von Profil und
Rollladen erbt ein leeres Feld; die Zeile `↳` unter dem Feld zeigt den geerbten Wert. In Auswahlfeldern heißt
dieser Eintrag *Global*. Unter *Rollläden bearbeiten* steht der geerbte Wert direkt an seinem Eintrag,
z. B. *an (Standard)* und *aus*.

**Sonderwert leer → allgemeiner Wert derselben Ebene**: Bleibt ein Sonderwert leer, gilt zuerst der allgemeine
Wert derselben Ebene und erst danach der geerbte Sonderwert. Hat ein Rollladen z. B. eigene Zeiten für den
Arbeitstag, aber keine für den freien Tag, gelten seine Arbeitstag-Zeiten auch am freien Tag, nicht die
globalen Zeiten des freien Tages. Das gilt für diese Paare:

| Sonderwert | allgemeiner Wert |
|---|---|
| Früheste / Späteste Öffnung an freien Tagen | Früheste / Späteste Öffnung an Arbeitstagen |
| Frühestes / Spätestes Schließen an freien Tagen | Frühestes / Spätestes Schließen an Arbeitstagen |
| Position Schlafen | Position geschlossen |
| Position Sichtschutz (morgens) | Position Sichtschutz (abends) |
| Alternative Position Beschattung | Position Beschattung |
| Helligkeitssensoren für die Beschattung | Helligkeitssensoren (Seite Sensoren) |

Die Zeile `↳` nennt dann den allgemeinen Wert als Herkunft.

**Nur was gebraucht wird**: Felder, die nichts bewirken, blendet der Dialog aus. Ist z. B. eine Wetter-Entität
gewählt, fehlen die beiden Vorhersage-Sensoren; bei einem Fenstersensor mit Zustandstext die beiden
Kontakte; die Felder einer Auswahl (z. B. *Kalender*, *Eigenes Datum*, *Minuten* der Übersteuerung) nur bei
dieser Auswahl. Am Rollladen fehlen außerdem die Einzelheiten einer ausgeschalteten Funktion (Regen-, Wind-,
Frost-, Selbstschutz, Blendschutz, Heißer Tag). Ein Feld mit eigenem Wert bleibt immer sichtbar. Ändert sich
die Wahl, erscheinen die Felder beim nächsten Öffnen der Seite. *Auf geerbten Wert
zurücksetzen* leert Felder. Der Sensor *Zielzustand* jedes Rollladens zeigt im Attribut `effective_config`
alle wirksamen Werte und ihre Herkunft.

### Alternatives Profil (z. B. Sommer/Winter)

Am Rollladen auf der Seite *Rollladen*: *Alternatives Profil*, eine *Entität für das alternative Profil* und
ihr *Wert* (Standard `on`). Solange die Entität den Wert zeigt, erbt der Rollladen vom alternativen Profil statt
vom normalen, z. B. mit einem Input Boolean „Winter“ oder einer Auswahl „Jahreszeit“. Beim Umschalten fährt der
Rollladen in den neuen Zielzustand, in jede Richtung. Ist die Entität kurz nicht verfügbar, gilt ihr letzter
Zustand. Der Sensor *Zielzustand* zeigt das aktive Profil im Attribut `profile`.

Statt oder zusätzlich zur Entität geht ein Zeitraum im Jahr: *Alternatives Profil ab* und *bis* als TT.MM.,
z. B. `1.11.` bis `31.3.` für den Winter (über den Jahreswechsel, beide Tage eingeschlossen). Um Mitternacht
wird geprüft, ob der Zeitraum beginnt oder endet. Mit Entität und Zeitraum gilt das alternative Profil, sobald
eins von beiden zutrifft.

## Zeitplan

| Einstellung | Bedeutung |
|---|---|
| Morgens/Abends fahren nach | *Sonne*: Sonnenereignis plus Versatz, begrenzt auf früheste und späteste Zeit. *Zeit*: zur frühesten Zeit (wie ASC). *Entität*: zur Zeit einer Entität plus Versatz, begrenzt auf früheste und späteste Zeit. *Zeitplan-Helfer*: zum Beginn des ersten bzw. Ende des letzten Blocks des Wochentags plus Versatz, nicht begrenzt. *Nicht per ASC*: keine Fahrt morgens bzw. abends. Der Tag läuft trotzdem von Sonnenaufgang bis Sonnenuntergang (für Beschattung, Sichtschutz, Schutzfunktionen); nach der Beschattung fährt der Rollladen tagsüber wieder hoch. |
| Morgen-/Abendzeit aus Entität | Für *Entität*: ein `input_datetime`, eine Zeit-Entität oder ein Zeitstempel-Sensor, z. B. *Nächster Wecker* der Home-Assistant-App, `sensor.sun_next_rising`/`_setting` oder eine eigene Template-Berechnung. Ein Zeitstempel zählt nur an seinem Tag. Ist die Fahrt gelaufen, ist der Tag erledigt, auch wenn der Wecker schon den nächsten Tag zeigt. Mit *Versatz* −10 öffnet der Rollladen 10 Minuten vor dem Wecker. |
| Morgens/Abends ohne Zeit aus Entität oder Zeitplan | Für Tage ohne Wecker oder ohne Block im Zeitplan-Helfer: *späteste Zeit* morgens bzw. *früheste Zeit* abends (Standard), *wie Modus Zeit* oder *wie Modus Sonne*. |
| Zeitplan-Helfer | Für *Zeitplan-Helfer*: ein Helfer „Zeitplan“ aus Home Assistant (*Einstellungen → Geräte & Dienste → Helfer*). Damit sind je Wochentag andere Zeiten möglich, z. B. freitags später schließen. Früheste und späteste Zeit gelten hier nicht, der Zeitplan ist der Wochenplan. Änderungen am Zeitplan gelten sofort. |
| Sonnenereignis | Sonnenauf-/-untergang, bürgerliche, nautische, astronomische Dämmerung, *Golden Hour* (Sonne 6° über dem Horizont, morgens etwas später als der Sonnenaufgang, abends etwas früher als der Sonnenuntergang), *Blue Hour* (Sonne 4° unter dem Horizont, zwischen bürgerlicher Dämmerung und Sonnenauf- bzw. -untergang) oder eigene Sonnenhöhe. |
| Früheste/späteste Öffnung und Schließen | Getrennt für Arbeitstage und freie Tage. |
| Ferienkalender (Seite *Sensoren*) | Ein Kalender, z. B. Schulferien: An Tagen mit einem ganztägigen oder mehrtägigen Termin gelten die Zeiten der freien Tage. Global, im Profil oder am Rollladen. *Ferientermine enthalten* filtert nach dem Titel. |
| Abends nach dem morgigen Tag richten | Freitagabend gelten schon die Zeiten des freien Tages. |

Der globale Schalter *Fahrtzeiten am Wochenende und Feiertag* aus nimmt jeden Tag die Arbeitstag-Zeiten.
Die Schalter *Öffnen morgens* und *Schließen abends* schalten diese Fahrten für alle Rollläden ab.

### Helligkeit und Sonnenhöhe

Weitere Modi für *Morgens/Abends fahren nach*: **Helligkeit**, **Sonnenhöhe** und **Helligkeit und
Sonnenhöhe**. Gefahren wird, sobald die Bedingung zwischen frühester und spätester Zeit erfüllt ist und
so lange erfüllt bleibt, wie *Bedingung muss gelten für* angibt (Prüfung jede Minute). Die späteste Zeit ist die Frist: Ist die
Bedingung bis dahin nicht erfüllt, wird dann gefahren. Pro Tag gibt es nur eine Morgen- und eine Abendfahrt.

**Sperrzeit vor den geplanten Fahrten** (wie ASC_BlockingTime_beforeDayOpen / _beforeNightClose):
*Vor dem Öffnen nicht schließen* hält so viele Minuten vor der Morgenfahrt alle Fahrten nach unten zurück
(z. B. Beschattung, Fenster zu), *Vor dem Schließen nicht öffnen* vor der Abendfahrt alle Fahrten nach oben
(z. B. Ende der Beschattung). Die geplanten Fahrten selbst, Sichtschutz, Schutzfunktionen, Zwang und Notfall
fahren trotzdem. *Nicht gefahren wegen* zeigt dann *Gleich kommt die geplante Fahrt*. Standard 0 = aus.

| Einstellung | Bedeutung |
|---|---|
| Öffnen ab / Schließen unter | Lux-Schwellen (Standard 500 / 300) für die Helligkeitssensoren (Seite *Sensoren*). Ein Sensor in W/m² (Globalstrahlung, z. B. einer Wetterstation) geht statt Lux: Er wird mit *Umrechnung W/m² in lx* (Standard 120) umgerechnet, die Schwellen bleiben in lx. Bei mehreren Sensoren zählt nach *Mehrere Helligkeitssensoren* der höchste (Standard), der niedrigste Wert oder der Durchschnitt; das gilt auch für die Beschattung. |
| Gegenfahrt sperren | Nach dem Öffnen nach Helligkeit wird frühestens nach so vielen Minuten nach Helligkeit geschlossen und umgekehrt (Standard 60, 0 = aus). Damit darf die Schließ-Schwelle über der Öffnungs-Schwelle liegen, z. B. abends schon bei 55 lx schließen und morgens ab 25 lx öffnen. Jede Richtung fährt ohnehin nur einmal am Tag; hin und her geht es nur, wenn sich die Zeitfenster für Öffnen und Schließen überschneiden. |
| Öffnen ab / Schließen unter Sonnenhöhe | Grad über dem Horizont (Standard 3 / 1). |
| Schwelle der Sonnenhöhe aus | *Fest*, *Sensor* (Schwelle aus einem Sensor) oder *Sensor + Versatz*. |
| Helligkeit und Sonnenhöhe verknüpft mit | *Eines davon (ODER)* oder *Beides (UND)*. |

### Kalender

*Früheste und späteste Zeiten aus* = *Kalender* (Kalender auf der Seite *Sensoren*): Ein Termin, dessen Titel *Kalender: Titel für Öffnen* (Standard `open`) enthält,
ersetzt an diesem Tag früheste und späteste Öffnung durch Beginn und Ende des Termins; *Kalender: Titel für
Schließen* (Standard `close`) genauso für den Abend. Groß-/Kleinschreibung zählt nicht, ganztägige Termine werden
ignoriert. Tage ohne passenden Termin und ein nicht lesbarer Kalender nutzen die eingestellten Zeiten.

### Schließen per Entität und Nachtposition

- *Abends schließen, sobald an*: eine Entität (Binärsensor, Input Boolean, Schalter, Licht), z. B. das Licht
  im Wohnzimmer. Geht sie abends an, schließt der Rollladen sofort, nicht erst zur geplanten Zeit. Das gilt
  frühestens ab *Schließen per Entität frühestens ab* und nicht in der ersten Stunde nach der Morgenfahrt. Die
  geplante Abendfahrt ist damit für heute erledigt.
- *Nachtposition (2. Stufe)* (Seite *Positionen*, leer = aus): Abends fährt der Rollladen zuerst auf *Position
  geschlossen*, z. B. 20 % mit Spalt, und später auf die Nachtposition, z. B. 0 %. Später heißt ab *Nachtposition
  ab* (Uhrzeit) oder sobald *Nachtposition, sobald an* an ist (z. B. der Schlafmodus). Morgens gilt wieder der
  normale Zeitplan.

## Fenster

Je Rollladen auf der Seite *Fenster*: Kontakte *offen*, Kontakte *gekippt* und/oder Fenstersensoren mit
Zustandstext (Texte für offen und gekippt einstellbar). Jedes Feld nimmt mehrere Entitäten, z. B. für zwei
Fenster hinter einem Rollladen; das am weitesten offene Fenster zählt. Offen gewinnt vor gekippt. Der Sensor *Fenster* zeigt
geschlossen, gekippt oder offen.

- **Lüften**: Wird ein Fenster geöffnet oder gekippt und steht der Rollladen tiefer als *Position Lüften*
  (Standard 50 %), fährt er hoch. Ist es geöffnet, wenn eine Fahrt nach unten ansteht, fährt er nur bis zur
  Lüftungsposition. *Lüften fährt nur nach oben* (Standard an) verhindert, dass ein offenes Fenster einen höher
  stehenden Rollladen herunterfährt.
- **Voll-Lüften (Komfort)**: Ist der globale Schalter *Komfort* an, fährt ein ganz offenes Fenster auf
  *Position Komfort* (Standard 70 %).
- **Fenster zu**: Der Rollladen fährt in den Zielzustand oder, mit *Wenn das Fenster geschlossen wird* =
  *Vorherige Position*, zurück, wo er vor dem Lüften stand. Nur wenn wegen des Fensters gefahren wurde.
- **Verzögerung beim Öffnen / Schließen**: so viele Sekunden muss der Zustand bestehen.
- **Aussperrschutz**: *Weich* oder *hart*: Solange die Tür offen ist (gekippt nur mit *Aussperrschutz auch bei gekippt*), fährt
  der Rollladen nicht nach unten. Eine gesperrte Fahrt wird nachgeholt, sobald die Tür zu ist. *Hart* lässt
  zusätzlich Wassertropfen- und Windschutz warten und kann den Aktor sperren (siehe *Hardware-Sperre*).
- **Vorlage** (Profil und Rollladen): setzt die passenden Felder dieser Seite auf einmal.
  - *Terrassentür*: Lüften an, nur nach oben, beim Lüften ganz öffnen, Aussperrschutz weich, auch bei gekippt.
  - *Lüftungsfenster*: Lüften auf die Lüftungsposition, kein Aussperrschutz.
  - *Nur Schutz*: kein Lüften, nur Aussperrschutz weich.
  - Selbst eingetragene Felder gehen der Vorlage vor. *Eigene* setzt nichts.
- **Kontakt nicht erreichbar**: Meldet ein Fensterkontakt *nicht verfügbar* oder *unbekannt*, zählt das
  Fenster nicht als geschlossen. Mit Aussperrschutz fährt der Rollladen dann nicht herunter. Nach 2 Minuten
  erscheint unter *Einstellungen → Reparaturen* ein Hinweis mit dem Kontakt. Meldet er sich wieder, verschwindet
  der Hinweis, und eine aufgeschobene Fahrt wird nachgeholt.

## Sichtschutz

- *Morgens: Start*: *Nach Zeit* (nur die Minuten vor dem Öffnen), *Nach Helligkeit* (nur *Morgens: wenn heller
  als*), *Zeit und Helligkeit* (Standard: innerhalb der Minuten vor dem Öffnen und hell genug, beides muss
  erfüllt sein) oder *Zeit oder Helligkeit* (was zuerst eintritt, wie in FHEM). Ist nur einer der beiden Werte
  eingetragen, gilt bei *Zeit und Helligkeit* dieser. Angezeigt werden nur die Felder der gewählten Art.
- *Abends: Minuten vor dem Schließen*: so lange vor der Abendfahrt auf *Position Sichtschutz (abends)*
  (Standard 50 %).
- *Morgens: Minuten vor dem Öffnen*: so lange vor der Morgenfahrt auf *Position Sichtschutz (morgens)*
  (leer = wie abends).
- *Am freien Tag ab der Arbeitstag-Zeit* (Standard aus): An freien Tagen (Wochenende, Feiertag) beginnt der
  Sichtschutz morgens zur gleichen Zeit wie an Arbeitstagen. Der Rollladen bleibt auf *Position Sichtschutz
  (morgens)*, bis die Morgenfahrt des freien Tags kommt. Mit *Nach Helligkeit* zählt dann das früheste Öffnen
  des Arbeitstags.
- *Morgens: wenn heller als*: morgens ab dem frühesten Öffnen auf *Position Sichtschutz (morgens)*, sobald es
  heller als dieser Wert ist, bis zur Morgenfahrt. Mit der Morgenfahrt nach Helligkeit ergibt das zwei Stufen:
  z. B. ab 600 lx Sichtschutz, ab 1500 lx ganz auf. Wie die Minuten vor dem Öffnen dazu wirken, bestimmt
  *Morgens: Start*.
- *Abends: wenn dunkler als*: abends schon früher, sobald es dunkler als dieser Wert ist.

Aus FHEM werden `ASC_PrivacyUpValue_beforeDayOpen` und `ASC_PrivacyDownValue_beforeNightClose` übernommen,
auch mit Helligkeit: `1800:600` heißt 30 Minuten vor dem Öffnen oder ab 600 lx (*Zeit oder Helligkeit*),
`1800` *Nach Zeit*, `-1:600` *Nach Helligkeit*.

Der Sensor *Nächster Sichtschutz* zeigt die nächste Sichtschutzfahrt.

## Bewohner

Seite *Bewohner und Selbstschutz*. *Quellen des Haus-Status* (global, Profil oder Rollladen) und je Rollladen
*Quellen des Raum-Status*. Jede Quelle wird auf einen Zustand abgebildet:

| Quelle | Zustand |
|---|---|
| Person, Device Tracker | `home` = zu Hause, sonst abwesend; länger weg als *Länger weg als (verreist)* = verreist |
| Zone (z. B. `zone.home`) | 0 = abwesend, ab 1 = zu Hause |
| Binärsensor, Input Boolean (Bett, Schlafmodus) | an = schläft, aus = wach |
| Alarmanlage | abwesend/Urlaub = verreist, Nacht = schläft, zu Hause/entschärft = zu Hause |
| Sensor, Auswahl | Zustände `asleep`, `gotosleep`, `awoken`, `home`, `absent`, `gone` |

Mit *Eigene Zuordnung von Quellwerten* lassen sich weitere Werte zuordnen, z. B.
`Schlafen:asleep, Urlaub:gone`. Mehrere Quellen: schläft > geht schlafen > wach > zu Hause > abwesend >
verreist. Ist eine Quelle nicht erreichbar, gilt ihr letzter bekannter Zustand.

Für jeden Rollladen zählt der Raum-Status, falls er Quellen hat, sonst der Haus-Status:

- **Schlafen**: Mit *Schließen, wenn die Bewohner schlafen gehen* (Standard an) fährt der Rollladen auf
  *Position Schlafen* (leer = geschlossen), auch am Tag. Solange geschlafen wird, gibt es keine Morgenfahrt,
  kein Lüften und keine Beschattung, außer es ist erlaubt (*… trotz Schlaf*).
- **Aufwachen**: Mit *Öffnen, wenn die Bewohner aufwachen* (Standard an) fährt der Rollladen am Tag in den
  Zielzustand.
- **Morgenfahrt / Abendfahrt**: *Immer*, *nur wenn jemand zu Hause ist*, *nur wenn niemand zu Hause ist* oder
  *nie* (ASC `ASC_Mode_Up`/`_Down`, gilt für den Haus-Status).
- Neuer Modus *Bewohner* für *Morgens/Abends fahren nach*: morgens öffnen, sobald die Bewohner wach sind,
  abends schließen, sobald sie schlafen, jeweils zwischen frühester und spätester Zeit (späteste Zeit ist die
  Frist).

### Gäste

Am Rollladen (Seite *Bewohner*): *Gäste in diesem Raum* nimmt Personen, Device-Tracker oder einen
Schalter/Input Boolean (`home` bzw. an = Gast da). Alternativ schaltet der Schalter **Gast anwesend** am
Rollladen den Gast hart an. *Bei Gast* (Standard *Keine Morgenfahrt*):

- *Keine Morgenfahrt*: der Rollladen öffnet morgens nicht (auch nicht für Beschattung oder Sichtschutz);
  Schließen, Lüften und Schutzfunktionen bleiben.
- *Keine Morgen- und Abendfahrt*: der Zeitplan fährt gar nicht.
- *Nur manuelle Fahrten*: keine automatischen Fahrten außer Zwang und Schutz (Regen, Wassertropfen, Wind, Frost,
  Selbstschutz); *Nicht gefahren wegen* zeigt *Gast*.

Ist der Gast weg bzw. der Schalter aus, fährt der Rollladen sofort in seinen Zielzustand (die Morgenfahrt
wird nachgeholt). Binärsensor *Gast* je Rollladen.

## Selbstschutz

Ist der Schalter *Selbstschutz* am zentralen Gerät an (Standard aus), schließen Rollläden mit offenem oder
gekipptem Fenster, sobald niemand zu Hause ist: bei *verreist* sofort, bei *abwesend* nach der Verzögerung
(Modus *Wenn niemand zu Hause ist*). Mit *Selbstschutz schließt jeden Rollladen* auch die ohne offenes
Fenster. Der Selbstschutz geht vor Aussperrschutz und Übersteuerung. Kommt jemand heim oder wird das Fenster
geschlossen, fährt der Rollladen wieder in den Zielzustand. Binärsensor *Selbstschutz* je Rollladen.

## Beschattung

Seite *Beschattung*, Standard *aus*. Einschalten mit *Beschattung* = *Immer* (oder nur bei An-/Abwesenheit),
am besten im Profil der Fassade. Der Schalter *Beschattung* am zentralen Gerät schaltet sie für alle ab.

**Bedingungen** (nur, wenn ihr Sensor bzw. Schwellwert eingestellt ist):

| Bedingung | Beginn | Ende (Hysterese) |
|---|---|---|
| Sonnenrichtung | zwischen *von* und *bis* (Standard 105–255°, auch über Nord) | außerhalb |
| Sonnenhöhe | zwischen *ab* und *bis* (Standard 25–90°) | außerhalb |
| Helligkeit | ab *Beginn ab Helligkeit* (35000 lx), optional gemittelt | unter *Ende unter Helligkeit* (20000 lx) |
| Außentemperatur | ab 18 °C | unter 18 °C minus Hysterese (1 K) |
| Innentemperatur | ab Schwelle (leer = aus) | unter Schwelle minus Hysterese |
| Vorhersage-Temperatur | Höchstwert heute ab Schwelle (Sensor oder Tagesvorhersage der Wetter-Entität) | unter Schwelle minus Hysterese |
| Wetterlage | Zustand der Wetter-Entität in der Liste (Standard sonnig, teilweise bewölkt) | nicht in der Liste |
| Eigener Binärsensor | an | aus |

*Muss (alle)* (Standard: alle) und *Oder (mindestens eine)*: Beginn, wenn alle Muss-Bedingungen und, falls
die Oder-Liste eingestellte Bedingungen hat, eine davon erfüllt sind. Ein nicht erreichbarer Sensor startet
keine Beschattung, beendet aber auch keine.

**Intelligent** (*Beschattung Art* = *Intelligent*, Standard *Nach den Bedingungen*): beschattet nur, wenn es
warm genug ist, sonst wärmt die Sonne den Raum:

- draußen jetzt mindestens *Intelligent: ab Temperatur* (Standard 23 °C; endet erst unter diesem Wert minus
  Hysterese), oder
- heute ein Höchstwert ab dieser Temperatur vorhergesagt **und** ein Tiefstwert von mindestens *Intelligent:
  Tiefstwert mindestens* (Standard 10 °C, leer = nicht prüfen). Nach einer kalten Nacht wird also erst beschattet,
  wenn es draußen wirklich so warm ist.

Höchst- und Tiefstwert kommen aus der Tagesvorhersage der Wetter-Entität (z. B. DWD) oder aus den Sensoren
*Sensor für die Vorhersage-Temperatur* und *Sensor für den Tiefstwert* (Seite *Sensoren*). Die übrigen Bedingungen
(Sonne, Helligkeit …) gelten weiter. Gut zusammen mit *Wintersonne nutzen*. Das Attribut `smart_heat` des
Sensors *Beschattung* zeigt die Entscheidung.

**Ablauf** wie ASC: keine → *beginnt gleich* (*Wartezeit vor der Beschattung*, Standard 10 min) →
Beschattung → *endet gleich* (*Wartezeit vor dem Ende*, Standard 20 min) → keine. Verlässt die Sonne den
Bereich, endet sie sofort (abschaltbar). Geprüft wird jede Minute, nur am Tag und im Zeitfenster
*Beschattung ab/bis*. Mehrere Zeitfenster gehen mit *Beschattung nur in diesen Zeitfenstern*, z. B.
`09:00-13:00 14:00-18:00` (wie ASC_Shading_BetweenTheTime); dann gilt *ab/bis* nicht.

**Fahren**: auf *Position Beschattung* (30 %), solange *Entität für die alternative Position* an ist auf die
alternative Position. *Beschattung fährt nur nach unten* (Standard an). Am Ende fährt der Rollladen zurück in
den Zielzustand, aber nur, wenn er noch auf der Beschattungsposition steht (nicht nach einer Handfahrt oder
wenn er geschlossen ist); *Nach der Beschattung wieder öffnen* aus lässt ihn bis zum Abend stehen. Ein offenes
Fenster geht vor (Lüftungsposition).

**Hitzeschutz**: ab *Hitzeschutz ab* (Außentemperatur) wird beschattet, auch ohne Sonne, und bis zum Abend
gehalten.

**Heißer Tag** (*Heißer Tag: morgens Beschattungsposition*, Standard aus): Sagt die Vorhersage für heute
mindestens *Heißer Tag ab* (Standard 26 °C, Vorhersage-Sensor oder Tagesvorhersage der Wetter-Entität) und,
mit *nur bei sonniger Vorhersage*, eine der Wetterlagen der Beschattung voraus, fährt die Morgenfahrt nicht
ganz auf, sondern direkt auf die Beschattungsposition, sofern die Sonne das Fenster heute noch trifft
(Sonnenrichtung und Sonnenhöhe der Beschattung). Nachts fährt nichts in die Beschattung, die Wohnung kann
maximal auskühlen. Der Rollladen bleibt auf der Beschattungsposition, bis die Sonne am Fenster vorbei ist
oder die normale Beschattung des Tages endet; dann fährt er wie nach der Beschattung zurück. Der Binärsensor
*Heißer Tag* je Rollladen zeigt, ob das gerade gilt.

**Horizont**: Häuser und Bäume verdecken eine tiefe Sonne je nach Richtung unterschiedlich hoch. Drücke
den Knopf *Sonne hat das Fenster verlassen* am Rollladen in dem Moment, in dem die Sonne hinter etwas
verschwindet. Richtung und Höhe der Sonne werden dann ein Punkt des Horizonts (Feld *Horizont des Fensters*,
z. B. `200:18, 230:25`, dort auch zu bearbeiten), und die Beschattung endet sofort. Ein neuer Punkt innerhalb
von 3° ersetzt den alten. Zwischen den Punkten wird interpoliert, über die äußeren Punkte hinaus gilt ihr
Wert noch 15°. Unter dem Horizont trifft die Sonne das Fenster nicht, das gilt für Beschattung, Blendschutz
und den heißen Tag.

**Beschattung nach Sonneneinfall**: Mit *Brüstung über dem Boden* und *Fensterhöhe* (am Rollladen) und *Sonne
darf in den Raum bis* fährt die Beschattung nur so weit herunter, dass die direkte Sonne höchstens so weit über
den Boden fällt. Grundlage ist der Profilwinkel der Sonne zur *Fensterrichtung*. Hohe Sommersonne lässt den
Großteil des Fensters offen, tiefe Sonne schließt bis zur Beschattungsposition, nie tiefer. Die Position wird
auf 10 % abgerundet und ändert sich höchstens alle 15 Minuten. Mit Brüstung 90 cm, Fenster 130 cm und 2 m
gilt bei Sonne direkt vor dem Fenster: 40° Sonnenhöhe 50 %, ab 55° bleibt der Rollladen offen.

**Blendschutz** (*Blendschutz*, Standard aus): Trifft grelle Sonne das Fenster (Sonnenrichtung, Sonnenhöhe und
Horizont der Beschattung), fährt der Rollladen nach *Blendschutz nach* (5 min) auf die *Blendschutz-Position*
(40 %), unabhängig von der Temperatur, auch im Winter. Grell heißt ab *Blendschutz ab Helligkeit* (50000 lx,
Helligkeitssensor der Beschattung); ohne Helligkeitssensor entscheidet sonniges Wetter. Er endet unter
*Blendschutz endet unter Helligkeit* (35000 lx) nach *Blendschutz endet nach* (20 min), sofort, wenn die Sonne
das Fenster verlässt. Nur tagsüber und nicht, solange niemand zu Hause ist. Mit Beschattung zugleich gilt die
tiefere Position. Binärsensor *Blendschutz* je Rollladen.

**Helligkeitsschwelle je Jahreszeit** (Standard aus): Im Sommer ist es viel heller als im Winter. Mit dem
Schalter gilt *Beginn ab Helligkeit* als Schwelle im Winter. Bis zum Sommer steigt sie bis zur *Sommerschwelle*
(50000 lx). Über den Tag folgt sie einer Sinuskurve: mittags am höchsten, bei Sonnenauf- und -untergang die
*Mindestschwelle* (20000 lx). Das Ende der Beschattung behält das Verhältnis zur Startschwelle. Auf der
Südhalbkugel ist Hochsommer im Dezember.

**Tiefe Sonne**: Unter *Tiefe Sonne unter* (z. B. 15°, leer = aus) gilt die *Schwelle bei tiefer Sonne*
(3500 lx) für Beschattung und Blendschutz. Eine tiefe Abendsonne blendet, obwohl der Helligkeitssensor schon
wenig misst.

**Hitzestau-Schutz** (*Hitzestau-Schutz: mindestens offen*, leer = aus): Beschattung und Blendschutz fahren nie
tiefer als dieser Wert, z. B. 10 %. Durch die offenen Schlitze entweicht die Wärme zwischen Rollladen und
Scheibe. Nacht, Schlafen, Schutzfahrten und Handfahrten schließen weiter ganz.

**Fassadengruppe** (Profil oder Rollladen, leer = keine): Rollläden mit dem gleichen Gruppennamen fahren bei der
Beschattung alle auf die tiefste Position, die einer von ihnen gerade berechnet (Beschattungsposition, Sonne im
Raum, Blendschutz). So sieht die Fassade einheitlich aus. Endet die Beschattung bei einem Rollladen, fahren die
anderen auf ihre eigene Position zurück. Am einfachsten im Profil der Fassade eintragen.

**Wintersonne nutzen** (Standard aus): Im Winter (Binärsensor *Winter*, Tagesmittel der Außentemperatur unter
der Wintergrenze) öffnet der Rollladen, solange die Sonne hell auf das Fenster scheint (Sonnenrichtung,
Sonnenhöhe, Horizont und Helligkeit der Beschattung, ohne Helligkeitssensor sonniges Wetter). Mit
Innentemperatur-Sensor nur, solange der Raum kühler ist als *Wintersonne bis Raumtemperatur* (22 °C). Das
gilt auch, wenn der Rollladen sonst zu bliebe: ohne Morgenfahrt bei Abwesenheit oder unter der Temperaturgrenze
*Schließen unter*. Endet die Wintersonne, gilt wieder der Zielzustand. Selbstschutz, Schlafen und Sichtschutz
gehen vor.

**Niemand zu Hause**: Mit *Niemand zu Hause: Hitzegrenzen niedriger um* (Standard 0 = aus) beschattet
AutoShuttersControl früher, solange der Haus-Status abwesend oder verreist ist oder der Schalter *Urlaub* an ist.
Außentemperatur, Innentemperatur und *Hitzeschutz ab* liegen dann um den Wert niedriger. Beispiel: Hitzeschutz
ab 25 °C und 3 K, dann bei Abwesenheit ab 22 °C.

Der Sensor *Beschattung* je Rollladen zeigt den Zustand und in den Attributen alle Eingangswerte
(Sonnenrichtung, Sonnenhöhe, Helligkeit, Temperaturen, Vorhersage, Wetterlage).

## Lamellen

Seite *Lamellen*, nur bei *Rollladentyp* = Jalousie, für Rollläden mit Lamellenposition (oder eine eigene Lamellen-Entität je Rollladen).
Je Fahrt eine Lamellenstellung (offen, geschlossen, Schlafen, Lüften, Komfort, Beschattung, Sichtschutz);
leer = Lamellen bleiben. *Beschattungsstufen nach Sonnenhöhe*: bis zu 4 Stufen `Sonnenhöhe:Lamelle`, z. B.
`20:70, 35:50, 50:30`; ändert sich die Stufe während der Beschattung, werden nur die Lamellen nachgestellt.

*Reihenfolge*: Position, dann Lamellen bei Stillstand (Standard, mit Zeitlimit) oder nach der Wartezeit,
oder erst Lamellen, dann Position (Z-Wave). *Lamellen vor neuer Einstellung erst schließen* und eine eigene
*Toleranz der Lamellen* gibt es ebenfalls. Lamellen von Hand verstellen zählt als Handfahrt (nicht bei einer eigenen Lamellen-Entität).

**Lamellenwinkel nach der Sonne** (Standard aus): beim Beschatten berechnet AutoShuttersControl aus
Sonnenstand und Lamellengeometrie den Winkel, bei dem die direkte Sonne gerade draußen bleibt und möglichst
viel Licht hereinkommt, und stellt die Lamellen jede Minute in 5-%-Schritten nach. Dazu gehören
*Lamellenabstand / Lamellenbreite* (Standard 0,9), die Lamellenpositionen für *waagerecht* (100 %) und
*senkrecht* (0 %) und auf der Seite *Beschattung* die *Fensterrichtung* (leer = Mitte von *Sonnenrichtung
von/bis*). Steht die Sonne hoch oder seitlich, öffnen die Lamellen weiter, steht sie tief vor dem Fenster,
schließen sie fast. Die Stufen nach Sonnenhöhe gelten dann nicht.

**Durchsicht** (*Durchsicht nach*, leer = aus): Endet die Beschattung und läuft die *Wartezeit vor dem Ende*,
stellen sich die Lamellen nach dieser Zeit waagerecht (Lamellenposition *waagerecht*). Der Rollladen bleibt
unten, man sieht schon hinaus. Ganz geöffnet wird erst, wenn die Wartezeit vor dem Ende um ist. Beispiel:
Wartezeit 20 min, Durchsicht nach 5 min. Kommt die Sonne zurück, gehen die Lamellen wieder in die
Beschattungsstellung.

## Regen, Wind und Frost

Sensoren auf der Seite *Sensoren*: *Regensensor* (Binärsensor, an = Regen, oder Regenmenge), *Windgeschwindigkeit*
und *Außentemperatur*. Die Einstellungen stehen auf der Seite *Regen, Wind und Frost*. Alle Schutzfunktionen
haben eine Hysterese und Wartezeiten in beide Richtungen; ein nicht verfügbarer Sensor behält den letzten Zustand.

**Ohne eigenen Regensensor: DWD Precipitation.** Statt eines Regensensors geht auch eine Entität der
[DWD-Precipitation-Integration](https://github.com/steigerbalett/ha-dwd-precipitation) (Regenradar des Deutschen
Wetterdienstes) als *Regensensor*:
- *Regenwarnung Status* (Trocken / Bald / Regen, empfohlen): Regen zählt als Regen, Trocken als trocken. Ob
  schon *Bald* (Regen kommt gleich) schützt, stellst du je Schutz ein: *Schon bei „Regen bald“* beim Wassertropfenschutz
  und beim Regenschutz (Standard aus).
- *Regenwarnung* (Binärsensor): an schon bei Regen bald und bei Regen.
- *Niederschlagsintensität jetzt* (mm/h): Regen über *Regen ab*.

Das Radar wird alle 5 Minuten aktualisiert und gilt für ein Gitter von 1 km. Eine Regenwarnung für den Ort legst du
in der DWD-Integration an. Die Vorlaufzeit für *Bald* stellst du dort ein.

- **Regenschutz** (Standard an): Regnet es und ist das Fenster offen, fährt der Rollladen auf *Position
  Regenschutz* (Standard 0 %). Einmal je Regen kommt das Ereignis `autoshutterscontrol_rain_window` (und die
  Zusatzaktion *Aktion beim Regenschutz*), z. B. für eine Benachrichtigung.
  - *Regenschutz fährt* (Standard *Nur bei Regenbeginn*): Der Rollladen fährt nur, wenn das Fenster zu Beginn
    des Regens offen ist. Öffnest du das Fenster später, während es regnet (z. B. zum Lüften), bleibt der
    Rollladen, denn das ist so gewollt. Das gilt auch, wenn du das Fenster während des Regens schließt und
    wieder öffnest. Beim nächsten Regen (nach *Wartezeit nach dem Regen*) zählt wieder der Beginn. Mit
    *Immer* fährt er, sobald es regnet und das Fenster offen ist, egal in welcher Reihenfolge.
  - *Gekipptes Fenster zählt als* (Standard *Halb (50 %)*): Bei gekipptem Fenster fährt der Rollladen nur den
    halben Weg zur *Position Regenschutz* (bei 0 % also auf 50 %) und verdeckt den oberen, weiter offenen Teil.
    *Offen*: wie ein offenes Fenster. *Geschlossen*: Regenschutz nur bei ganz offenem Fenster. Der
    Regenschutz öffnet einen Rollladen nie weiter, als er ohne ihn stünde (z. B. nachts).
  - *Bei Aussperrschutz* (Standard *Aussperrschutz hat Vorrang*): Ist der Aussperrschutz aktiv (Tür oder
    Fenster offen), fährt der Regenschutz nicht. Mit *Regenschutz begrenzt* fährt er trotzdem, aber nicht
    weiter zu als *Nicht weiter zu als* (Standard 20 %), damit du nicht ganz ausgesperrt wirst.
  - *Zurück nach dem Regen* (Standard *Vorherige Position*): Ist es wieder trocken (nach *Wartezeit nach dem
    Regen*) oder das Fenster zu, fährt der Rollladen auf die Position von vor dem Regenschutz, z. B. auf die
    40 %, die du vorher von Hand eingestellt hattest.
  - Gilt inzwischen etwas anderes, fährt er stattdessen in den neuen Zielzustand. Das ist der Fall, wenn
    seitdem die Abend- oder Morgenfahrt fällig war, die Beschattung begonnen oder geendet hat, eine Übersteuerung
    begonnen oder geendet hat (auch durch eine Handfahrt während des Regens) oder sich die Positionen geändert
    haben.
  - Mit *Zielzustand* geht es immer in den aktuellen Zielzustand (Verhalten bis 0.6.0).
- **Wassertropfenschutz** (Standard aus, für Markisen): fährt bei Regen auf *Position Wassertropfenschutz*, nach *Wartezeit nach dem
  Regen* (Standard 15 min) zurück. Eine Schließfahrt der anderen Funktionen (abends, TV-Sichtschutz) fährt
  trotzdem weiter zu.
- **Windschutz** (Standard aus, für Jalousien und Markisen): ab *Wind ab* (Standard 50 km/h) auf *Position Wind*;
  endet unter Schwelle minus Hysterese (Standard 20) und nach der Wartezeit (Standard 10 min).
  *Windschutz fährt auf*: *Windschutz-Position* (Standard), *Näheres Ende*, *Immer auf* oder *Immer zu*. Mit
  den drei letzten steht der Rollladen bei Sturm nur ganz auf oder ganz zu, ein halb offener Behang fängt den
  Wind. *Näheres Ende* nimmt das Ende, das näher an dem liegt, was die anderen Funktionen gerade wollen (ab
  50 % auf, sonst zu). Ein von Hand dazwischen gefahrener Rollladen fährt gleich wieder an ein Ende.
- **Frostschutz** (Standard aus) unter *Frost unter* (Standard 2 °C): *Sanft* schließt nur bis *Position Frost*,
  *Vormittags* bzw. *Nachmittags* sperrt Fahrten bis bzw. ab 12 Uhr, *Gar nicht fahren* sperrt alles außer
  Regen, Wind und Zwang.
- **Unwetterwarnungen** (global, Gruppe *Unwetterwarnungen*): *Sturmwarnung* und *Hagelwarnung* nehmen
  Binärsensoren (an = Warnung) oder Sensoren mit Warnstufe (zählt ab *Warnung ab Stufe*, Standard 2), z. B. die
  aktuelle Warnstufe der DWD-Integration. Eine Sturmwarnung zählt für jeden Rollladen mit Windschutz wie Wind,
  schon bevor die erste Böe kommt. Bei einer Hagelwarnung schließt jeder Rollladen mit *Hagelschutz* (Standard
  an) auf die *Hagelposition* (leer = geschlossen), Markisen fahren ein; danach zurück in den Zielzustand.

- **Temperaturgrenzen** (Standard aus): *Schließen über Außentemperatur* bzw. *Schließen unter
  Außentemperatur*. Der Rollladen schließt, solange die Grenze überschritten ist, und öffnet wieder, wenn die
  Temperatur 1 °C zurück ist. Eine Übersteuerung (Handfahrt) und ein offenes Fenster (Lüften) gehen vor.
- **Winter**: Der Binärsensor *Winter* am zentralen Gerät ist an, solange das Mittel der Außentemperatur der
  letzten 24 Stunden unter *Winter unter* liegt (Standard 12 °C, 1 °C Hysterese, Attribut `mean_24h`). Als
  *Entität für das alternative Profil* eingetragen, schaltet er z. B. ein Profil *Winter* automatisch.

Wassertropfen- und Windschutz gehen vor Übersteuerung, Selbstschutz und allen Fahrplänen. *Aussperrschutz hart*
lässt auch Wassertropfen- und Windschutz warten, bis die Tür zu ist.

Am zentralen Gerät zeigen die Binärsensoren *Regen*, *Wind* und *Frost* die globalen Sensoren, je Rollladen
*Schutz: Wassertropfen*, *Schutz: Regen am Fenster*, *Schutz: Wind* und *Schutz: Frost*, was gerade wirkt.

## Sonderfunktionen

Seite *Sonderfunktionen*; Felder mit Entitäten gibt es nur am Rollladen.

- **Zwangsfunktionen**: *Zwangsweise schließen / öffnen / lüften / beschatten*, je eine Entität (Input Boolean,
  Schalter, Binärsensor). Solange an, hält der Rollladen die Position, vor allen anderen Regeln (auch bei
  Automatik aus oder Pause). Aus: zurück in den Zielzustand (*Nach einer Zwangsfunktion zurückfahren*).
- **Pause-Entität**: solange an, fährt dieser Rollladen nicht automatisch; aus: Zielzustand.
- **Pause endet nach** (Minuten, leer = bis zum Ausschalten): der Schalter *Pause* schaltet sich nach dieser Zeit
  selbst aus, danach fährt der Rollladen in seinen Zielzustand.
- **Party**: Schalter *Party* am zentralen Gerät (Standard aus). Solange an, fahren alle Rollläden mit
  *Respect Partymode* nicht automatisch (Schutzfunktionen schon); aus: Zielzustand. *Respect Partymode* ist
  eine Einstellung je Rollladen (Seite *Sonderfunktionen* und Schalter am Rollladen-Gerät); aus = der Rollladen
  fährt auch während der Party. Genauso wirkt *Respect Adventmode* für den Schalter *Advent*.
- **Advent**: Schalter *Advent* am zentralen Gerät (Standard aus). Vom 1. Advent bis 6. Januar (oder 2. Februar)
  wartet das abendliche Schließen, bis die Taste *Aufgeschobene Fahrten freigeben* oder die Aktion
  `autoshutterscontrol.release_deferred` es freigibt; die Freigabe gilt bis zum Ende des Tages.
  - Zeitraum: *Adventsmodus ab* = 1. Advent (Standard), Totensonntag (eine Woche früher) oder *Eigener Tag* mit *Eigener Beginn*, z. B. `1.12.`.
    *Adventsmodus bis* = 6. Januar (Standard), 2. Februar oder *Eigener Tag* mit *Eigenes Ende*, z. B. `24.12.`
    oder `15.1.`. Tage als TT.MM., der Zeitraum darf über den Jahreswechsel gehen.
  - Fehlt ein eigener Tag oder ist er ungültig, gilt der Standard, und unter *Reparaturen* erscheint ein Hinweis.
  - *Position im Advent* (Seite *Positionen*): Ist sie gesetzt, wartet das Schließen nicht, sondern fährt nur bis
    zu dieser Position, z. B. 30 %, damit die Lichter im Fenster zu sehen sind.
- **Im Sommer nicht schließen** (Standard aus): Zwischen *Sommer ab* und *Sommer bis* (Standard `1.5.` bis
  `30.9.`, nur global) bleibt die Abendfahrt aus, ebenso der Sichtschutz. Schutzfunktionen, Zwang, Beschattung
  und der Schlafmodus der Bewohner wirken weiter. Das Logbuch nennt den Grund „Sommer“.
- **Notfall / Rauch / Alarm** (Gruppe *Notfall / Rauch / Alarm und Panik*, nur global): zwei Arten von
  Eingängen, beide fahren alle Rollläden auf ihre *Notfall-Position* (Standard 100 % = Fluchtweg frei), Markisen
  fahren ein:
  - *Notfall-/Alarm-Eingang*, z. B. ein Input Boolean oder ein Schalter: sofort oder nach *Notfall / Alarm nach* (Standard 0 = sofort).
  - *Rauch-Eingang*, z. B. Rauchmelder, der Rauchalarm einer anderen Integration oder eine Sirene: erst wenn
    einer so lange an bleibt wie *Rauchalarm nach* (Standard 3 min); verstummt er vorher, passiert nichts.

  Das geht allem vor, auch Automatik aus, Pause, Sperre und Aussperrschutz. Mit *Notfall bleibt bis zum
  Zurücksetzen* (Standard an) bleibt der Notfall, auch wenn die Eingänge wieder aus sind, bis zum Knopf *Notfall
  zurücksetzen* am zentralen Gerät. Danach fahren alle in den Zielzustand. Binärsensor *Notfall* am zentralen
  Gerät (Attribut `pending_until`, solange eine Wartezeit läuft).
- **Panik**: *Panik-Eingang* (nur global), z. B. ein Panik-Taster (Taste, Taster-Helfer, Ereignis-Entität), ein
  Schalter oder ein Binärsensor. Alle Rollläden schließen sofort (Position geschlossen, Markisen fahren ein),
  auch bei Automatik aus, Pause oder Sperre. Nur eine offene Tür mit Aussperrschutz bleibt offen, damit niemand
  ausgesperrt wird; sie schließt, wenn die Tür zu ist. Mit *Panik bleibt bis zum Zurücksetzen* (Standard an; ein
  gedrückter Taster immer) bleibt sie bis zum Knopf *Panik zurücksetzen* am zentralen Gerät, sonst bis der
  Schalter aus ist. Danach fahren alle in den Zielzustand. Der Notfall geht der Panik vor. Binärsensor
  *Panik* am zentralen Gerät.
- **Externer Trigger**: eine beliebige Entität mit bis zu zwei Werten und je einer Position, z. B. eine
  Auswahl *Kino* → 0 %. Endet der Wert, fährt der Rollladen in den Zielzustand.
- **TV-Sichtschutz** (Rollladen, Gruppe *TV-Sichtschutz*): unter **TV-Entitäten** einen Mediaplayer (z. B. aus
  Android TV), einen Schalter, einen Binärsensor oder einen Leistungssensor in W eintragen (an ab *TV an ab
  Leistung*, Standard 20 W). Läuft ein Fernseher und ist die Helligkeit (Sensoren der Seite *Sensoren*) auf oder
  unter *TV-Sichtschutz unter Helligkeit* (Standard 1000 lx, ohne Helligkeitssensor: Sonne unter 3°), fährt der
  Rollladen auf die *TV-Position* (leer = Sichtschutzposition abends), damit niemand von außen das Bild sieht.
  Er schließt nur: Weder Beginn noch Ende des Sichtschutzes öffnen einen Rollladen, den er nicht selbst
  geschlossen (oder am Öffnen gehindert) hat; ein von Hand weiter geschlossener bleibt unten.
  Eine Schließfahrt (abends, Bewohner schlafen, Nachtposition) fährt wie gewohnt weiter zu. Der Sichtschutz bleibt, bis der Fernseher aus ist, auch
  wenn es heller wird; dann fährt der Rollladen in seinen Zielzustand (die Position davor, außer inzwischen gilt
  etwas anderes). Mit *Nach dem TV-Sichtschutz wieder hochfahren* aus fährt er dann gar nicht nach oben, sondern
  bleibt bis zur nächsten Fahrt einer anderen Funktion unten (z. B. morgens).
  Der Rollladen fährt erst, wenn ein Fernseher bei zwei Prüfungen nacheinander an ist
  (mindestens 1 Minute; ein Fernseher meldet beim Wiederverbinden oft kurz sein altes *playing*). ASC prüft jede
  Minute, ob der Fernseher noch an ist. Ist eine TV-Entität *nicht verfügbar* oder *unbekannt*, gilt ihr letzter
  bekannter Zustand (ein Fernseher meldet *aus*, bevor er aus dem Netz verschwindet; ein kurzer Netzausfall
  beendet den Sichtschutz nicht), höchstens 10 Minuten lang, danach gilt er als aus; *nicht verfügbar* startet den
  Sichtschutz nie. Ein Sichtschutz, der vor einem Neustart von Home Assistant an war, bleibt, solange die
  TV-Integration noch startet (höchstens 10 Minuten). Letzter Grund *TV-Sichtschutz*, Hinweis in der Übersicht.
- **Wecklicht** (Rollladen, Gruppe *Wecklicht*): unter **Wecker** den Sensor *Nächster Wecker* der
  Home-Assistant-App oder einen Datum/Uhrzeit-Helfer eintragen. *Öffnen vor dem Wecker* (Standard 15 min) vor
  dem Wecker öffnet der Rollladen in *Stufen* (Standard 3) bis zur *Weckposition* (leer = offen), auch wenn die
  Bewohner schlafen und in der Ruhezeit. Danach bleibt er dort bis zur Morgenfahrt (höchstens 3 Stunden). Nur
  mit eingeschaltetem Schalter *Öffnen morgens*. Letzter Grund *Wecklicht*.
- **Wackeln**: Taste *Wackeln* je Rollladen, *Alle wackeln* am zentralen Gerät, oder Aktion
  `autoshutterscontrol.wiggle`: fährt um *Wackeln um* (Standard 5 %) und nach *Wartezeit beim Wackeln* zurück.
  Zählt nicht als Handfahrt.
- **Urlaub**: Schalter *Urlaub* am zentralen Gerät (Standard aus, z. B. per Automation aus dem Kalender).
  Dann verschieben sich Morgen- und Abendfahrt jeden Tag um zufällige Minuten bis *Urlaub: Zeiten verschieben
  bis* (Standard 30), Morgen und Abend unabhängig, für jeden Rollladen anders und nach einem Neustart gleich.
  Die Verschiebung gilt nach den frühesten und spätesten Zeiten, darf diese also verlassen. Urlaub zählt
  außerdem als „niemand zu Hause“ für die Hitzegrenzen und den Blendschutz.
  **Anwesenheitssimulation** (Gruppe *Anwesenheitssimulation*, Standard aus): Im Urlaub fährt der Rollladen
  tagsüber *Simulierte Fahrten pro Tag* mal (Standard 2) für 15–45 Minuten auf eine zufällige Position
  (20–70 %) und zurück, zwischen einer Stunde nach der Morgenfahrt und einer Stunde vor der Abendfahrt. Für
  jeden Rollladen und Tag anders. Nur statt „tagsüber offen“: Beschattung, Schutz, Fenster und Sichtschutz
  gehen vor. Letzter Grund *Anwesenheitssimulation*.
- **Sperre**: Auswahl *Sperre* je Rollladen oder Aktion `autoshutterscontrol.set_lock` mit `mode` (`hold`,
  `open`, `closed`, `none`) und optional `duration` in Minuten, z. B. *Zu erzwingen* für 120 Minuten beim
  Filmabend. *Halten*: keine automatischen Fahrten außer Zwang und Schutz. *Auf/Zu erzwingen*: ganz auf bzw.
  ganz zu. Regen-, Wassertropfen-, Wind- und Frostschutz gehen vor. Die Sperre endet nach der Dauer, mit *Keine*, mit
  einer Handfahrt oder mit dem Knopf *Übersteuerung beenden*; danach fährt der Rollladen in den Zielzustand.
  Sie übersteht einen Neustart.
- **Hardware-Sperre**: Mit *Aussperrschutz hart* und einer Entität unter *Hardware-Sperre* (Schalter,
  Schloss, Input Boolean) wird der Aktor gesperrt, solange die Tür offen ist, und danach entsperrt. Schalter
  *Hardware-Sperre* am zentralen Gerät (Standard an) schaltet das ab. Statt oder zusätzlich zur Entität kann
  die *Aktion bei Hardware-Sperre* (Seite *Zusatzbedingungen und -aktionen*) sperren, mit der Variable
  `locked` (true/false), z. B. für den Sperrbefehl eines Homematic-Aktors wie ASC_LockOut_Cmd
  (inhibit, blocked, protection).

## Rollladentyp

Seite *Positionen*, *Rollladentyp* (nur am Rollladen). Der Typ bringt passende Werte mit, solange du sie am
Rollladen nicht selbst einträgst (Herkunft `type`); eine Vorlage auf der Seite *Fensterkontakte* geht vor.

| Typ | Bringt mit |
|---|---|
| Fenster (Standard) | nichts, wie eingestellt |
| Fenster EG | Selbstschutz auch bei geschlossenem Fenster |
| Dachfenster | Wassertropfenschutz an |
| Markise | siehe unten |
| Jalousie | die Seite *Lamellen* (nur bei Jalousien) |
| Tür | wie die Vorlage *Terrassentür*: Aussperrschutz, Lüften = ganz offen |
| Tür EG | wie Tür, dazu Selbstschutz auch bei geschlossener Tür |
| Vorhang | kein Regen-, Wassertropfen-, Wind-, Frost- und Selbstschutz |

Rollläden aus älteren Versionen mit eigenen Lamellen-Einstellungen werden beim Update zur Jalousie. Aus FHEM
wird `ASC_ShuttersPlace` übernommen (`EG_window` → Fenster EG, `terrace` → Tür, `awning` → Markise), ein
Rollladen mit `ASC_SlatPosCmd_SlatDevice` wird zur Jalousie.

## Markisen

Seite *Positionen*, *Rollladentyp* = **Markise** (nur am Rollladen). Bei einer Markise heißt 0 % eingefahren und
100 % ganz ausgefahren.

- Beschattung bei Tag: Die Markise fährt auf *Markise ausgefahren* (Standard 100 %). Es gelten dieselben
  Bedingungen wie bei der Beschattung der Rollläden (Sonne, Helligkeit, Temperatur, Richtung).
- Sonst und nachts fährt sie ein, ebenso bei Wind, Regen und Frost, auch während der Beschattung.
- Morgen- und Abendfahrt, Lüften, Aussperrschutz, Sichtschutz und Schließen per Entität gibt es bei Markisen
  nicht. Markisen gehören zu keiner Gruppe.

## Gruppen

Am zentralen Gerät gibt es die Cover-Entität **Alle Rollläden** und je Profil eine Cover-Entität mit dem Namen
des Profils. Damit fährst du alle Rollläden oder eine Fassade aus dem Dashboard, per Sprachassistent oder in
einer Automation. Die Position der Gruppe ist der Mittelwert.

- Jeder Befehl geht einzeln an die Rollläden der Gruppe, mit dem Mindestabstand zwischen Fahrbefehlen.
- Für die Rollläden zählt ein Befehl der Gruppe als Handfahrt.
- Der Aussperrschutz gilt weiter: Ein Rollladen vor einer offenen Tür fährt nicht herunter, das Logbuch
  vermerkt es.
- Kann ein Rollladen keine Position anfahren, fährt er ab 50 % auf und darunter zu.

## Zusatzbedingungen und -aktionen

Seite *Zusatzbedingungen und -aktionen*, mit den Editoren von Home Assistant:

- Bedingungen für alle Fahrten, fürs Öffnen, Schließen, Lüften und die Beschattung. Ist sie zur Fahrzeit
  nicht erfüllt, entfällt die Fahrt; *Zielzustand anfahren* holt sie nach. Zwang und Schutzfunktionen sind nicht
  betroffen. Eine ungültige Bedingung gilt als nicht erfüllt (Warnung im Log).
- Aktionen bei jeder Fahrt (Variablen `cover`, `position`, `reason`, `trigger`), bei einer Handfahrt
  (`position`), am Ende der Übersteuerung und beim Regenschutz.

## Mitteilungen

Global, Seite *Zusatzbedingungen und -aktionen*, Gruppe *Mitteilungen*:

- **Benachrichtigungsdienste**: die Benachrichtigungsaktionen deiner Handys, durch Komma getrennt, z. B.
  `notify.mobile_app_pixel_8, notify.mobile_app_iphone`. Die Home-Assistant-App zeigt die Nachricht mit Knöpfen.
- **Auch als Benachrichtigung in Home Assistant** (Standard aus): dieselben Nachrichten in den
  Benachrichtigungen von Home Assistant (Glocke), ohne Knöpfe; verschwinden von selbst, wenn der Anlass vorbei ist.
- Was gesendet wird (einzeln abschaltbar, Standard an):
  - **Regen bei offenem Fenster**: wenn der Regenschutz an einem offenen Fenster greift. Knopf *Schließen*
    (fährt den Rollladen auf die Position geschlossen).
  - **Rollladen hängt**: Die Fahrprüfung fand den Rollladen woanders, auch nach dem zweiten Versuch. Knöpfe
    *Nochmal fahren* (zum Ziel) und *Automatik aus* (für diesen Rollladen).
  - **Notfall und Panik**: Knöpfe *Notfall zurücksetzen* und *Panik zurücksetzen*.
  - **Sturm- und Hagelwarnung**: wenn eine Warnung beginnt (Seite *Schutz*, *Unwetterwarnungen*).
  - **Wartung fällig**: Knopf *Wartung erledigt*.

  Ein Knopf wirkt nur, solange seine Mitteilung aktuell ist (nicht mehr nach dem Ende der Ursache oder einem Neustart).

Die Texte kommen in der Sprache von Home Assistant. Ohne Benachrichtigungsdienste und ohne die Benachrichtigung
in Home Assistant wird nichts gesendet.

## Nachholen nach Neustart oder Ausfall

*Verpasste Fahrten nachholen* (Seite *Fahrverhalten*):

- *Nach einem Ausfall* (Standard): War Home Assistant aus, als eine Morgen- oder Abendfahrt fällig war, fährt
  jeder Rollladen 45 Sekunden nach dem Start in seinen Zielzustand. War der Rollladen selbst nicht erreichbar,
  wird die verpasste Fahrt nachgeholt, sobald er wieder da ist.
- *Immer nach einem Neustart*: nach jedem Start in den Zielzustand.
- *Nie*.

Nachgeholt wird mit allen Regeln (Übersteuerung, Aussperrschutz, Fenster …). Der Zustand (Übersteuerung,
erledigte Fahrten, Schutzfunktionen) liegt im Speicher von Home Assistant und überlebt jeden Neustart.

## Statistik und Wartung

- Der Diagnosesensor **Fahrten** je Rollladen zählt die Fahrten von ASC; Attribute: Fahrten heute, seit der
  letzten Wartung, Motorlaufzeit in Stunden (aus Fahrweg und Fahrzeit), letzte Wartung und letzte
  Kalibrierung.
- **Wartung nach Fahrten** (Seite *Fahrverhalten*, Gruppe *Wartung*, Standard 0 = aus): nach so vielen Fahrten
  geht der Binärsensor **Wartung fällig** an, ein Logbucheintrag und eine Mitteilung kommen (Knopf *Wartung
  erledigt*). Der Knopf **Wartung erledigt** am Rollladen zählt wieder ab 0.
- **Kalibrieren alle** (Standard 7 Tage, nur mit *Positionen über Fahrzeit*): Hat der Rollladen so lange keinen
  Endanschlag erreicht, schließt ASC ihn nachts noch einmal ganz, solange er ohnehin zu ist und zu bleiben
  soll. So stimmt die angenommene Position wieder. 0 = aus.

## Prüfung, Logbuch und Diagnose

- **Plausibilitätsprüfung**: Beim Start und nach jeder Änderung prüft AutoShuttersControl die wirksamen
  Einstellungen jedes Rollladens und meldet Fehler unter *Einstellungen → Reparaturen*, z. B. früheste Zeit nach
  der spätesten, 0:00 als späteste Schließzeit, vertauschte Schwellen, Wassertropfenschutz ohne Regensensor oder
  eingetragene Entitäten, die es nicht gibt. Ist der Fehler behoben, verschwindet der Hinweis.
- **Mindestabstand zwischen Automatikfahrten** (Seite *Fahren*, Standard 0 = aus): Nach einer Fahrt wartet die
  nächste automatische Fahrt (Zeitplan, Beschattung, Bewohner …) mindestens so viele Minuten und folgt danach, wenn
  sie dann noch gilt. Schützt den Motor bei wechselnder Bewölkung. Die Übersicht zeigt, bis wann gewartet wird.
  Schutzfunktionen (Regen, Wind, Frost, Zwang, Notfall), Fenster, Aussperrschutz und eigene Befehle warten nie.
- **Fahrt prüfen** (*Jede Fahrt prüfen*, Standard an): Nach der *Fahrzeit* plus 10 Sekunden muss der
  Rollladen auf seiner Position stehen (± Toleranz, mindestens 2 %). Fährt er noch, wird später nachgesehen.
  Steht er woanders, wird der Befehl einmal neu gesendet; kommt auch der nicht an, geht der Diagnose-Sensor
  *Hängt* an und unter *Reparaturen* erscheint ein Hinweis. Beides verschwindet bei der nächsten Fahrt, die
  ankommt. Eine Handfahrt dazwischen bricht die Prüfung ab. Nur für Rollläden mit Positionsangabe.
- **Logbuch** (*Logbuch-Einträge*, Standard an): je Fahrt ein Eintrag am Rollladen mit Grund, ebenso für
  jede bewusst unterlassene Fahrt (z. B. „fuhr nicht (Abendfahrt): Pause“) und für Handfahrten.
- Der Diagnose-Sensor **Nicht gefahren wegen** zeigt, warum die letzte Entscheidung nicht gefahren ist.
- **Diagnose** (Eintrag → drei Punkte → *Diagnose herunterladen*): je Rollladen die wirksamen Einstellungen
  und die letzten 50 Entscheidungen mit allen Eingangswerten (Lage, Wünsche, Bewohner, Fenster, Beschattung,
  Schutzfunktionen).

## Übersicht

Die Übersicht entspricht der *ASC Configuration and Information Summary* von FHEM. Es gibt sie an zwei
Stellen:

- direkt in der Integration: *Konfigurieren* → **Übersicht** (Stand beim Öffnen, zum Aktualisieren neu
  öffnen), je Rollladen ein Block, damit sie im schmalen Dialog lesbar ist;
- optional als Seite **AutoShuttersControl** in der Seitenleiste (Schalter *Übersicht in der Seitenleiste* auf
  der Seite **Übersicht**, Standard aus), als große Tabelle mit allen Spalten, aktualisiert alle 10 Sekunden. Die
  Übersicht im Dialog verlinkt dorthin.

Für Administratoren steht oben die Checkliste **Erste Schritte**: Rollläden hinzufügen, Sensoren des Hauses
(optional), erste Fahrt oder Simulation, Karte aufs Dashboard und Fensterkontakte (optional). Jeder Schritt hakt
sich selbst ab, sobald er erledigt ist, und hat einen Knopf an die richtige Stelle. *Später* klappt sie zu einem
Link zusammen, *Ausblenden* nimmt sie ganz weg. Sind alle Schritte erledigt, verschwindet sie von selbst.
Der Knopf *Erste Schritte zeigen* am zentralen Gerät holt sie jederzeit zurück.

Gezeigt werden:

- oben Sonnenrichtung und Sonnenhöhe, Vorhersage heute, Haus-Status, aktuelle Helligkeit (mit globalen
  Helligkeitssensoren), aktive Schutzfunktionen (Regen, sobald ein Rollladen Regenschutz hat, Wind, Frost) und
  alle globalen Schalter;
- je Rollladen: nächste Öffnung und nächstes Schließen, Morgens/Abends fahren nach, Bewohner auf/zu,
  Beschattung, Partymodus, Aussperrschutz, letzte Fahrt (Grund, Position, Zeit), Position und Lamellen, Ziel
  mit Grund, Nicht gefahren wegen, Beschattungszustand seit, Fenster, Bewohner sowie Hinweise wie Pause,
  Simulation, Übersteuerung bis, Ruhezeit, heißer Tag, Regen/Wassertropfen/Wind/Frost;
- **Verknüpfte Sensoren und Werte** (wie die überwachten Geräte, NOTIFYDEV, in FHEM): jede Entität aus den
  Einstellungen mit aktuellem Wert und Einheit (z. B. Helligkeitssensor 23000 lx, Regen, Wind,
  Temperaturen, Fensterkontakte, Bewohner), der Einstellung, wer sie nutzt (Global und/oder Rollläden) und
  wann sie sich zuletzt geändert hat. Der Abschnitt lässt sich mit einem Klick auf die Überschrift ein- und
  ausklappen (bei den Raum-Kacheln und in der einfachen Ansicht anfangs eingeklappt, im Browser gespeichert). Fehlt eine Entität, steht dort *fehlt*. Unten links steht der Stand, unten rechts die installierte Version von ASC. Mit *Steuern einblenden*
  werden außerdem die globalen Schalter über der Tabelle (Automatik, Wochenendzeiten, Pause, Beschattung …)
  zu Kippschaltern. Ebenfalls mit *Steuern einblenden*
  (nur Administratoren) wird die Einstellung zur Auswahl: Die Entität lässt sich in ein anderes passendes Feld
  derselben Seite verschieben (z. B. von *Kontakte offen* zu *Kontakte gekippt*) oder die Verknüpfung
  entfernen. Das gilt für alle Rollläden, Profile und die globalen Einstellungen, die sie in diesem Feld
  eingetragen haben.

Auf der Seite in der Seitenleiste öffnet ein Klick auf einen Rollladen oder eine Entität ihren Dialog.

In der einfachen Ansicht der Einstellungen ist **Raum-Kacheln** der Standard, in der Experten-Ansicht die
**Tabelle**. Oben rechts wechselt der Knopf **Experten-Ansicht** / **Einfache Ansicht** zwischen beiden (in diesem
Browser, gilt auch für *Rollläden bearbeiten*). Bei den Raum-Kacheln umschließt ein dünner Rahmen je Raum von Home Assistant (Bereich des Rollladens oder seines Geräts,
sonst *Ohne Raum*) die Rollläden des Raums, eine Kachel je Rollladen mit Bild, Position → Ziel, nächster Öffnung und nächstem Schließen,
dem Grund des Ziels und farbigen Hinweisen (z. B. *Nicht gefahren wegen*, Pause, Schutzfunktionen). Darunter
steht der **Tagesablauf** von 0 bis 24 Uhr: Nacht (dunkel), Sichtschutz (schraffiert), Sonne am Fenster (gelb,
aus Richtung und Höhengrenzen der Beschattung), die Fahrten (blau) und jetzt (rot). Fährst du mit der Maus
darüber, stehen die Uhrzeiten im Tooltip. Die **Tabelle** mit allen Spalten gibt es weiterhin.

Das **?** neben dem Namen öffnet **Warum?**: alle Funktionen, die gerade etwas wollen, mit Position und
Priorität (höchste zuerst), welche davon entscheidet und was den Rollladen zurückhält (mit *bis*).

Mit *Steuern einblenden* erscheint oben **Ansicht**: *Raum-Kacheln* oder *Tabelle*, bei den Kacheln
*Räume nebeneinander* (Standard an: die Räume füllen die Breite der Seite, die Rollläden eines Raums bleiben in
einer Reihe und brechen erst um, wenn die Seite zu schmal ist), und *Symbole in der Infoleiste* (Standard an; die Werte der Leiste mit Symbolen statt mit Namen, der Name steht im Tooltip).
Darunter stehen zwei Häkchenreihen (die Spalten nur in der Tabelle). **Leiste** wählt die Werte über der Tabelle: Außentemperatur, Wind und Regen (Standard
an), dazu auf Wunsch die Art des Tages (Arbeitstag, frei, Ferientag, Urlaub), die Saison (Winter mit
24-Stunden-Mittel, Rollläden im Alternativprofil) und die Sonnenzeiten. Außerdem gibt es Knöpfe für alle
Rollläden: *Alle zum Ziel*, *Alle Übersteuerungen beenden* (nur solange ein Rollladen von Hand
übersteuert ist), *Aufgeschobene Fahrten freigeben* (nur solange der Schalter *Advent* an ist) und *Pause 1 h*.

**Spalten** wählt, welche Spalten der Tabelle zu sehen sind (Standard: alle außer
*Partymodus*, *Bewohner* und *Tagesablauf*). Alle Auswahlen gelten für diesen Browser, *Standard* stellt sie
zurück.

Der Reiter **Sonne** zeigt einen Kompass von oben: Der äußere Kreis ist der Horizont, die Mitte senkrecht oben,
Norden oben. Die orange Linie ist die Sonnenbahn heute mit den Uhrzeiten alle zwei Stunden, der Punkt die Sonne
jetzt. Für jeden Rollladen mit Beschattung zeigt eine farbige Fläche, wo die Sonne auf das Fenster scheint
(Sonnenbereich und Höhengrenzen der Beschattung), die Linie die Fensterrichtung. *Fenster* wählt einen
Rollladen aus. So siehst du schnell, ob Sonnenbereich und Höhengrenzen passen.

Fährst du mit der Maus über Spaltenköpfe, Schalter, Felder und Knöpfe, erklärt ein Tooltip sie. Der Link
**Hilfe** oben rechts öffnet die [Hilfe](hilfe.md) mit Schritt-für-Schritt-Anleitungen auf GitHub.

### Rollläden bearbeiten

Die Seite in der Seitenleiste (einschalten mit *Übersicht in der Seitenleiste* auf der Seite *Übersicht*) hat
oben die Reiter **Übersicht**, **Global**, **Sonne** und **Rollläden bearbeiten**. Der letzte zeigt
alle Rollläden als Tabelle mit Profil und der Zahl eigener Werte.

- **Bearbeiten**: alle Seiten wie im Dialog, je Feld mit dem geerbten Wert und woher er kommt. *Global* löscht den
  eigenen Wert, *Zurück* nimmt eine Änderung zurück. Bedingungen und Aktionen bleiben im Dialog.
- **Mehrere auf einmal**: Rollläden ankreuzen → *Auswahl bearbeiten*. Gespeichert werden nur die Felder, die du
  änderst, bei jedem ausgewählten Rollladen. Felder, in denen die Rollläden verschiedene Werte haben, zeigen das.
- **Hinzufügen**: Rollläden aus Home Assistant wählen, optional mit Profil.
- **Duplizieren**: neue Rollläden mit dem Profil und den eigenen Werten eines anderen. Fensterkontakte und
  Raumsensoren werden nicht kopiert.
- **Entfernen**: nimmt Rollläden aus AutoShuttersControl heraus. Die Rollläden selbst bleiben.

Die Werte stehen danach genau dort, wo sie auch der Dialog speichert. Ändern dürfen nur Administratoren.

## Dashboard-Karte

AutoShuttersControl bringt zwei Karten mit. Sie werden automatisch geladen, ohne Eintrag unter *Ressourcen*.
Nach dem ersten Installieren lädst du die Seite im Browser einmal neu. Danach findest du sie im Dashboard unter
*Karte hinzufügen* → *Benutzerdefiniert*:

- **AutoShuttersControl**: alle oder ausgewählte Rollläden als *Raster*, *Liste* oder *Kompakt*.
- **AutoShuttersControl Rollladen**: ein Rollladen, passt in jeden Abschnitt.

Jeder Rollladen zeigt ein Fenster mit dem Behang auf der aktuellen Position, eine gestrichelte Linie am Ziel, das
Ziel mit Grund, *Nicht gefahren wegen* und die nächsten Fahrten. Darunter liegen die Knöpfe Auf, Stopp, Zu,
*Zielzustand anfahren* und *Steuerung per ASC*. Bei Übersteuerung zeigt dieser Knopf ✋. Ein Klick darauf beendet
die Übersteuerung, sonst schaltet er *Steuerung per ASC* des Rollladens. Ist der Aussperrschutz aktiv, fragt die Karte
vor dem Schließen nach. Ein Klick auf den Namen öffnet den Dialog des Rollladens.

Alles lässt sich im Karteneditor einstellen, auch als YAML:

```yaml
type: custom:autoshutterscontrol-card
title: Rollläden
layout: grid          # grid, list oder compact
covers:               # leer: alle
  - cover.wohnzimmer
  - cover.kueche
show_reason: true     # Ziel und Begründung
show_times: true      # nächste Fahrten
show_buttons: true
show_automatic: true
confirm_lockout: true # vor dem Schließen bei offener Tür fragen
```

```yaml
type: custom:autoshutterscontrol-cover-card
entity: cover.wohnzimmer
```

## Aus FHEM übernehmen

Die Namen in FHEM und in Home Assistant dürfen verschieden sein, du wählst die Zuordnung selbst. Schritt für
Schritt mit den Befehlen: [Einrichtungsanleitung](einrichtung.md#10-umstieg-von-fhem).

**Alles auf einmal**: Optionen → *Aus FHEM übernehmen*:

1. Die Ausgabe von `list -r TYPE=AutoShuttersControl` und `list -r ASC=[12]` aus der FHEM-Befehlszeile
   einfügen, die *Raw definition* der Geräte (`defmod` und `attr`, mehrere untereinander) oder die ganze
   `fhem.cfg`. Gelesen werden nur `define`-, `defmod`- und `attr`-Zeilen und davon nur die ASC-Attribute. Andere
   Attribute wie `room`, `icon`, `userattr` oder `webCmd` werden ohne Meldung übergangen.
2. Jedem FHEM-Rollladen einen Rollladen in Home Assistant zuordnen. Vorschläge kommen aus ähnlichen Namen.
3. Den FHEM-Geräten in den Attributen (Sensoren, Fensterkontakte, Bewohner) Entitäten zuordnen. Ein
   Fensterkontakt (`ASC_WindowRec`, auch mehrere) wird mit einem Binärsensor zum Kontakt „offen“, mit einer
   anderen Entität zum Fenstersensor mit Zustandstext. Steht in FHEM `ASC_WindowRec_subType threestate`,
   der Kontakt in Home Assistant ist aber nur ein Binärsensor, weist der Import darauf hin: Ein Binärsensor
   kennt kein „gekippt“. Viele Integrationen bieten dafür zusätzlich einen Sensor mit Zustandstext an.
4. Die Übersicht zeigt, was übernommen wird und was nicht übertragbar ist (Perl-Code, unbekannte Attribute).
   Jeder Wert hat ein Häkchen (am Anfang alle an); ohne Häkchen wird er nicht übernommen. Das gilt auch beim
   Import für einen einzelnen Rollladen.
   Schon eingerichtete Rollläden bleiben unverändert, außer *Schon eingerichtete Rollläden mit den FHEM-Werten
   aktualisieren* ist an. Absenden legt die Rollläden an und speichert die globalen Einstellungen.

Übernommen werden die Attribute des ASC-Geräts als globale Einstellungen und die der Rollläden je Rollladen.
`ASC_autoShuttersControlMorning`, `…Evening` und `…Comfort` schalten die Schalter *Öffnen morgens*, *Schließen abends* und
*Komfort* am zentralen Gerät. `ASC_ShuttersPlace terrace` setzt die Vorlage *Terrassentür*, `awning` die Art
*Markise*.
Werte, die alle Rollläden gleich haben, wandern in die globalen Einstellungen; Werte, die nur den Standard
wiederholen, entfallen.

**Ein Rollladen**: am Rollladen *Neu konfigurieren* → *Aus FHEM übernehmen*. Die Ausgabe von
`list -r <Name in FHEM>` oder die *Raw definition* des Geräts einfügen. Stehen mehrere Rollläden im Text, wählst du einen aus. Danach seine Geräte
zuordnen; die Liste zeigt jeden Wert, der übernommen wird. Werte, die der Rollladen ohnehin erbt, bleiben
geerbt. *Bisherige eigene Werte dieses Rollladens vorher löschen* fängt neu an. Mit *Absenden* ist es
gespeichert.

## Exportieren und importieren

Optionen → *Exportieren* zeigt alle Einstellungen als Text (YAML): global, alle Profile und alle Rollläden mit
Profilzuordnung. Markieren, kopieren und z. B. als Datei sichern. Optionen → *Importieren* liest so einen Text
wieder ein, auch in einer anderen Installation:

- Profile werden über den Namen zugeordnet, Rollläden über ihre Entität. Fehlende Profile werden angelegt,
  fehlende Rollläden auch, wenn es die Entität gibt.
- *Ersetzen statt ergänzen* aus: nur die Werte aus dem Text werden gesetzt, alles andere bleibt. An: was im Text
  nicht steht, geht auf Standard bzw. Erben zurück.
- Unbekannte Felder und Werte außerhalb der Grenzen werden nicht übernommen und vorher angezeigt.

Am Profil oder Rollladen gibt es unter *Neu konfigurieren* ebenfalls *Exportieren* und *Importieren*, nur für
diesen einen. So lassen sich die Werte eines Rollladens auf einen anderen übertragen. Ein Export von allem geht
hier auch, genommen wird der Eintrag mit dieser Entität oder diesem Namen. Gespeichert wird mit *Absenden*.

## Manuelle Übersteuerung

Eine Fahrt, die nicht von AutoShuttersControl kommt (App, Taster, Wandschalter, andere Automation), startet
eine manuelle Übersteuerung. Eigene Fahrten erkennt AutoShuttersControl am Context von Home Assistant;
Positionsmeldungen während der *Fahrzeit* nach dem eigenen Befehl zählen ebenfalls als eigene Fahrt. Bis zur
dreifachen Fahrzeit (mindestens 3 Minuten) gilt das auch für Meldungen, solange der Rollladen noch auf dem Weg
zum Ziel fährt, und für die Meldung, mit der er am Ziel ankommt (bis 5 % daneben). So werden langsame
Rollläden und verzögerte Meldungen von Shelly oder Homematic nicht zur Handfahrt. Bleibt er unterwegs stehen
oder fährt zurück, ist es eine Handfahrt. Warum eine Handfahrt erkannt wurde, zeigt das Attribut `detail`
des Sensors *Letzter Fahrgrund*: Position, vorherige Position, Ziel und Start der letzten eigenen Fahrt,
Sekunden seit dieser Fahrt und ob ein Benutzer sie ausgelöst hat.

- *Gesperrt während der Übersteuerung*: welche Fahrten warten (Standard: Lüften und Beschattung, wie ASC).
- *Die Übersteuerung endet*: nach einer Dauer (Standard 20 min), zu einer festen Uhrzeit, bei der nächsten
  geplanten Fahrt oder nur von Hand (Knopf *Übersteuerung beenden*).
- *Öffnen von Hand zählt als Morgenfahrt*: zwischen frühester Öffnung und geplanter Zeit von Hand geöffnet,
  dann an diesem Tag keine zweite Morgenfahrt. Abends genauso.
- *Handfahrt auf bekannte Position lässt Automatik an* (Standard aus): Endet eine Handfahrt auf *Position offen*,
  *geschlossen*, *Beschattung*, *Schlafen* oder der *Nachtposition* (± Toleranz, mindestens 2 %), gibt es keine
  Übersteuerung. Das Logbuch vermerkt es. Gut für Taster, die nur ganz auf oder ganz zu fahren.

Wie ASC_blockAscDrivesAfterManual: unter *Gesperrt während der Übersteuerung* alles ankreuzen (Öffnen,
Schließen, Lüften, Beschattung), *Die Übersteuerung endet* = nach einer Dauer mit den gewünschten Minuten und
*Handfahrt auf bekannte Position lässt Automatik an* einschalten. Der Import aus FHEM stellt das so ein.

## Regeln

- *Öffnen fährt nie nach unten*, *Schließen fährt nie nach oben* (Richtungsregel von ASC).
- Toleranz: so nah an einer Position gilt sie als erreicht; es wird nicht gefahren.
- Verzögerung: feste plus zufällige Sekunden vor einer geplanten Fahrt (FHEM `ASC_Drive_DelayStart` und
  `ASC_Drive_Delay`, global `ASC_shuttersDriveDelay`).
- *Gestaffelt fahren* (nur global, Standard 0): Rollläden, die zur gleichen Zeit fahren sollen, starten
  nacheinander im eingestellten Abstand in Sekunden (Funk, Strom). Zwang, Wassertropfen-, Wind- und Regenschutz
  fahren immer sofort.
- *Mindestabstand zwischen Fahrbefehlen* (nur global, Standard 0 = aus): zwischen zwei Befehlen an irgendeinen
  Rollladen liegen mindestens so viele Sekunden, auch bei Gruppen und Schutzfahrten. Hilft bei Funk wie
  Homematic oder Somfy, wenn viele Befehle auf einmal verloren gehen.
- *Ruhezeit von/bis* (Seite *Fahrverhalten*, feste Zeit oder aus einem `input_datetime`/einer Zeit-Entität,
  auch über Mitternacht): keine automatischen Fahrten, außer Zwang, Regen-, Wassertropfen-, Wind-, Frostschutz und
  Selbstschutz. *Lüften in der Ruhezeit* (Standard an) lässt ein geöffnetes Fenster weiter auf die
  Lüftungsposition fahren. Am Ende der Ruhezeit fährt der Rollladen in seinen Zielzustand. Binärsensor
  *Ruhezeit* je Rollladen.
- *Simulation* (Schalter am zentralen Gerät für alle, am Rollladen für einen): AutoShuttersControl
  entscheidet und protokolliert alles wie sonst, fährt aber nicht („würde auf 30 % fahren (Beschattung),
  Simulation“ im Logbuch, Ereignis `autoshutterscontrol_drive` mit `simulation: true`). Der Diagnose-Sensor
  *Simulierte Fahrt* zeigt die letzte. Aktionen von Hand (`autoshutterscontrol.drive`) fahren weiter.
- *Zwischenpositionen über die Fahrzeit* (Standard aus): für Rollläden ohne Positionsrückmeldung, die nur Auf,
  Zu und Stopp kennen (z. B. Somfy RTS, einfache Relais). Bisher fuhren sie bei einer Zwischenposition ganz auf
  oder zu. Mit dem Schalter fährt der Rollladen in die richtige Richtung und stoppt nach der passenden Zeit:
  Weg in Prozent mal *Fahrzeit ganz hoch* bzw. *Fahrzeit ganz runter* (leer = *Fahrzeit*). Die Position merkt sich
  AutoShuttersControl. Nach einer Handfahrt ist sie unbekannt, der Rollladen gilt dann wieder als ganz offen oder
  zu. Die Fahrzeiten möglichst genau messen.

## Entitäten

Die Namen sind kurz und nach Themen gebaut (*Öffnen …* vor *Schließen …*, *Position …*, *Schutz: …*, *Wetter: …*,
*Sonne: …*), denn Home Assistant sortiert die Entitäten eines Geräts alphabetisch und kürzt lange Namen.

**Zentrales Gerät**: Schalter Automatik, Öffnen morgens, Schließen abends, Fahrtzeiten am Wochenende und Feiertag,
Pause (danach nachfahren), Simulation (nur protokollieren), Komfort, Beschattung, Selbstschutz, Party, Advent,
Hardware-Sperre, Urlaub; Sensor Haus-Status; Binärsensoren Wetter: Regen, Wetter: Wind, Wetter: Frost,
Wetter: Winter, Notfall, Panik; Cover *Alle Rollläden* und je Profil eine Gruppe; Diagnose: Sensoren Sonne: Richtung,
Sonne: Höhe (aus dem Standort von Home Assistant berechnet), Wetter: Höchstwert heute (Vorhersage) (globaler
Vorhersage-Sensor oder Tagesvorhersage der globalen Wetter-Entität), Binärsensoren Wetter: sonnig (Wetterlage
jetzt in der Liste der Beschattung) und Wetter: heißer Tag (Vorhersage) (ab *Heißer Tag ab*); Knöpfe Zeiten neu
berechnen, Alle Rollläden in den Zielzustand, Alle wackeln, Aufgeschobene Fahrten freigeben, Notfall
zurücksetzen, Panik zurücksetzen, Erste Schritte zeigen.

Die Entitäten eines Rollladens stehen auf dem Gerät des echten Rollladens (z. B. dem Shelly- oder
Homematic-Aktor), so wie bei den Helfern von Home Assistant. Hat der Rollladen kein Gerät (z. B. ein
Template-Cover), bekommt er ein eigenes Gerät „ASC ‹Name›“ unter dem zentralen Gerät.

**Je Rollladen**:
- Steuerelemente: Schalter *Steuerung per ASC* (aus = ASC fährt diesen Rollladen nicht, nur Zwang und Notfall);
  Knöpfe Zielzustand anfahren, Übersteuerung beenden, Wackeln und Sonne hat das Fenster verlassen.
- Konfiguration: Schalter Pause (danach nachfahren), Simulation (nur protokollieren) und Gast anwesend; Auswahl
  Sperre.
- **Alle Einstellungen als Entitäten** (nur mit *Einstellungen als Entitäten*, Einstellungen, Seite *Übersicht*,
  Standard aus; aus hat ein Rollladen rund 240 Entitäten und 13 Untergeräte weniger, Integrationsseite, Start von
  Home Assistant und Recorder bleiben leicht, und eingestellt wird im Dialog und auf der Übersichtsseite): Sie
  stehen auf je einem Untergerät pro Seite des Rollladen-Dialogs, z. B.
  „Wohnzimmer · Beschattung“ oder „Wohnzimmer · Fensterkontakte“. Du findest sie auf der Geräteseite des
  Rollladens unter *Verbundene Geräte*. Jedes Untergerät hat den Knopf *Auf geerbte Werte zurücksetzen* für die
  Werte dieser Seite. Nur Felder, die Entitäten, Bedingungen oder Aktionen auswählen, gibt es weiterhin nur im
  Dialog *Rollläden bearbeiten*.
- Zahlen, Zeiten und Texte zeigen den wirksamen Wert: ist am Rollladen nichts eingetragen, den aus dem Profil
  oder den globalen Einstellungen (Attribut `source`). Ein Wert, den du hier setzt, gilt nur für diesen
  Rollladen. Ein leeres Textfeld nimmt wieder den geerbten Wert.
- Sensoren: Binärsensoren Tag, Manuelle Übersteuerung, Selbstschutz, Schutz: Wassertropfen, Schutz: Regen am Fenster,
  Schutz: Wind, Schutz: Frost, Zwangsfunktion, Heißer Tag, Ruhezeit, Gast, Blendschutz und (Diagnose) Hängt.
  Sensoren Nächstes Öffnen, Nächstes Schließen, Nächster Sichtschutz, Letzter Fahrgrund, Zielzustand,
  Nicht gefahren wegen, Fenster, Bewohner, Beschattung, Simulierte Fahrt.

**Nur für die Fehlersuche** (standardmäßig aus, unter *Entitäten* des Geräts einschalten): je Rollladen
*Zielzustand*, *Nicht gefahren wegen*, *Beschattung* und *Simulierte Fahrt*; am zentralen Gerät *Sonne: Richtung*,
*Sonne: Höhe*, *Wetter: Höchstwert heute*, *Wetter: sonnig* und *Wetter: heißer Tag*. Sie ändern sich oft und
füllen sonst Datenbank und Verlauf; AutoShuttersControl rechnet intern trotzdem mit allen Werten. Beim Update auf
0.12.4 werden sie einmal ausgeschaltet. Schnell wechselnde Attribute (Sonnenstand, Messwerte, `effective_config`)
werden nicht im Verlauf gespeichert.

**Pause (danach nachfahren)**: es wird nicht gefahren, der Zielzustand läuft mit; endet die Pause, fährt der
Rollladen ihn an. Mit *Pause endet nach* (Seite *Sonderfunktionen*, global, im Profil oder am Rollladen) schaltet
sich die Pause nach dieser Zeit selbst aus; das Attribut `until` des Schalters zeigt, wann.
**Simulation (nur protokollieren)**: ASC entscheidet und protokolliert wie sonst, fährt aber nicht (siehe
*Sonderfunktionen*).
Automatik bzw. *Steuerung per ASC* aus: es wird nicht gefahren, und beim Einschalten passiert nichts.

**Link zu den Einstellungen**: In der Geräteinfo des zentralen Geräts öffnet der Link die Seite
AutoShuttersControl. An den Einstellungs-Geräten eines Rollladens (z. B. „Wohnzimmer · Beschattung“) und an
seinem eigenen ASC-Gerät öffnet er *Rollläden bearbeiten* direkt mit diesem Rollladen, auch wenn die Seite nicht in
der Seitenleiste steht (nur für Administratoren). Das Gerät des echten Rollladens gehört zu seiner eigenen
Integration (z. B. Shelly) und bleibt unverändert. Dort erscheint AutoShuttersControl nicht als zweite Integration,
denn ein Gerät gehört in Home Assistant nur zu einer Integration.

## Aktionen

| Aktion | Zweck |
|---|---|
| `autoshutterscontrol.drive` | Auf eine Position oder eine benannte Position (`open`, `closed`, …) fahren. |
| `autoshutterscontrol.apply_target` | Mit allen Regeln in den aktuellen Zielzustand fahren. |
| `autoshutterscontrol.recalculate` | Fahrzeiten neu berechnen. |
| `autoshutterscontrol.clear_override` | Manuelle Übersteuerung beenden. |
| `autoshutterscontrol.set_option` | Eine Einstellung von Rollläden oder einem Profil setzen; ohne Wert erbt sie wieder. |
| `autoshutterscontrol.wiggle` | Rollläden ein Stück und zurück fahren (Funktionsprüfung). |
| `autoshutterscontrol.release_deferred` | Advent: das heute aufgeschobene Schließen jetzt fahren. |
| `autoshutterscontrol.set_lock` | Rollläden sperren (`hold`, `open`, `closed`), optional für `duration` Minuten; `none` beendet. |

Alle Aktionen nehmen `entity_id` (die gesteuerten Rollläden) und/oder `profile` (Name); leer heißt alle.

Ereignisse: `autoshutterscontrol_drive` (jede Fahrt, mit `reason` und `trigger`) und
`autoshutterscontrol_manual` (Handfahrt erkannt) und `autoshutterscontrol_rain_window` (Regen bei offenem
Fenster, mit `window`, `position`, `driven`, `blocked_by`).

## Häufige Fragen

**Warum fährt ein Rollladen nicht?** Sensor *Nicht gefahren wegen* und das Logbuch am Rollladen zeigen den
Grund. Der Sensor *Zielzustand* zeigt, was gerade gelten würde, und in `effective_config`, woher jeder Wert kommt.

**Der Rollladen fährt nach einer Handfahrt nicht mehr automatisch.** Das ist die manuelle Übersteuerung. Sie
endet nach der eingestellten Zeit oder mit der Taste *Übersteuerung beenden*.

**Kann ich AutoShuttersControl kurz abschalten?** Schalter *Pause (danach nachfahren)* (Zielzustand läuft mit
und wird danach angefahren, mit *Pause endet nach* auch für eine feste Zeit) oder *Automatik* am zentralen Gerät bzw. *Steuerung per ASC* am Rollladen (nichts passiert, auch
nicht beim Einschalten).

**Brauche ich Profile?** Nein. Sie sparen Arbeit, wenn mehrere Rollläden dieselben Abweichungen haben,
z. B. eine Fassade für die Beschattung.

**Laufen FHEM und Home Assistant parallel?** Ja, aber steuere einen Rollladen nur von einer Seite. Sonst
erkennt jede Seite die Fahrten der anderen als Handfahrt.

## Übersetzen

Jede Sprache ist eine Datei in `custom_components/autoshutterscontrol/translations/`. Feldtexte stehen einmal
in `options.step.<Bereich>`; `python script/expand_translations.py` kopiert sie in die Seiten von Profil und
Rollladen. Pull Requests mit neuen Sprachen sind willkommen; Anleitung: [translating.md](../en/translating.md).

## Dank

AutoShuttersControl for HA (ASC) baut die Funktionen des FHEM-Moduls AutoShuttersControl nach. Großer Dank an seinen Autor **CoolTux**:

> AutoShuttersControl für FHEM
>
> (c) 2018-2026 Copyright: Marko Oldenburg (fhemdevelopment at cooltux dot net)

Aus dem FHEM-Modul übernommen, besonderer Dank geht an:

- Bernd (Cluni): this module is based on the logic of his script "Rollladensteuerung für HM/ROLLO inkl. Abschattung und Komfortfunktionen in Perl" ([FHEM forum](https://forum.fhem.de/index.php/topic,73964.0.html))
- Beta-User for many tests, many suggestions and good discussions
- pc1246 write english commandref
- FunkOdyssey commandref style
- sledge fix many typo in commandref
- many User that use with modul and report bugs
- Christoph (christoph.kaiser.in) Patch that expand RegEx for Window Events
- Julian (Loredo) expand Residents Events for new Residents functions
- Christoph (Christoph Morrison) for fix Commandref, many suggestions and good discussions

Das FHEM-Modul entstand im FHEM-Forum. Dank an alle, die dort getestet, Fehler gemeldet und Ideen beigetragen haben,
u. a. Karflyer (Tageshöchsttemperatur aus der Vorhersage), enno (Temperatur für die Beschattung), hexenmeister
(Position nach Sonnenstand), Papaloewe, dk3572, moonsorrox und eurofinder, sowie Beta-User für das CommandTemplate
([Forum](https://forum.fhem.de/index.php/topic,123659.0.html)). Die Threads:

- [Betatester für neues Modul AutoShuttersControl gesucht!](https://forum.fhem.de/index.php?msg=845404) (ab September 2018)
- [Neues Modul zum automatisierten steuern von Rolläden](https://forum.fhem.de/index.php?msg=858357) (ab Oktober 2018)
- [Rolllos automatisiert steuern – Version 0.8.x](https://forum.fhem.de/index.php/topic,105390.msg1030321.html)
- [Rolllos automatisiert steuern – Version 0.10](https://forum.fhem.de/index.php/topic,112325.msg1067845.html)

### Ideengeber

Aus diesen Projekten stammen Ideen für weitere Funktionen. Code wurde aus keinem davon übernommen.

| Projekt | Lizenz | Ideen für |
|---|---|---|
| Blueprint [Cover Control Automation (CCA)](https://community.home-assistant.io/t/cover-control-automation-cca-a-comprehensive-and-highly-configurable-roller-blind-blueprint/680539) | – | Liste der Funktionen beim Neuaufbau (z. B. alternatives Profil, Zwangsfunktionen) |
| [helgeklein/ha-smart-cover-automation](https://github.com/helgeklein/ha-smart-cover-automation) | MIT | Simulation, versetzte Fahrten, automatischer Lamellenwinkel, Ruhezeiten, heißer Tag, Zeit aus Entität, Diagnose-Sensoren (0.7.3) |
| [abroeders/smart-shutter-control](https://github.com/abroeders/smart-shutter-control) | Apache-2.0 | Fahrt prüfen, Horizont-Punkte, Beschattungstiefe aus der Fenstergeometrie, Blendschutz, Temperaturgrenzen, Winter, Urlaubsversatz, Sperre mit Dauer, Sturm-Endlagen (0.9.0) |
| [Fab29-690/ha-shutter-captain](https://github.com/Fab29-690/ha-shutter-captain), nach dem Vorbild von [ioBroker shuttercontrol](https://github.com/simatec/ioBroker.shuttercontrol) | GPL-3.0 | Befehlsabstand, Gruppen-Rollläden, Notfall-Eingang, Tür- und Fenster-Vorlagen, Nachtposition, Golden Hour, Dashboard-Karte, Markisen (0.10.0) |
| [Mikasmarthome/SmartShading](https://github.com/Mikasmarthome/SmartShading) | MIT | jahreszeitliche Lux-Schwelle, tiefe Sonne, Export/Import, Hitzestau-Schutz, Fassadengruppen (0.11.0) |
| [starwarsfan/shadow-control](https://github.com/starwarsfan/shadow-control) | MIT | Durchsicht-Stufe am Beschattungsende, Wintersonne, Zwischenpositionen über die Fahrzeit (0.11.0) |
| [basbruss/adaptive-cover](https://github.com/basbruss/adaptive-cover) | MIT | Mindestabstand zwischen Automatikfahrten, Strahlungssensor in W/m² (1.1.1) |

### Grundlagen

- Das Icon nutzt einen Rollladen aus dem OpenAutomation-Iconset (CC BY-SA 3.0 DE) und das FHEM-Logo, Details in
  [NOTICE.md](../../NOTICE.md).
- [Home Assistant](https://www.home-assistant.io/) und die Bibliothek [astral](https://github.com/sffjunkie/astral)
  (Simon Kennedy) für die Sonnenstände.
