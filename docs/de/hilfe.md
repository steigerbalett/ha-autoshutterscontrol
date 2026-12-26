# Hilfe

Hier findest du Schritt-für-Schritt-Anleitungen für AutoShuttersControl (ASC). Die Seite *AutoShuttersControl*
in der Seitenleiste von Home Assistant verlinkt oben rechts mit **Hilfe** hierher.

**Anleitungen**

- [Erste Schritte](erste-schritte.md): installieren, hinzufügen, erste Rollläden, in 5 Minuten.
- [Einrichtung Schritt für Schritt](einrichtung.md): von der Installation bis zu Profilen, Rezepten für
  typische Räume und dem Umstieg von FHEM.
- [Bedienungsanleitung](bedienung.md): für alle im Haushalt. Was die Rollläden von selbst tun, wie man sie von
  Hand fährt, warum ein Rollladen (nicht) fährt.
- [Dokumentation](README.md): alle Einstellungen im Detail.

**Wie mache ich …?**

1. [Wo ändere ich Einstellungen?](#1-wo-ändere-ich-einstellungen)
2. [Mehrere Rollläden auf einmal ändern](#2-mehrere-rollläden-auf-einmal-ändern)
3. [Einen eigenen Wert wieder entfernen](#3-einen-eigenen-wert-wieder-entfernen)
4. [Regenschutz: Rollladen bei Regen und offenem Fenster schließen](#4-regenschutz-rollladen-bei-regen-und-offenem-fenster-schließen)
5. [Regenradar des DWD statt eines Regensensors](#5-regenradar-des-dwd-statt-eines-regensensors)
6. [Aussperrschutz an der Terrassentür](#6-aussperrschutz-an-der-terrassentür)
7. [Beschattung einrichten](#7-beschattung-einrichten)
8. [Herausfinden, warum ein Rollladen (nicht) fährt](#8-herausfinden-warum-ein-rollladen-nicht-fährt)
9. [Debug-Log: Fehler nachverfolgen](#9-debug-log-fehler-nachverfolgen)
10. [TV-Sichtschutz: Niemand sieht von außen das Fernsehbild](#10-tv-sichtschutz-niemand-sieht-von-außen-das-fernsehbild)
11. [Notfall / Rauch / Alarm und Panik](#11-notfall--rauch--alarm-und-panik)
12. [Wecklicht: Rollladen öffnet vor dem Handy-Wecker](#12-wecklicht-rollladen-öffnet-vor-dem-handy-wecker)
13. [Sturm- und Hagelwarnung des Wetterdienstes](#13-sturm--und-hagelwarnung-des-wetterdienstes)
14. [Rollläden per Sprache steuern (Assist, Alexa, Google)](#14-rollläden-per-sprache-steuern-assist-alexa-google)
15. [Mitteilungen aufs Handy mit Knöpfen](#15-mitteilungen-aufs-handy-mit-knöpfen)
16. [Urlaub: Anwesenheit vortäuschen](#16-urlaub-anwesenheit-vortäuschen)
17. [Wartung und Fahrten im Blick](#17-wartung-und-fahrten-im-blick)
18. [Integrationsseite langsam: weniger Entitäten](#18-integrationsseite-langsam-weniger-entitäten)

Fahre mit der Maus über Felder, Spaltenköpfe, Schalter und Knöpfe: Ein Tooltip erklärt sie.

## 1. Wo ändere ich Einstellungen?

Jeder Wert gilt in dieser Reihenfolge: **Rollladen → Profil → global → Standard**. Ein leeres Feld übernimmt
den Wert der nächsten Ebene.

- **Global** (für alle Rollläden): Seite *AutoShuttersControl*, Reiter *Global*, Knopf *Bearbeiten*. Oder
  *Einstellungen → Geräte & Dienste → AutoShuttersControl → Konfigurieren*.
- **Profil** (für eine Gruppe, z. B. „Südseite“): Reiter *Rollläden bearbeiten*, unten bei den Profilen.
- **Rollladen**: Reiter *Rollläden bearbeiten*, Name des Rollladens anklicken.

Die Einstellungen sind auf Seiten verteilt (Zeitplan, Sensoren, Fensterkontakte, Beschattung, Regen, Wind und
Frost …). Unter jedem Feld steht, was es tut. Änderungen gelten erst nach **Speichern**.

Du findest eine Einstellung nicht? Am Anfang zeigt ASC nur die wichtigsten. Schalte die **Experten-Ansicht**
ein: im Dialog mit dem Menüpunkt *Experten-Ansicht einschalten*, im Reiter *Rollläden bearbeiten* mit dem
Knopf *Experten-Ansicht*. Auch *Exportieren*, *Importieren* und *Felder auf Standard zurücksetzen* stehen nur in
der Experten-Ansicht im Menü.

## 2. Mehrere Rollläden auf einmal ändern

1. Reiter *Rollläden bearbeiten* öffnen.
2. Die Rollläden links ankreuzen.
3. **Auswahl bearbeiten** klicken.
4. Den Wert ändern, z. B. auf der Seite *Sichtschutz*. Felder, in denen die Rollläden verschiedene Werte haben,
   zeigen *verschiedene Werte*. Sie bleiben so, solange du sie nicht änderst.
5. **Speichern**.

## 3. Einen eigenen Wert wieder entfernen

- Zahlen- und Zeitfelder: das Feld leeren.
- Auswahlfelder: den Eintrag mit der Klammer wählen, z. B. *an (Standard)* oder *aus (global)*. Die Klammer
  zeigt, woher der Wert kommt.
- Oder neben dem Feld auf **Global** bzw. **Standard** klicken.

Danach **Speichern**. Der Rollladen übernimmt wieder den Wert von Profil, global oder Standard.

## 4. Regenschutz: Rollladen bei Regen und offenem Fenster schließen

Der Regenschutz ist von Anfang an an. Er braucht einen Regensensor und einen Fensterkontakt.

1. Global, Seite *Sensoren*: den **Regensensor** wählen (Binärsensor, Regenmenge oder das DWD-Regenradar, siehe
   [5](#5-regenradar-des-dwd-statt-eines-regensensors)).
2. Am Rollladen, Seite *Fensterkontakte*: den **Fensterkontakt** eintragen.
3. Seite *Regen, Wind und Frost*, ganz oben. In der einfachen Ansicht steht dort nur der Schalter; die Felder
   darunter zeigt die Experten-Ansicht (siehe [1](#1-wo-ändere-ich-einstellungen)):
   - **Regenschutz fährt**: *Nur bei Regenbeginn* (Standard) schließt nur, wenn das Fenster offen ist, wenn der
     Regen beginnt. Öffnest du es während des Regens zum Lüften, bleibt der Rollladen offen. *Immer* schließt bei
     jedem offenen Fenster, solange es regnet.
   - **Gekipptes Fenster zählt als**: *Halb (50 %)* (Standard: nur den halben Weg, verdeckt den oberen, weiter
     offenen Teil), *Offen* oder *Geschlossen*.
   - **Bei Aussperrschutz**: *Aussperrschutz hat Vorrang* (Standard: an einer offenen Tür fährt nichts) oder
     *Regenschutz begrenzt* (fährt, aber nicht weiter zu als *Nicht weiter zu als*, Standard 20 %).
   - **Position Regenschutz** (Seite *Positionen*): wohin er fährt, Standard 0 % = zu.
   - **Zurück nach dem Regen**: *Vorherige Position* (Standard) oder *Zielzustand*.
   - **Wartezeit nach dem Regen** (Gruppe *Experten*): so lange muss der Regensensor trocken melden, bis der
     Regen als vorbei gilt (Standard 15 min). Öffnest du das Fenster danach, zählt neuer Regen als
     Regenbeginn, und der Rollladen fährt. Meldet dein Sensor in Regenpausen kurz „trocken“, erhöhe den Wert.
4. **Speichern**.

## 5. Regenradar des DWD statt eines Regensensors

Ohne eigenen Regensensor nimmst du das Regenradar des Deutschen Wetterdienstes:

1. Die Integration [DWD Precipitation](https://github.com/steigerbalett/ha-dwd-precipitation) installieren und
   deinen Ort hinzufügen.
2. Dort eine **Regenwarnung** anlegen, z. B. „Fenster“. Die Vorlaufzeit für „Bald“ stellst du dort ein.
3. In ASC global, Seite *Sensoren*: als **Regensensor** die Entität *… Regenwarnung Status* wählen.
4. Seite *Regen, Wind und Frost*: Soll schon bei „Regen bald“ gefahren werden, **Schon bei „Regen bald“**
   (Experten-Ansicht) einschalten, beim Wassertropfenschutz und/oder beim Regenschutz.
5. **Speichern**.

## 6. Aussperrschutz an der Terrassentür

1. Am Rollladen, Seite *Fensterkontakte*: den **Türkontakt** eintragen.
2. **Aussperrschutz** wählen: *Weich* (schließt nicht, solange die Tür offen ist) oder *Hart* (zusätzlich wird
   der Aktor gesperrt, mit einer Entität unter *Hardware-Sperre*).
3. **Speichern**.

Der Regenschutz fährt bei offener Tür nur, wenn du das unter *Bei Aussperrschutz* erlaubst (siehe
[4](#4-regenschutz-rollladen-bei-regen-und-offenem-fenster-schließen)). Wassertropfen- und Windschutz fahren
auch bei offener Tür, außer bei Aussperrschutz *Hart*.

## 7. Beschattung einrichten

1. Global, Seite *Sensoren*: **Helligkeitssensoren** und **Außentemperatur** wählen.
2. Am Rollladen (oder im Profil), Seite *Beschattung*: **Beschattung** auf *Immer*, *Nur wenn jemand zu Hause ist* oder *Nur wenn
   niemand zu Hause ist* stellen und die **Fensterrichtung** eintragen.
3. Schwellen prüfen (Helligkeit, Temperatur, Sonnenhöhe). Die Übersicht zeigt in der Spalte *Beschattung Info*,
   ob die Sonne auf das Fenster scheint und welche Helligkeit gerade gilt.
4. **Speichern**.

Mehr dazu im Rezept [Südseite](einrichtung.md#südseite-beschattung-bei-sonne-und-wärme).

## 8. Herausfinden, warum ein Rollladen (nicht) fährt

1. Seite *AutoShuttersControl*, Reiter *Übersicht*.
2. Am schnellsten: das **?** neben dem Namen des Rollladens. Es zeigt alle Funktionen, die gerade etwas wollen
   (höchste Priorität zuerst), welche davon entscheidet und was den Rollladen zurückhält.
3. In der Kachel bzw. der Zeile des Rollladens:
   - **Ziel**: wo ASC ihn haben will, darunter der Grund.
   - **Nicht gefahren wegen**: warum er nicht dort steht (z. B. Hand, Pause, Aussperrschutz).
   - **Letzte Fahrt**: Grund und Zeit der letzten Fahrt.
4. Im Logbuch von Home Assistant steht jede Fahrt mit Grund.
5. Zum Ausprobieren ohne Fahren: den Schalter **Simulation** einschalten.

Weiteres unter [Warum fährt der Rollladen (nicht)?](bedienung.md#6-warum-fährt-der-rollladen-nicht) und
[Wenn etwas nicht klappt](einrichtung.md#12-wenn-etwas-nicht-klappt).

## 9. Debug-Log: Fehler nachverfolgen

Der Debug-Log schreibt auf, warum ASC fährt oder nicht fährt: Sensorwerte, Regen-, Wind- und Frostschutz mit
ihren Wartezeiten, Fensteränderungen, Entscheidungen und Fahrbefehle.

1. *Einstellungen → Geräte & Dienste → AutoShuttersControl → Konfigurieren*, Seite *Übersicht*.
2. **Debug-Log** einschalten und **Absenden**. In Beta-Versionen ist er schon an, in Releases aus.
3. Wenn der Fehler wieder auftritt: *Einstellungen → System → Protokolle* (Einträge von
   `custom_components.autoshutterscontrol`) oder auf der Seite der Integration über die drei Punkte
   **Diagnosedaten herunterladen**. Dort stehen unter `debug_log` die letzten 1000 Zeilen.
4. Die Datei an ein [Issue](https://github.com/steigerbalett/ha-autoshutterscontrol/issues) hängen.
5. Danach den Debug-Log wieder ausschalten.

## 10. TV-Sichtschutz: Niemand sieht von außen das Fernsehbild

1. Am Rollladen, Seite *Sonderfunktionen*, Gruppe *TV-Sichtschutz*: die **TV-Entitäten** eintragen, z. B. den
   Mediaplayer von Android TV oder einen Leistungssensor der Fernseh-Steckdose.
2. Optional die **TV-Position** setzen (leer = Sichtschutzposition abends).
3. **Speichern**.

Läuft ein Fernseher und ist es dunkel (Helligkeit auf oder unter *TV-Sichtschutz unter Helligkeit*, Standard
1000 lx), fährt der Rollladen auf die TV-Position. Ist der Fernseher aus, fährt er zurück, aber nur, wenn
der TV-Sichtschutz ihn geschlossen hat. Soll er danach unten bleiben: **Nach dem TV-Sichtschutz wieder hochfahren**
ausschalten. Eine Abendfahrt
schließt wie gewohnt; ein Rollladen, der schon weiter unten ist, bleibt. Mit einem Leistungssensor gilt der
Fernseher ab *TV an ab Leistung* (Standard 20 W) als an. Der Fernseher muss mindestens eine Minute an sein, bevor der
Rollladen fährt. Ist er *nicht verfügbar*, gilt sein letzter bekannter Zustand, höchstens 10 Minuten lang, auch direkt
nach einem Neustart von Home Assistant.

## 11. Notfall / Rauch / Alarm und Panik

Global, Seite *Sonderfunktionen*, Gruppe *Notfall / Rauch / Alarm und Panik*:

1. **Rauch-Eingang**: deine Rauchmelder oder die Rauchalarm-Entität einer anderen Integration (z. B.
   AlarmMesh). Bleibt einer so lange an wie **Rauchalarm nach** (Standard 3 min), fahren alle Rollläden auf
   (*Notfall-Position*, Seite *Positionen*), Markisen fahren ein. Verstummt der Alarm vorher, passiert nichts.
   **Notfall-/Alarm-Eingang**: dasselbe sofort (oder nach *Notfall / Alarm nach*), z. B. ein Input Boolean.
2. **Panik-Eingang**: z. B. ein Panik-Taster (Taste, Taster-Helfer oder Ereignis-Entität) oder ein Schalter.
   Alle Rollläden schließen sofort. Eine offene Tür mit Aussperrschutz bleibt offen, damit niemand ausgesperrt
   wird.
3. **Speichern**.

Beides bleibt bis zu den Knöpfen **Notfall zurücksetzen** bzw. **Panik zurücksetzen** am zentralen Gerät
(abschaltbar mit *… bleibt bis zum Zurücksetzen*). Danach fahren die Rollläden in ihren Zielzustand.

Tipp: Der Notfall geht auch mit einer Alarmanlage. Trage unter *Notfall-/Alarm-Eingang* ihre Alarmzentrale ein (sie zählt bei
*ausgelöst*) oder einen Schalter, den eine Automation der Alarmanlage einschaltet: Dann fahren alle Rollläden
auf, z. B. damit Nachbarn oder die Feuerwehr hineinsehen. Soll ein Alarm stattdessen alles schließen, nimm den
Panik-Eingang.

## 12. Wecklicht: Rollladen öffnet vor dem Handy-Wecker

1. In der Home-Assistant-App auf dem Handy den Sensor **Nächster Wecker** einschalten (App → Einstellungen →
   Begleit-App → Sensoren verwalten).
2. Am Rollladen im Schlafzimmer, Seite *Sonderfunktionen*, Gruppe *Wecklicht*: unter **Wecker** diesen Sensor
   eintragen (oder ein Datum/Uhrzeit-Helfer).
3. Optional **Öffnen vor dem Wecker** (Standard 15 min), **Stufen** (Standard 3) und **Weckposition** (leer =
   ganz offen).
4. **Speichern**.

Der Rollladen öffnet dann in Stufen bis zum Wecker, auch wenn die Bewohner noch schlafen und während einer
Ruhezeit. Danach bleibt er offen, bis die Morgenfahrt kommt (höchstens 3 Stunden). Mit ausgeschaltetem
Schalter *Öffnen morgens* (z. B. im Urlaub) passiert nichts. Letzter Grund *Wecklicht*.

## 13. Sturm- und Hagelwarnung des Wetterdienstes

1. Eine Integration mit Warnungen einrichten, z. B. **Deutscher Wetterdienst (DWD) Wetterwarnungen** oder
   **Meteoalarm**.
2. Global, Seite *Schutz*, Gruppe *Unwetterwarnungen*:
   - **Sturmwarnung**: z. B. den Sensor *Aktuelle Warnstufe* des DWD. Ab **Warnung ab Stufe** (Standard 2)
     fährt jeder Rollladen mit Windschutz in seine Windposition, bevor die erste Böe da ist.
   - **Hagelwarnung**: ein Binärsensor, der bei Hagel an ist (z. B. ein Template-Binärsensor auf die
     DWD-Warnungen mit „Hagel“ im Namen). Jeder Rollladen mit **Hagelschutz** (Standard an) schließt auf die
     *Hagelposition* (Seite *Positionen*, leer = geschlossen), Markisen fahren ein.
3. **Speichern**.

Endet die Warnung, fahren die Rollläden in ihren Zielzustand zurück.

## 14. Rollläden per Sprache steuern (Assist, Alexa, Google)

Dafür braucht ASC nichts Eigenes: Home Assistant kann jeden Rollladen per Sprache fahren. ASC legt zusätzlich die
Gruppe **Alle Rollläden** und je Profil eine Gruppe mit dem Namen des Profils an (z. B. „Südseite“).

1. *Einstellungen → Sprachassistenten → Entitäten freigeben*: die Gruppen und die Rollläden für Assist (bzw. Alexa
   oder Google) freigeben.
2. Dann z. B. „Schließe alle Rollläden“ oder „Öffne Südseite auf 50 Prozent“.

Eine Fahrt per Sprache zählt wie eine Handfahrt: Die Automatik wartet danach (manuelle Übersteuerung).

## 15. Mitteilungen aufs Handy mit Knöpfen

1. *Entwicklerwerkzeuge → Aktionen*: nach `notify.mobile_app` suchen und den Namen deines Handys notieren, z. B.
   `notify.mobile_app_pixel_8`.
2. Global, Seite *Zusatzbedingungen und -aktionen*, Gruppe *Mitteilungen*: unter **Benachrichtigungsdienste**
   eintragen (mehrere durch Komma getrennt).
3. Auswählen, was kommen soll: Regen bei offenem Fenster, Rollladen hängt, Notfall und Panik, Sturm- und
   Hagelwarnung.
4. **Speichern**.

Die Nachricht hat Knöpfe, z. B. *Schließen* beim Regen, *Nochmal fahren* oder *Automatik aus*, wenn ein Rollladen
hängt, und *Notfall zurücksetzen*. Ohne Handy: *Auch als Benachrichtigung in Home Assistant* einschalten. Ein
Knopf wirkt nur, solange seine Mitteilung aktuell ist: ist die Ursache vorbei (oder nach einem Neustart von Home
Assistant), ignoriert ASC ihn.

## 16. Urlaub: Anwesenheit vortäuschen

1. Am Rollladen (oder im Profil bzw. global), Seite *Sonderfunktionen*, Gruppe *Anwesenheitssimulation*:
   **Anwesenheitssimulation im Urlaub** einschalten, optional *Simulierte Fahrten pro Tag* (Standard 2).
2. **Speichern**.
3. Im Urlaub den Schalter **Urlaub** am zentralen Gerät einschalten (z. B. per Automation aus dem Kalender).

Dann fährt der Rollladen tagsüber ab und zu halb zu und wieder auf, jeden Tag anders. Morgen- und Abendfahrt
verschieben sich zusätzlich um zufällige Minuten (*Urlaub: Zeiten verschieben bis*).

## 17. Wartung und Fahrten im Blick

1. Am Rollladen (oder global), Seite *Fahrverhalten*, Gruppe *Wartung*: **Wartung nach Fahrten** setzen, z. B.
   5000.
2. **Speichern**.

Der Sensor **Fahrten** zeigt, wie oft ASC gefahren ist (heute, gesamt, Motorlaufzeit). Ist die Wartung fällig,
geht **Wartung fällig** an und eine Mitteilung kommt. Nach der Wartung den Knopf **Wartung erledigt** drücken.

## 18. Integrationsseite langsam: weniger Entitäten

Standardmäßig legt ASC die Einstellungen nicht als Entitäten an, die Integrationsseite bleibt so auch mit vielen
Rollläden schnell. Eingestellt wird im Dialog und auf der Übersichtsseite.

Brauchst du eine Einstellung als Entität (z. B. eine Position in einer Automation oder einem Dashboard):

1. *Einstellungen → Geräte & Dienste → AutoShuttersControl → Konfigurieren*, Seite *Übersicht*.
2. **Einstellungen als Entitäten** einschalten und **Absenden**. ASC lädt neu und legt je Rollladen rund 240
   Entitäten und ein Untergerät je Einstellungsseite an.

Mit vielen Rollläden wird die Integrationsseite dann lang und langsam. Ausschalten entfernt alles wieder.
