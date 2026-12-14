# Setup step by step

This guide takes you from installing to the first cover that opens by itself in the morning and closes in
the evening. The first steps take about 15 minutes. Everything else can be switched on later, one by one. All
settings are described in full in the [documentation](README.md).

**Contents**

1. [Before you start](#1-before-you-start)
2. [Install](#2-install)
3. [Add the integration](#3-add-the-integration)
4. [Check the global settings](#4-check-the-global-settings)
5. [Add covers](#5-add-covers)
6. [Test first: simulation](#6-test-first-simulation)
7. [Profiles for groups of covers](#7-profiles-for-groups-of-covers)
8. [Adjust one cover](#8-adjust-one-cover)
9. [Recipes for typical rooms](#9-recipes-for-typical-rooms)
10. [Moving from FHEM](#10-moving-from-fhem)
11. [The overview](#11-the-overview)
12. [When something does not work](#12-when-something-does-not-work)

## How it works in one sentence

Every setting exists on three levels: **global** (for the whole house), in a **profile** (for a group, e.g.
"South side") and on the **cover**. The cover always takes the nearest value that is set: cover → profile →
global → default. So you set most things once globally and enter on the cover only what is different there.
An empty field means "inherit", and the line `↳` below the field shows what is inherited.

## 1. Before you start

All you need is a cover in Home Assistant that knows its position (a `cover` entity with a position of
0–100 %). Everything else is optional and can be added later:

| What | For | Without |
|---|---|---|
| **Workday** integration | other times on weekends and holidays | Monday to Friday are workdays |
| **Brightness sensor** (lx) | opening and closing by brightness, shading | the position of the sun is used |
| **Window contacts** | ventilation, lock-out protection at the patio door | no window functions |
| **Persons** or a sleep mode | open only when someone is awake | drives by time and sun |
| **Outdoor temperature**, weather | shading when it is hot, frost protection | shading by sun and brightness only |
| Rain and wind sensor | rain and wind protection | no weather protection |

Tip: add the Workday integration twice, once for today and once with a day offset of 1 for tomorrow. Then
AutoShuttersControl knows in the evening whether you sleep in tomorrow.

## 2. Install

1. Open *Settings → Marketplace* (Home Assistant 2026.11 and newer, before that it is called HACS).
2. The three dots at the top right → *Custom repositories*.
3. Enter `https://github.com/steigerbalett/ha-autoshutterscontrol`, type *Integration*.
4. Install *AutoShuttersControl for HA (ASC)* and restart Home Assistant.

The button in the [README](../../README.md#english) is quicker. Pre-releases (versions like `2026.12.1-beta.1`) bring new functions early for testing: switch on *Show beta versions* for the
repository to get them.

## 3. Add the integration

1. *Settings → Devices & services → Add integration* → **AutoShuttersControl for HA (ASC)**.
2. A form with the **sensors for the whole house** appears. Choose what you have. Leaving fields empty is
   fine:
   - *Workday sensor (today)* and *(tomorrow)*: the Workday binary sensors.
   - *Brightness sensor*: an outdoor sensor in lx.
   - *Outdoor temperature*, *Weather*, *Rain sensor*, *Wind speed*: for shading and weather protection.
3. *Submit*. Now there is the entry **AutoShuttersControl** with a central device. It holds the switches for
   the whole house, e.g. *Automatic*, *Pause*, *Shading*, *Holiday* and *Simulation*.

There is always only **one** entry for the whole house. Covers and profiles belong to it.

## 4. Check the global settings

Click **Configure** on the entry. You see a menu of pages. Two are enough to start with:

**Schedule**

- *Morning drive by* and *Evening drive by*: the default is **Sun**. The cover opens at sunrise
  and closes at sunset, but never before the *earliest* and never after the *latest* time.
- Default on workdays: open between 05:00 and 08:30, close between 16:00 and 22:00. Days off have their own
  times.
- Prefer fixed times? Set the mode to **Time**. Then the cover drives at the earliest time.
- With a brightness sensor: mode **Brightness**, plus the thresholds *Open from* and *Close below* on the page
  *Brightness and sun elevation*.

**Positions**

- *Open position* (default 100 %) and *Closed position* (default 0 %). Many covers like to leave a small gap
  when closed, e.g. 10 %.

Every page is saved as soon as you click *Submit*. **✔ Done** in the menu only closes the dialog, the X does the
same. Only a new profile or cover is created with **✔ Done**.

The most important fields are at the top of each page. The rest is in collapsed groups below, e.g. on the page
*Shading* "Sun position and window", "Temperature and weather" or "Glare protection". Click a group to open it.
You rarely need the group **Expert**. Values in a collapsed group still apply. On a profile or cover a group
opens by itself when it holds an own value.

## 5. Add covers

1. Click **Add covers** on the entry.
2. Choose one or several covers at once. You do not need a profile yet.
   Optionally right away: the *window contact* (only for a single cover) and the *window direction*
   (90 = east, 180 = south, 270 = west). Everything else is inherited.
   If ASC should **only shade** a cover or an awning, choose the *Preset* *Only shading*: no morning or
   evening drive (*Not by ASC*), shading always on, no residents, self defense, ventilation, lock-out, frost,
   advent or party function. The same preset is on the page *Edit covers* when adding and as the button
   *Preset: only shading* when editing a cover; every value can be changed afterwards.
3. *Submit*. Each cover gets its own entities, e.g. *Next morning drive*, *Next night drive*, the
   switches *Control by ASC* and *Pause* and the button *Drive to target*.

If the cover has its own device in Home Assistant, these entities appear right on that device.

From now on the cover drives by the global schedule.

## 6. Test first: simulation

Do you want to see what would happen first, without anything moving?

1. Switch on **Simulation** on the central device (or on the cover for just that one).
2. AutoShuttersControl decides as usual but does not drive. The logbook then says e.g. "would drive to 0 %
   (evening), simulation", and the sensor *Simulated drive* shows the last decision (diagnostic,
   switch it on under *Entities* on the device page).
3. When everything fits, switch the simulation off again.

You can always see the current plan on the sensors *Next morning drive* and *Next night drive*.

## 7. Profiles for groups of covers

A profile is worth it as soon as several covers share the same difference, e.g. all windows facing south with
shading, or all bedrooms opening later.

1. Click **Add profile** on the entry and enter a name, e.g. "South side".
2. Open the pages in the menu and enter only what is different for this group. Empty fields inherit from
   global.
3. **✔ Done** creates the profile.
4. On the cover (three dots → *Reconfigure*) → *Name and profile* → choose the profile "South side" and save.

## 8. Adjust one cover

On the cover, click the three dots → **Reconfigure**. You see the same menu as globally. Enter only what is
different for this one cover and click *Submit*. The page is saved.

Fields that exist only on the cover:

- Page *Window contacts*: *Contacts open (binary sensor, on = open)*, *Contacts tilted* or a *window sensor with a state text* (open / tilted / closed).
- Page *Residents and self defense*: *Sources of the room status* (e.g. the persons sleeping here) and *Guests in this room*.
- Page *Shading*: *Horizon of the window*, *Window sill above the floor* and *Window height*.
- Menu item *Import from FHEM*: the settings of one FHEM shutter, see
  [Moving from FHEM](#10-moving-from-fhem).

*Back to the inherited value* clears fields again.

## 9. Recipes for typical rooms

### Bedroom: open only when everybody is awake

1. Globally on the page *Residents and self defense*: *Sources of the house status* = your persons.
2. On the bedroom cover, page *Residents and self defense*: *Sources of the room status* = e.g. an input boolean "Sleep mode"
   or a bed sensor (on = asleep).
3. Page *Schedule*: *Morning drive by* = **Residents (when awake)**. The cover opens as soon as the
   sleep mode turns off, but at the latest time at the latest.

### South side: shading in sun and heat

1. Add the profile "South side" and assign it to the covers.
2. In the profile, page *Shading*: *Shading* = **Always**. Adjust *Sun direction from/to* to the facade, e.g.
   135° to 225° for south.
3. Globally there are sensible thresholds already: from 35000 lx and from 18 °C outside. Without a brightness
   sensor only the sun position and the temperature count.
4. Page *Positions*: *Shading position*, e.g. 30 %.

On the cover the button **Sun has left the window** helps: press it when the sun disappears behind the
neighbour's house. Then AutoShuttersControl knows where the horizon of this window is.

### Patio door: do not lock anyone out

1. On the cover, page *Window contacts*: enter the door contact.
2. *Lock-out protection* = **Soft**: while the door is open, the cover does not go down. The drive is caught
   up as soon as the door is closed. **Hard** also makes rain and wind protection wait.

### Winter: other times as soon as it is cold

1. Add the profile "Winter", e.g. with earlier closing.
2. On the cover, *Name and profile*: *Alternative profile* = "Winter" and *Entity for the alternative
   profile* = the binary sensor **Winter** of the central device. It turns on when the 24 hour mean of the
   outdoor temperature is below 12 °C.
3. Instead of the sensor a fixed period works too, e.g. *from* `1.11.` *to* `31.3.`.

### Holiday: look lived in

Switch on **Holiday** on the central device. The morning and evening drives then shift every day by up to
30 random minutes, differently for each cover.

### School holidays: open later during the holidays

The easiest way is the **holiday calendar**:

1. Add a calendar with the holidays to Home Assistant, e.g. the school holidays as an ICS subscription with the
   *Remote Calendar* integration, or your own *Local Calendar*. Public holidays or bridge days may go in too.
2. On the page *Sensors* choose the calendar as **Holiday calendar**. Where you set it decides who may sleep
   longer:
   - in the **global settings**: every cover;
   - in a **profile**, e.g. "Children's rooms": every cover with this profile (a room or a group of rooms);
   - on the **cover** itself: only this one.
3. On every day with an all-day or multi-day event these covers drive like on the weekend, with the times of
   days off. In the evening this already applies the day before when *Evening by tomorrow's day type* is on. Short events
   (under 20 hours) do not count.
4. If the calendar holds more than holidays, enter a text as **Holiday events containing**, e.g. `Holidays`.
   Then only events with this text in the title count.

The overview then shows "holiday (weekend times)" at the cover. The calendar is read at the start, on every
change and otherwise every 15 minutes.

Other ways, depending on what you already have:

1. **Workday sensor in a profile**: add a template binary sensor that is off during the holidays, e.g. from a
   holiday calendar: `{{ is_state('binary_sensor.workday_sensor', 'on') and is_state('calendar.school_holidays', 'off') }}`.
   Add a profile "Children's rooms" and enter it there on the page *Sensors* as *Workday sensor (today)*. Then
   these covers use the times of days off during the holidays, all others do not.
2. **Alternative profile with a calendar**: add a profile "Holidays" with later earliest and latest opening.
   On the cover, *Name and profile*: *Alternative profile* = "Holidays", *Entity for the alternative profile* =
   the calendar with the holidays (e.g. `calendar.school_holidays`, it is on while an event runs). For fixed
   holidays the period *from*/*to* works as well.

### Smoke detector: everything up in an emergency

1. *Configure* → *Special functions*, group *Emergency / smoke / alarm and panic*: *Smoke input* = your smoke
   detectors (binary sensors).
2. When one stays on for *Smoke alarm after* (default 3 min), all covers open (*Emergency position*, default
   100 %) and awnings retract, even with automatic off or pause. A short false alarm moves nothing.
3. Afterwards press **Reset emergency** on the central device. Only then the covers drive normally again.

### Radio covers without a position (Somfy RTS, relays)

1. On the cover, page *Drive behaviour*: switch on *Intermediate positions by travel time*.
2. Time the way from fully closed to fully open with a stopwatch and enter it as *Travel time all the way up*,
   the same for *Travel time all the way down*.
3. Open the cover fully once. From then on it reaches intermediate positions like the shading by time.

### Back up the settings or move them to a new installation

*Configure* → *Export*, copy the text and keep it as a file. In the new installation add the integration (the
covers must exist there with the same entities), then *Configure* → *Import*.

## 10. Moving from FHEM

Your settings from ASC in FHEM can be taken over. The names in FHEM and in Home Assistant may differ, because
you choose the mapping yourself. Only settings are taken over, that is the `attr` lines. Perl code and a few
FHEM-only attributes cannot be transferred. They are listed at the end.

### Everything at once

1. In FHEM, enter in the command line at the top:
   - `list -r TYPE=AutoShuttersControl` (the ASC device with the global settings)
   - `list -r ASC=[12]` (all shutters with the attribute ASC 1 or 2)
2. Select and copy the output of both commands. The *Raw definition* from the detail view of the devices (the
   lines with `defmod` and `attr`, several devices one below the other) or the whole `fhem.cfg` work as well.
   Only the ASC settings are taken over.
3. In Home Assistant: AutoShuttersControl → **Configure** → **Import from FHEM** → paste the text.
4. Map each FHEM shutter to a cover in Home Assistant. Suggestions come from similar names. Empty means "do not
   take over".
5. Map the FHEM devices (sensors, window contacts, residents) to entities.
6. The summary shows what happens. If covers are already set up, you can choose whether they are updated with
   the FHEM values. *Submit* creates the other covers and saves the global settings.

Values that all shutters share go to the global settings. Values that only repeat the default are dropped. So
the cover keeps only what is really different.

Good to know:

- For shutters with `ASC 1`, FHEM counts 0 = open and 100 = closed. Home Assistant counts like `ASC 2`
  (100 = open). So the positions are converted, e.g. `ASC_Closed_Pos 100` becomes 0 %.
- `ASC_TempSensor` or `ASC_tempSensor` is the outdoor temperature sensor; on a shutter it applies to its
  shading.
- `ASC_Time_Up_WE_Holiday` becomes *Earliest opening on days off*. The latest opening comes from the workday.
- The saved states from `list -r` (lines `setstate`) are taken over: `ascEnable`, `controlShading`,
  `partyMode`, `selfDefense`, `sunriseTimeWeHoliday` and `hardLockOut` as switches of the central device,
  `ASC_Enable` as the switch *Automatic* of the cover. You can deselect each of them in the summary.
- Slat values after a position (`ASC_Shading_Pos 30:75`) become the slat position for that position, a slat
  device of its own from `ASC_SlatPosCmd_SlatDevice` (`dim:DEVICE`) the slat entity. A fixed command such as
  `30:Beschattung` cannot be transferred, only the 30.
- If `ASC_WindParameters` has no position, the shutter drives to its open position as in FHEM. If the rain
  sensor has no position, the closed position of the shutter applies.

### One single shutter

This is how you take over the settings of one FHEM shutter for a cover that already exists in Home Assistant:

1. In FHEM: `list -r` followed by the name of the shutter in FHEM, e.g. `list -r EG_Wohnzimmer_Rollo`. Copy the
   whole output. Or open *Raw definition* in the detail view of the device and copy everything.
2. In Home Assistant, on the cover click the three dots → *Reconfigure* → **Import from FHEM** → paste the
   text.
3. If the text contains several shutters, choose the right one.
4. Map the devices (e.g. the window contact).
5. The list shows every setting that is taken over. Optionally *Delete the own values of this cover first*.
6. *Submit*. That saves it.

The same works on the page *AutoShuttersControl* in the tab **Edit covers**: open the cover → **Import from
FHEM**, paste the text, *Read*. Below it every value from FHEM is listed right away with what will happen to it. Check the entities, *Enter values*. The values appear as marked changes in the
form; nothing is saved until you click *Save*. Above it the list **Taken from FHEM** shows every value from
FHEM with its page and status: *entered*, *already so*, *as inherited* (stays inherited) or *inherited again*
(the own value is removed). A click on the page opens it.

For window contacts the suggestion takes the contact (device class window, door or opening), not the battery or
other diagnostic entities of the same device.

Tip: do not let FHEM and Home Assistant both control the same cover. Otherwise each side takes the drives of
the other for a manual drive. Set the attribute `ASC` of the shutter to 0 in FHEM as soon as it runs in Home
Assistant.

## 11. The overview

**Configure** → **Overview** shows all covers with position, target, next drives, last drive, shading and
window, and below that all linked sensors with their current value. A ❗ marks an entity that does not exist.

The Home Assistant dialog is narrow. The page in the sidebar has more room: the first line of the overview
shows whether it is on. Switch it on with the switch **Overview in the sidebar** at the end of the overview,
*Submit*. Then the sidebar has the item *AutoShuttersControl* with a
large table that refreshes every 10 seconds.

The same page has the tab **Edit covers**. It lists all covers in a table. You can add, duplicate and remove
covers and change several at once: tick them, *Edit selected*, change only the fields that should apply to all,
and save.

For dashboards there is the card **AutoShuttersControl**: *Edit dashboard* → *Add card* → *Custom*. It shows
every cover with position, target and reason, the next drives and buttons. Reload the page once after
installing so that the card appears in the list.

## 12. When something does not work

**The cover does not drive.** Look at the sensor *Not driven because* of the cover. It shows the reason, e.g.
"window open", "manual override" or "pause". The logbook of the cover shows every decision.

**It no longer drives after a manual drive.** That is intended: after a drive by hand the automation pauses
(default 20 minutes). The button *End manual override* lifts that at once.

**The times are wrong.** Check the mode and the earliest and latest times on the page *Schedule*. The button
*Recalculate times* on the central device recalculates at once.

**The diagnostic sensor *Stuck* is on.** The cover did not reach its position after a drive. If it does not
report its position reliably, switch off *Check every drive* for this cover on the page *Drive behaviour*.

**Where does a value come from?** The sensor *Target* (off by default, turn it on under *Entities* on the
device page) shows every effective value in the attribute
`effective_config` and whether it comes from the cover, the profile, global or the default.

**I want to stop everything for a moment.** Switch *Pause* (afterwards the cover drives to its target state)
or *Automatic* off (nothing happens at all) globally, or *Control by ASC* off per cover.

More questions are answered in the [documentation](README.md#faq). How to use the covers every day is in
the [user guide](usage.md).
