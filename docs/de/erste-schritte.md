# Erste Schritte

In zehn Minuten zum ersten Rollladen, der morgens von selbst öffnet und abends schließt. Mehr braucht es für
den Anfang nicht. Alles andere kannst du später nach und nach einschalten.

Nach dem Hinzufügen zeigt die Seite **AutoShuttersControl** (Adresse `/autoshutterscontrol`, ab 1.1) dieselben
Schritte als Checkliste, die sich selbst abhakt. Der Knopf *Erste Schritte zeigen* am Gerät AutoShuttersControl
holt sie jederzeit zurück.

## 1. Installieren

1. *Einstellungen → Marketplace* (vor Home Assistant 2026.11: HACS) → *AutoShuttersControl for HA (ASC)*
   suchen und installieren. Wird es nicht gefunden, über die drei Punkte → *Benutzerdefinierte Repositories*
   `https://github.com/steigerbalett/ha-autoshutterscontrol` als *Integration* hinzufügen.
2. Home Assistant neu starten.

## 2. Hinzufügen

1. *Einstellungen → Geräte & Dienste → Integration hinzufügen* → **AutoShuttersControl for HA (ASC)**.
2. Sensoren für das ganze Haus wählen, soweit du sie hast (Arbeitstag, Helligkeit, Wetter). **Alle Felder
   dürfen leer bleiben.** Ohne Sensoren fahren die Rollläden nach dem Sonnenstand.
3. *Absenden*.

## 3. Rollläden hinzufügen

Auf der Seite der Integration **Rollläden hinzufügen**, einen oder mehrere Rollläden wählen, *Absenden*.

Ab jetzt öffnen sie an Arbeitstagen bei Sonnenaufgang, frühestens um 05:00 und spätestens um 08:30. Sie
schließen bei Sonnenuntergang, frühestens um 16:00 und spätestens um 22:00. Wann genau, zeigen am Rollladen
die Sensoren *Nächstes Öffnen* und *Nächstes Schließen*.

## 4. Erst ausprobieren

Willst du erst sehen, was passieren würde? Schalte am Gerät **AutoShuttersControl** den Schalter
**Simulation (nur protokollieren)** ein. Dann fährt nichts, aber das Logbuch zeigt jede Entscheidung, z. B.
„würde auf 0 % fahren (Abend)“. Passt alles, schaltest du sie wieder aus.

## 5. Aufs Dashboard

*Dashboard bearbeiten → Karte hinzufügen → Benutzerdefiniert* → **AutoShuttersControl**. Erscheint die Karte
nicht, lade die Seite im Browser einmal neu. Die Karte zeigt jeden Rollladen mit Ziel, Grund und den nächsten
Fahrten und hat Knöpfe zum Fahren.

## Fertig, und jetzt?

- **Eigene Zeiten oder Positionen**: Integration → *Konfigurieren* → *Zeitplan* bzw. *Positionen*. Am Ende
  immer **💾 Speichern und schließen**.
- **Nicht jeder Rollladen gleich**: Profile (z. B. „Südseite“) oder eigene Werte am Rollladen, siehe
  [Einrichtungsanleitung](einrichtung.md#7-profile-für-gruppen-von-rollläden).
- **Beschattung, Fensterkontakte, Bewohner, Regen und Wind**: [Einrichtungsanleitung](einrichtung.md), mit
  Rezepten für typische Räume.
- **Von FHEM umsteigen**: [Umstieg von FHEM](einrichtung.md#10-umstieg-von-fhem).
- **Für den Alltag** (von Hand fahren, Pause, Party, Urlaub): [Bedienungsanleitung](bedienung.md).
- **Alle Einstellungen**: [Dokumentation](README.md).
