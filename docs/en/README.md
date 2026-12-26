# AutoShuttersControl for HA (ASC)

## Installation

1. *Settings → Marketplace* (Home Assistant 2026.11 and newer, before that HACS) → search for
   *AutoShuttersControl*. Or press the button in the [README](../../README.md#installation).
2. Install *AutoShuttersControl for HA (ASC)* and restart Home Assistant.
3. *Settings → Devices & services → Add integration → AutoShuttersControl for HA (ASC)*.

Home Assistant 2026.10 or newer is needed. Pre-releases (versions like `2026.12.1-beta.1`) bring new functions early for testing: switch on *Show beta versions* for the
repository to get them.

## Setup

New here? [Getting started](getting-started.md) takes you to your first cover in ten minutes. The
[setup guide](setup.md) explains everything step by step, with recipes for typical rooms. For everyday use
there is the [user guide](usage.md). Short guides for common tasks are in the [help](help.md).

There is **one** entry for the whole house.

1. **Main entry**: choose the sensors of the house (workday, brightness, weather, all optional). Without a
   workday sensor Monday to Friday are workdays.
2. **Options** (gear icon of the entry): global settings, one page each for schedule, sensors,
   brightness and sun elevation, residents and self defense, positions, window, shading,
   slats, privacy, rain/wind/frost, special functions, drive behaviour, manual override, extra
   conditions and actions, and *Import from FHEM*.
3. **Profiles** (optional, *Add profile*): settings for a group of covers, e.g. "South side".
4. **Covers** (*Add covers*): choose one or more covers and a profile. Change only what differs
   with the cover's *Reconfigure* button.
5. Every page is saved with *Submit*. **✔ Done** closes the dialog. Only a new profile or cover is created with **✔ Done**.

### Easy view and expert view

At first ASC shows the **easy view**: only the main settings (times, positions, window contact, brightness,
shading, rain, waterdrop, wind and frost protection, manual override) on nine pages. Everything that already
differs from the default or is set on a profile or cover stays visible. Hidden values stay as they are.

- In the dialog: menu entry **Switch to the expert view** or **Switch to the easy view**. It applies to all
  dialogs (global, profiles, covers).
- In the tab *Edit covers*: button **Expert view** / **Easy view** at the top. The browser remembers the
  choice.

The expert view adds residents and self defense, slats, special functions, drive behaviour, extra conditions
and actions and *Import from FHEM*, and all the fine-tuning of the other pages.

### Inheritance

Every value is resolved as **cover → profile → global → default**. On profile and cover pages
an empty field inherits; the line `↳` below a field shows the inherited value. In selects this entry is
called *Global*. Under *Edit covers* the inherited value is marked in its own entry, e.g. *on (default)* and
*off*.

**Empty special value → general value of the same level**: an empty special value takes the general value of
the same level first and only then the inherited special value. If a cover has own workday times but none for
days off, for example, its workday times also apply on days off, not the global times of days off. This holds
for these pairs:

| Special value | General value |
|---|---|
| Earliest / Latest opening on days off | Earliest / Latest opening on workdays |
| Earliest / Latest closing on days off | Earliest / Latest closing on workdays |
| Sleep position | Closed position |
| Privacy position (morning) | Privacy position (evening) |
| Alternative shading position | Shading position |
| Brightness sensors for shading | Brightness sensors (page Sensors) |

The line `↳` then names the general value as the source.

**Only what is needed**: the dialog leaves out fields that do nothing. With a weather entity, for example, the
two forecast sensors are not shown; with a window sensor with a state text, the two contacts; the fields of a
choice (e.g. *Calendar*, *Own date*, *minutes* of the override) only with that choice. On a cover the details of
a function that is switched off (rain, wind, frost protection, self defense, glare protection, hot day) are
left out as well. A field with an own value is always shown. When the choice changes, the fields appear the
next time the page is opened. *Back to the
inherited value* empties fields. The sensor *Target* of each cover shows all effective values and
where they come from in the attribute `effective_config`.

### Alternative profile (e.g. summer/winter)

On the cover, page *Cover*: *Alternative profile*, an *Entity for the alternative profile* and its *Value*
(default `on`). While the entity shows the value, the cover inherits from the alternative profile instead of
the normal one, e.g. with an input boolean "Winter" or an input select "Season". When it switches, the cover
drives to the new target, in any direction. If the entity is briefly unavailable, its last state counts. The
sensor *Target* shows the active profile in the attribute `profile`.

Instead of or in addition to the entity, a period of the year works: *Alternative profile from* and *until* as
DD.MM., e.g. `1.11.` to `31.3.` for winter (across the new year, both days included). At midnight it is checked
whether the period begins or ends. With both entity and period, the alternative profile applies as soon as
either one applies.

## Schedule

| Setting | Meaning |
|---|---|
| Morning/Evening drive by | *Sun*: sun event plus offset, kept between earliest and latest time. *Time*: at the earliest time (as in ASC). *Entity*: at the time of an entity plus offset, kept between earliest and latest time. *Schedule helper*: at the start of the first or the end of the last block of the weekday plus offset, not limited. *Not by ASC*: no morning or evening drive. The day still runs from sunrise to sunset (for shading, privacy, protections); after shading by day the cover goes back up. |
| Morning/Evening time from entity | For *Entity*: an `input_datetime`, a time entity or a timestamp sensor, e.g. *Next alarm* of the Home Assistant app, `sensor.sun_next_rising`/`_setting` or an own template. A timestamp counts only on its own day. Once the drive ran the day is done, even when the alarm already shows the next day. With *Offset* −10 the cover opens 10 minutes before the alarm. |
| Morning/Evening without a time from the entity or schedule | For days without an alarm or without a block in the schedule helper: *latest time* in the morning or *earliest time* in the evening (default), *as mode Time* or *as mode Sun*. |
| Schedule helper | For *Schedule helper*: a "Schedule" helper of Home Assistant (*Settings → Devices & services → Helpers*). This allows different times per weekday, e.g. closing later on Fridays. Earliest and latest times do not apply, the schedule is the weekly plan. Changes of the schedule apply at once. |
| Sun event | Sunrise/sunset, civil, nautical, astronomical twilight, *Golden hour* (sun 6° above the horizon, a little later than sunrise in the morning and a little earlier than sunset in the evening), *Blue hour* (sun 4° below the horizon, between civil twilight and sunrise or sunset) or an own sun elevation. |
| Earliest/latest opening and closing | Separate for workdays and days off. |
| Holiday calendar (page *Sensors*) | A calendar, e.g. school holidays: on days with an all-day or multi-day event the times of days off apply. Global, in a profile or on the cover. *Holiday events containing* filters by title. |
| Evening by tomorrow's day type | On Friday evening the day-off times apply. |

The global switch *Drive times on weekends and holidays* off uses the workday times every day.
The switches *Morning drive* and *Night drive* turn these drives off for all covers.

### Brightness and sun elevation

More modes for *Morning/Evening drive by*: **Brightness**, **Sun elevation** and **Brightness and sun
elevation**. The cover drives as soon as the condition is met between the earliest and the latest time and
stays met as long as *Condition must hold for* says (checked every minute). The latest time is the deadline: if the
condition is not met by then, the cover drives at that time. There is only one morning and one evening
drive per day.

**Blocking time before the scheduled drives** (as ASC_BlockingTime_beforeDayOpen / _beforeNightClose):
*Do not close before opening* holds back all drives down for this many minutes before the morning drive
(e.g. shading, window closed), *Do not open before closing* all drives up before the evening drive (e.g.
end of shading). The scheduled drives themselves, privacy, protections, force and emergency still drive.
*Not driven because* then shows *The scheduled drive comes soon*. Default 0 = off.

| Setting | Meaning |
|---|---|
| Open from / Close below | Lux thresholds (default 500 / 300) for the brightness sensors (page *Sensors*). A sensor in W/m² (solar irradiance, e.g. of a weather station) works instead of lux: it is converted with *Conversion W/m² to lx* (default 120), the thresholds stay in lx. With several sensors *Several brightness sensors* picks the highest (default), the lowest value or the average; this also applies to shading. |
| Lock the opposite drive | After opening by brightness the cover closes by brightness at the earliest after this many minutes, and the other way round (default 60, 0 = off). So the closing threshold may be above the opening threshold, e.g. close at 55 lx in the evening and open from 25 lx in the morning. Each direction drives only once a day anyway; up and down can only follow each other when the windows for opening and closing overlap. |
| Open from / Close below sun elevation | Degrees above the horizon (default 3 / 1). |
| Sun elevation threshold from | *Fixed*, *Sensor* (threshold from a sensor) or *Sensor + offset*. |
| Brightness and sun elevation combined with | *One of them (OR)* or *Both (AND)*. |

### Calendar

*Earliest and latest times from* = *Calendar* (calendar on the page *Sensors*): an event whose title contains *Calendar: title for opening* (default `open`) replaces
the earliest and latest opening of that day with the start and end of the event; *Calendar: title for
closing* (default `close`) does the same for the evening. Case does not matter, all-day events are ignored. Days
without a matching event and an unreadable calendar use the configured times.

### Close by entity and night position

- *Close in the evening as soon as on*: an entity (binary sensor, input boolean, switch, light), e.g. the
  light in the living room. When it turns on in the evening, the cover closes at once, not only at the
  scheduled time. This applies not before *Close by entity not before* and not in the first hour after the
  morning drive. The scheduled evening drive is then done for today.
- *Night position (2nd stage)* (page *Positions*, empty = off): in the evening the cover first goes to *Closed
  position*, e.g. 20 % with a gap, and later to the night position, e.g. 0 %. Later means from *Night position
  from* (a time) or as soon as *Night position as soon as on* is on (e.g. the sleep mode). In the morning the
  normal schedule applies again.

## Window

Per cover on the page *Window*: *open* contacts, *tilted* contacts and/or window sensors with a state text (texts
for open and tilted can be set). Each field takes several entities, e.g. for two windows behind one cover; the
most open window counts. Open wins over tilted. The sensor *Window* shows closed, tilted or
open.

- **Ventilation**: when a window is opened or tilted and the cover is below *Ventilation position* (default 50 %), it
  moves up. When it is open while a drive down is due, the cover only goes to the ventilation position.
  *Ventilation only drives up* (default on) keeps an open window from moving a higher cover down.
- **Full ventilation (comfort)**: with the global switch *Comfort* on, a fully open window drives to
  *Comfort position* (default 70 %).
- **Window closed**: the cover drives to its target or, with *When the window is closed* = *Previous position*, back to
  where it was before ventilating. Only if it was driven because of the window.
- **Delay when opened / closed**: the state must last this many seconds.
- **Lock-out protection**: *Soft* or *hard*: while the door is open (tilted only with *Lock-out protection also when tilted*) the
  cover does not move down. A blocked drive is done as soon as the door is closed. *Hard* also makes
  rain and wind protection wait and can lock the actuator (see *Hardware lock*).
- **Preset** (profile and cover): sets the matching fields of this page at once.
  - *Patio door*: ventilation on, only up, open fully when ventilating, lock-out protection soft, also when tilted.
  - *Vent window*: ventilation to the ventilation position, no lock-out protection.
  - *Protection only*: no ventilation, only lock-out protection soft.
  - Fields you set yourself win over the preset. *Custom* sets nothing.
- **Contact not available**: when a window contact reports *unavailable* or *unknown*, the window does not count
  as closed. With lock-out protection the cover then does not go down. After 2 minutes a notice with the
  contact appears in *Settings → Repairs*. When it reports again, the notice disappears and a deferred drive is
  done.

## Privacy

- *Morning: start*: *By time* (only the minutes before opening), *By brightness* (only *Morning: when brighter
  than*), *Time and brightness* (default: within the minutes before opening and bright enough, both must be
  met) or *Time or brightness* (whichever comes first, as in FHEM). With only one of the two values set, *Time
  and brightness* uses that one. Only the fields of the chosen way are shown.
- *Evening: minutes before closing*: that long before the evening drive to *Privacy position (evening)*
  (default 50 %).
- *Morning: minutes before opening*: that long before the morning drive to *Privacy position (morning)*
  (empty = same as evening).
- *On days off from the workday time* (default off): on days off (weekend, public holiday) the morning privacy
  starts at the same time as on workdays. The cover stays on *Privacy position (morning)* until the morning
  drive of the day off. With *By brightness* the earliest opening of the workday counts.
- *Morning: when brighter than*: in the morning from the earliest opening to *Privacy position (morning)* as
  soon as it is brighter than this value, until the morning drive. With the morning drive by brightness this
  gives two stages: e.g. privacy from 600 lx, fully open from 1500 lx. How the minutes before opening act together
  with it is set by *Morning: start*.
- *Evening: when darker than*: in the evening already earlier, as soon as it is darker than this value.

From FHEM `ASC_PrivacyUpValue_beforeDayOpen` and `ASC_PrivacyDownValue_beforeNightClose` are imported, also with
a brightness: `1800:600` means 30 minutes before opening or from 600 lx (*Time or brightness*), `1800` *By
time*, `-1:600` *By brightness*.

The sensor *Next privacy* shows the next privacy drive.

## Residents

Page *Residents and self defense*. *Sources of the house status* (global, profile or cover) and per cover
*Sources of the room status*. Every source is mapped to a state:

| Source | State |
|---|---|
| Person, device tracker | `home` = at home, otherwise absent; away longer than *Away longer than (gone)* = gone |
| Zone (e.g. `zone.home`) | 0 = absent, 1 or more = at home |
| Binary sensor, input boolean (bed, sleep mode) | on = asleep, off = awake |
| Alarm panel | away/vacation = gone, night = asleep, home/disarmed = at home |
| Sensor, select | states `asleep`, `gotosleep`, `awoken`, `home`, `absent`, `gone` |

*Own mapping of source values* maps more values, e.g. `Schlafen:asleep, Urlaub:gone`. Several sources:
asleep > going to sleep > awake > at home > absent > gone. A source that is unavailable keeps its last known
state.

Each cover uses the room status if it has sources, otherwise the house status:

- **Sleeping**: with *Close when the residents go to sleep* (default on) the cover drives to *Sleep position*
  (empty = closed), also by day. While the residents sleep there is no morning drive, no ventilation and no
  shading unless allowed (*… while asleep*).
- **Waking up**: with *Open when the residents wake up* (default on) the cover goes to its target by day.
- **Morning / evening drive**: *Always*, *only when someone is at home*, *only when nobody is at home* or
  *never* (ASC `ASC_Mode_Up`/`_Down`, uses the house status).
- New mode *Residents* for *Morning/Evening drive by*: open in the morning as soon as the residents are awake,
  close in the evening as soon as they sleep, between the earliest and the latest time (the latest time is
  the deadline).

### Guests

At the cover (page *Residents*): *Guests in this room* takes persons, device trackers or a switch/input
boolean (`home` or on = guest present). The switch **Guest present** at the cover sets a guest by hand.
*If a guest is present* (default *No morning drive*):

- *No morning drive*: the cover does not open in the morning (not for shading or privacy either); closing,
  ventilation and protection stay.
- *No morning and evening drive*: the schedule does not drive at all.
- *Only manual drives*: no automatic drives except force and protection (rain, waterdrop, wind, frost, self
  defense); *Not driven because* shows *Guest*.

When the guest is gone or the switch is off, the cover goes to its target at once (the morning opening is
caught up). Binary sensor *Guest* per cover.

## Self defense

With the switch *Self defense* of the central device on (default off), covers with an open or tilted window
close as soon as nobody is at home: when *gone* at once, when *absent* after the delay (mode *When nobody is
at home*). *Self defense closes every cover* includes covers without an open window. Self defense wins over
lock-out protection and manual override. When someone comes home or the window is closed, the cover goes to
its target again. Binary sensor *Self defense* per cover.

## Shading

Page *Shading*, default *off*. Turn it on with *Shading* = *Always* (or only when someone / nobody is at
home), best in the profile of the facade. The switch *Shading* of the central device turns it off for all.

**Conditions** (only when their sensor or threshold is set):

| Condition | Start | End (hysteresis) |
|---|---|---|
| Sun direction | between *from* and *to* (default 105–255°, also across north) | outside |
| Sun elevation | between *from* and *to* (default 25–90°) | outside |
| Brightness | from *Start from brightness* (35000 lx), optionally averaged | below *End below brightness* (20000 lx) |
| Outdoor temperature | from 18 °C | below 18 °C minus hysteresis (1 K) |
| Indoor temperature | from the threshold (empty = off) | below threshold minus hysteresis |
| Forecast temperature | today's maximum from the threshold (sensor or daily forecast of the weather entity) | below threshold minus hysteresis |
| Weather condition | state of the weather entity in the list (default sunny, partly cloudy) | not in the list |
| Own binary sensor | on | off |

*Must (all)* (default: all) and *Or (at least one)*: shading starts when all Must conditions and, if the Or
list has configured conditions, one of them are met. An unavailable sensor starts no shading but does not end
one either.

**Smart** (*Shading kind* = *Smart*, default *By the conditions*): shades only when it is warm enough, otherwise
the sun warms the room:

- outside now at least *Smart: from temperature* (default 23 °C; ends only below it minus the hysteresis), or
- a maximum of at least this temperature forecast for today **and** a minimum of at least *Smart: lowest at
  least* (default 10 °C, empty = not checked). After a cold night shading starts only when it really is that
  warm outside.

Maximum and minimum come from the daily forecast of the weather entity (e.g. DWD) or from the sensors *Forecast
temperature sensor* and *Sensor for the minimum* (page *Sensors*). The other conditions (sun,
brightness …) still apply. Works well with *Use the winter sun*. The attribute `smart_heat` of the sensor *Shading*
shows the decision.

**Sequence** as in ASC: none → *starts soon* (*Wait before shading*, default 10 min) → shading → *ends soon*
(*Wait before ending*, default 20 min) → none. When the sun leaves the area it ends at once (can be turned
off). Checked every minute, only by day and within *Shading from/until*. Several windows work with *Shading
only in these time windows*, e.g. `09:00-13:00 14:00-18:00` (as ASC_Shading_BetweenTheTime); then
*from/until* is not used.

**Driving**: to *Shading position* (30 %), to the alternative position while *Entity for the alternative
position* is on. *Shading only drives down* (default on). At the end the cover goes back to its target, but
only if it is still at the shading position (not after a manual drive or when it is closed); *Open again after
shading* off keeps it there until the evening. An open window wins (ventilation position).

**Heat protection**: from *Heat protection from* (outdoor temperature) the cover shades, also without sun,
and keeps it until the evening.

**Hot day** (*Hot day: shading position in the morning*, default off): when the forecast of today reaches
*Hot day from* (default 26 °C, forecast sensor or daily forecast of the weather entity) and, with *only with
sunny forecast*, one of the weather conditions for shading, the morning drive does not open completely but
goes straight to the shading position, as long as the sun will still shine on the window today (sun
direction and elevation of the shading). Nothing moves to shading at night, so the rooms can cool down as
much as possible. The cover stays at the shading position until the sun has passed the window or the normal
shading of the day ends; then it returns as after shading. The binary sensor *Hot day* per cover shows
whether it applies now.

**Horizon**: buildings and trees hide a low sun at different heights in different directions. Press the
button *Sun has left the window* of the cover at the moment the sun disappears behind something. The direction
and elevation of the sun become a point of the horizon (field *Horizon of the window*, e.g. `200:18, 230:25`,
editable there), and the shading ends at once. A new point within 3° replaces the old one. Between the points
the horizon is interpolated, beyond the outermost points their value holds for 15°. Below the horizon the
sun does not shine on the window, for shading, glare protection and the hot day.

**Shading by the depth of the sun**: with *Window sill above the floor* and *Window height* (per cover) and
*Sun may reach into the room*, the shading goes down only so far that direct sun falls at most that far over
the floor. It uses the profile angle of the sun to the *Window direction*. A high summer sun leaves most of the
window open, a low sun closes it to the shading position, never lower. The position is rounded down to 10 %
and changes at most every 15 minutes. With a sill of 90 cm, a window of 130 cm and 2 m, and the sun straight in
front of the window: 40° sun elevation gives 50 %, from 55° the cover stays open.

**Glare protection** (*Glare protection*, default off): when bright sun shines on the window (sun direction,
elevation and horizon of the shading), the cover goes to the *Glare position* (40 %) after *Glare protection
after* (5 min), whatever the temperature, also in winter. Bright means from *Glare from brightness* (50000 lx,
brightness sensor of the shading); without a brightness sensor a sunny weather decides. It ends below *Glare
ends below brightness* (35000 lx) after *Glare protection ends after* (20 min), at once when the sun leaves the
window. Only by day and not while nobody is at home. Together with shading the lower position wins. Binary
sensor *Glare protection* per cover.

**Brightness threshold by season** (default off): summer is much brighter than winter. With the switch
*Start from brightness* is the threshold in winter. Towards summer it rises to the *Summer threshold*
(50000 lx). Over the day it follows a sine: highest at noon, the *Minimum threshold* (20000 lx) at sunrise
and sunset. The end of the shading keeps its ratio to the start threshold. In the southern hemisphere
midsummer is in December.

**Low sun**: below *Low sun below* (e.g. 15°, empty = off) the *Low sun threshold* (3500 lx) applies to
shading and glare protection. A low evening sun blinds although the brightness sensor measures little.

**Heat build-up protection** (*Heat build-up protection: at least open*, empty = off): shading and glare
protection never go lower than this value, e.g. 10 %. Through the open slots the heat between shutter and
glass escapes. Night, sleeping, protections and manual drives still close completely.

**Facade group** (profile or cover, empty = none): covers with the same group name all go to the lowest
position one of them calculates while shading (shading position, depth of the sun, glare protection). The
facade looks even. When the shading of one cover ends, the others go back to their own position. Easiest in
the profile of the facade.

**Use the winter sun** (default off): in winter (binary sensor *Winter*, daily mean of the outdoor temperature
below the winter limit) the cover opens while the sun shines brightly on the window (sun direction, elevation,
horizon and brightness of the shading, without a brightness sensor a sunny weather). With an indoor temperature
sensor only while the room is cooler than *Winter sun up to room temperature* (22 °C). This also applies when
the cover would stay closed otherwise: without the morning drive while away or below the temperature limit
*Close below*. When the winter sun ends, the target applies again. Self defense, sleeping and privacy come
first.

**Nobody at home**: with *Nobody at home: heat limits lower by* (default 0 = off) AutoShuttersControl shades
earlier while the house status is absent or gone or the switch *Holiday* is on. Outdoor temperature, indoor
temperature and *Heat protection from* are then lower by that value. Example: heat protection from 25 °C and
3 K gives 22 °C while away.

The sensor *Shading* per cover shows the state and all inputs in its attributes (sun direction, elevation,
brightness, temperatures, forecast, weather condition).

## Slats

Page *Slats*, only with *Cover type* = Blind, for covers with a tilt position (or an own slat entity per cover). One slat position per drive
(open, closed, sleep, ventilate, comfort, shading, privacy); empty = the slats stay. *Shading steps by sun
elevation*: up to 4 steps `elevation:slats`, e.g. `20:70, 35:50, 50:30`; when the step changes during
shading only the slats are adjusted.

*Order*: position, then slats when the cover stands still (default, with a time limit) or after the wait, or
slats first, then position (Z-Wave). *Close the slats before a new setting* and an own *Tolerance of the
slats* are available too. Moving the slats by hand counts as a manual drive (not with an own slat entity).

**Slat angle from the sun** (default off): while shading AutoShuttersControl calculates from the sun
position and the slat geometry the angle that just keeps the direct sun out and lets in as much light as
possible, and adjusts the slats every minute in steps of 5 %. Settings: *Slat distance / slat width*
(default 0.9), the tilt positions for *horizontal* (100 %) and *vertical* (0 %), and on the page *Shading*
the *Window direction* (empty = middle of *Sun direction from/until*). With a high or sideways sun the slats
open further, with a low sun in front of the window they nearly close. The steps by sun elevation do not
apply then.

**Look through** (*Look through after*, empty = off): when shading ends and the *Wait before the end* is
running, the slats turn horizontal after this time (tilt position *horizontal*). The cover stays down, but you
can see out. It opens fully only when the wait before the end is over. Example: wait 20 min, look through after
5 min. If the sun comes back, the slats return to the shading tilt.

## Rain, wind and frost

Sensors on the page *Sensors*: *Rain sensor* (binary sensor, on = rain, or rain amount), *Wind speed* and
*Outdoor temperature*. The settings are on the page *Rain, wind and frost*. All protections have a hysteresis
and waits in both directions; an unavailable sensor keeps the last state.

**Without an own rain sensor: DWD Precipitation.** Instead of a rain sensor an entity of the
[DWD Precipitation integration](https://github.com/steigerbalett/ha-dwd-precipitation) (rain radar of the German
weather service) works as *Rain sensor* too:
- *Rain warning status* (dry / soon / rain, recommended): rain counts as rain, dry as dry. Whether *soon* (rain
  is about to come) already protects is set per protection: *Already at "rain soon"* for the waterdrop protection and
  for the rain protection (default off).
- *Rain warning* (binary sensor): on already at rain soon and while it rains.
- *Precipitation intensity now* (mm/h): rain above *Rain from*.

The radar is updated every 5 minutes on a 1 km grid. A rain warning for the location is added in the DWD
integration, and so is the lead time for *soon*.

- **Rain protection** (on by default): when it rains and the window is open, the cover drives to *Rain
  protection position* (default 0 %). Once per rain the event `autoshutterscontrol_rain_window` fires (and the
  extra action *Action at rain protection*), e.g. for a notification.
  - *Rain protection drives* (default *Only at the start of the rain*): the cover only drives if the window
    is open when the rain starts. If you open the window later while it rains (e.g. for airing), the cover
    stays, because that is on purpose. This also applies if you close and open the window again during the
    rain. At the next rain (after *Wait after the rain*) the start counts again. With *Always* it drives as
    soon as it rains and the window is open, in any order.
  - *Tilted window counts as* (default *Half (50 %)*): with a tilted window the cover drives only half the way to
    *Rain protection position* (with 0 %: to 50 %) and covers the upper, wider open part. *Open*: as an open
    window. *Closed*: only a fully open window gets rain protection. The rain protection never opens a cover
    further than it would be without it (e.g. at night).
  - *With lock-out protection* (default *Lock-out protection wins*): while the lock-out protection is active
    (door or window open) the rain protection does not drive. With *Rain protection limited* it drives
    anyway, but not further down than *Not further down than* (default 20 %), so you are not locked out.
  - *Back after the rain* (default *Previous position*): when it is dry again (after *Wait after the rain*) or
    the window is closed, the cover goes back to its position from before the rain protection, e.g. to the
    40 % you had set by hand.
  - If something else applies by now, it goes to the new target instead: the evening or morning drive was due
    in the meantime, shading started or ended, a manual override started or ended (also by a manual drive
    during the rain) or the positions changed.
  - With *Target state* it always goes to the current target (behaviour up to 0.6.0).
- **Waterdrop protection** (off by default, for awnings): drives to *Waterdrop protection position* when it rains, back after
  *Wait after the rain* (default 15 min). A closing drive of the other functions (evening, TV privacy) still
  goes further down.
- **Wind protection** (off by default, for venetian blinds and awnings): from *Wind from* (default 50 km/h)
  to *Wind position*; ends below threshold minus hysteresis (default 20) and after the wait (default 10 min).
  *Wind protection drives to*: *Wind position* (default), *Nearest end*, *Always open* or *Always closed*.
  With the last three the cover is only fully open or fully closed in a storm, a half open cover catches the
  wind. *Nearest end* takes the end nearest to what the other functions want now (open from 50 %, else
  closed). A cover moved by hand in between goes back to an end at once.
- **Frost protection** (off by default) below *Frost below* (default 2 °C): *Soft* closes only down to
  *Frost position*, *morning* / *afternoon* blocks drives until / from noon, *No drives at all* blocks everything
  except rain, wind and force.
- **Weather warnings** (global, group *Weather warnings*): *Storm warning* and *Hail warning* take binary sensors
  (on = warning) or warning level sensors (counts from *Warning from level*, default 2), e.g. the current
  warning level of the DWD integration. A storm warning counts as wind for every cover with wind protection,
  before the first gust arrives. At a hail warning every cover with *Hail protection* (default on) closes to
  the *Hail position* (empty = closed), awnings go in; afterwards back to the target.

- **Temperature limits** (off by default): *Close above outdoor temperature* and *Close below outdoor
  temperature*. The cover closes while the limit is passed and opens again when the temperature is 1 °C back.
  A manual override and an open window (ventilation) win.
- **Winter**: the binary sensor *Winter* of the central device is on while the mean outdoor temperature of
  the last 24 hours is below *Winter below* (default 12 °C, 1 °C hysteresis, attribute `mean_24h`). Set as
  the *entity of the alternative profile* it switches e.g. a profile *Winter* by itself.

Rain and wind protection win over manual override, self defence and all schedules. *Lock-out protection
hard* also makes rain and wind protection wait until the door is closed.

On the central device the binary sensors *Rain*, *Wind* and *Frost* show the global sensors; per cover
*Protection: waterdrops*, *Protection: rain at the window*, *Protection: wind* and *Protection: frost* show what
acts now.

## Special functions

Page *Special functions*; fields with entities exist only on the cover.

- **Force functions**: *Force close / open / ventilate / shading*, one entity each (input boolean, switch,
  binary sensor). While on, the cover holds the position, above all other rules (also with Automatic off or
  pause). Off: back to the target (*Go back after a force function*).
- **Pause entity**: while on, this cover does not move automatically; off: target.
- **Pause ends after** (minutes, empty = until switched off): the *Pause* switch turns itself off after this
  time, then the cover drives to its target.
- **Party**: switch *Party* of the central device (off by default). While on, all covers with *Respect
  Partymode* do not move automatically (protections still do); off: target. *Respect Partymode* is a setting per
  cover (page *Special functions* and a switch on the cover device); off = the cover also drives during the
  party. *Respect Adventmode* works the same way for the switch *Advent*.
- **Advent**: switch *Advent* of the central device (off by default). From the 1st Sunday of Advent until
  6 January (or 2 February) the evening closing waits until the button *Release deferred drives* or the action
  `autoshutterscontrol.release_deferred` releases it; the release lasts until the end of the day.
  - Period: *Advent mode from* = first Sunday of Advent (default), the Sunday before Advent (one week earlier) or *Own day* with *Own start*, e.g. `1.12.`.
    *Advent mode until* = 6 January (default), 2 February or *Own day* with *Own end*, e.g. `24.12.` or
    `15.1.`. Days as DD.MM., the period may span the new year.
  - If an own day is missing or invalid, the default applies and a repair issue appears.
  - *Advent position* (page *Positions*): when set, the closing does not wait but only goes down to this
    position, e.g. 30 %, so that the lights in the window can be seen.
- **Do not close in summer** (default off): between *Summer from* and *Summer until* (default `1.5.` to
  `30.9.`, global only) the evening drive does not happen, nor does the privacy drive. Protection, force,
  shading and the sleep mode of the residents still work. The logbook gives the reason "summer".
- **Emergency / smoke / alarm** (group *Emergency / smoke / alarm and panic*, global only): two kinds of input,
  both send all covers to their *Emergency position* (default 100 % = escape route clear), awnings retract:
  - *Emergency / alarm input*, e.g. an input boolean or a switch: at once, or after *Emergency / alarm after* (default 0 = at once).
  - *Smoke input*, e.g. smoke detectors, the smoke alarm of another integration or a siren: only when one stays
    on for *Smoke alarm after* (default 3 min); if it goes silent before, nothing happens.

  This wins over everything, also automatic off, pause, lock and lock-out protection. With *Emergency stays
  until reset* (default on) the emergency stays, even when the inputs are off again, until the button *Reset
  emergency* on the central device. Then all covers drive to their target. Binary sensor *Emergency* on the
  central device (attribute `pending_until` while a delay runs).
- **Panic**: *Panic input* (global only), e.g. a panic button (button, input button, event entity), a switch or
  a binary sensor. All covers close at once (closed position, awnings retract), also with the automatic off,
  pause or a lock. Only an open door with lock-out protection stays open, so nobody is shut out; it closes
  when the door is closed. With *Panic stays until reset* (default on; a pressed button always) it stays until
  the button *Reset panic* on the central device, otherwise until the switch is off. Then all covers drive to
  their target. The emergency wins over panic. Binary sensor *Panic* on the central device.
- **External trigger**: any entity with up to two values and one position each, e.g. a select *Cinema* → 0 %.
  When the value ends, the cover drives to its target.
- **TV privacy** (cover, group *TV privacy*): enter the **TV entities**: a media player (e.g. from Android TV),
  a switch, a binary sensor or a power sensor in W (on from *TV on from power*, default 20 W). While a TV is on
  and the brightness (sensors of the page *Sensors*) is at or below *TV privacy below brightness* (default
  1000 lx, without a brightness sensor: sun below 3°), the cover goes down to the *TV position* (empty = privacy
  position, evening), so nobody outside sees the screen. It only closes: neither its start nor its end
  opens a cover that it did not close itself (or keep from opening); one closed further by hand stays down. A
  closing drive (evening, residents asleep, night position) goes further down as usual. It stays until the TV
  is off, also when it gets brighter; then the cover goes back to its target (the position before, unless
  something else applies by now). With *Go back up after TV privacy* off it does not open at all then and stays
  down until the next drive of another function (e.g. in the morning).
  The cover only goes down once a TV is on at two checks in a row
  (at least 1 minute; a TV that reconnects often reports its old *playing* for a moment). ASC checks every
  minute whether the TV is still on. A TV entity that is *unavailable* or *unknown* keeps its last known state
  (a TV reports *off* before it drops off the network; a short network loss does not end the privacy), for at
  most 10 minutes, then it counts as off; *unavailable* never starts the privacy. A privacy that was on before a
  restart of Home Assistant stays while the TV integration is still starting (at most 10 minutes). Last
  reason *TV privacy*, flag in the overview.
- **Wake-up light** (cover, group *Wake-up light*): enter the sensor *Next alarm* of the Home Assistant app or a
  date/time helper under **Alarm clock**. *Open before the alarm* (default 15 min) before the alarm the cover
  opens in *Steps* (default 3) up to the *Wake-up position* (empty = open), also while the residents sleep and
  in quiet hours. Afterwards it stays there until the morning drive (at most 3 hours). Only with the switch
  *Morning drive* on. Last reason *Wake-up light*.
- **Wiggle**: button *Wiggle* per cover, *Wiggle all* on the central device, or the action
  `autoshutterscontrol.wiggle`: moves by *Wiggle by* (default 5 %) and back after *Wiggle wait*. Not counted as
  a manual drive.
- **Holiday**: switch *Holiday* of the central device (default off, e.g. from a calendar by an automation).
  The morning and the evening drive then shift every day by a random number of minutes up to *Holiday: shift
  the times up to* (default 30), morning and evening independently, different for every cover and the same
  after a restart. The shift comes after the earliest and latest times, so it may leave them. Holiday also
  counts as "nobody at home" for the heat limits and the glare protection.
  **Presence simulation** (group *Presence simulation*, default off): on holiday the cover goes *Simulated
  drives per day* times (default 2) by day to a random position (20–70 %) for 15–45 minutes and back, between
  one hour after the morning and one hour before the evening drive. Different for every cover and day. Only
  instead of "open by day": shading, protections, windows and privacy win. Last reason *Presence simulation*.
- **Lock**: select *Lock* per cover or the action `autoshutterscontrol.set_lock` with `mode` (`hold`,
  `open`, `closed`, `none`) and optionally `duration` in minutes, e.g. *Force closed* for 120 minutes on a
  movie night. *Hold*: no automatic drives except force and protection. *Force open/closed*: fully open or
  fully closed. Rain, waterdrop, wind and frost protection win. The lock ends after the duration, with *None*, with
  a manual drive or with the button *End manual override*; then the cover goes to its target. It survives a
  restart.
- **Hardware lock**: with *Lock-out protection hard* and an entity in *Hardware lock* (switch, lock, input
  boolean) the actuator is locked while the door is open and unlocked afterwards. The switch *Hardware lock*
  of the central device (on by default) turns this off. Instead of or in addition to the entity the *Action on
  hardware lock* (page *Extra conditions and actions*) can lock, with the variable `locked` (true/false), e.g.
  for the lock command of a Homematic actuator like ASC_LockOut_Cmd (inhibit, blocked, protection).

## Cover type

Page *Positions*, *Cover type* (cover only). The type brings matching values, as long as you do not set them on
the cover yourself (source `type`); a preset on the page *Window contacts* goes first.

| Type | Brings |
|---|---|
| Window (default) | nothing, as set |
| Window ground floor | self defense also with the window closed |
| Roof window | waterdrop protection on |
| Awning | see below |
| Blind | the page *Slats* (only for blinds) |
| Door | like the preset *Terrace door*: lockout protection, ventilate = fully open |
| Door ground floor | like Door, plus self defense also with the door closed |
| Curtain | no rain, wind, frost protection and self defense |

Covers of older versions with own slat settings become a blind on the update. From FHEM `ASC_ShuttersPlace` is
imported (`EG_window` → Window ground floor, `terrace` → Door, `awning` → Awning), a shutter with
`ASC_SlatPosCmd_SlatDevice` becomes a blind.

## Awnings

Page *Positions*, *Cover type* = **Awning** (cover only). For an awning 0 % means retracted and 100 % fully extended.

- Shading by day: the awning goes to *Awning extended* (default 100 %). The same conditions apply as for the
  shading of shutters (sun, brightness, temperature, direction).
- Otherwise and at night it retracts, as well as with wind, rain and frost, also during shading.
- Morning and evening drive, ventilation, lock-out protection, privacy and close by entity do not exist for
  awnings. Awnings are not part of any group.

## Groups

The central device has the cover entity **All covers** and one cover entity per profile, named like the
profile. With them you drive all covers or one facade from the dashboard, by voice assistant or in an
automation. The position of a group is the mean.

- Every command goes to the covers of the group one by one, with the minimum gap between commands.
- For the covers a command of the group counts as a manual drive.
- The lock-out protection still holds: a cover in front of an open door does not go down; the logbook notes it.
- A cover that cannot go to a position opens from 50 % and closes below.

## Extra conditions and actions

Page *Extra conditions and actions*, with the editors of Home Assistant:

- Conditions for all drives, for opening, closing, ventilation and shading. If it is false at drive time,
  the drive is skipped; *Drive to target* catches up. Force and protections are not affected. An invalid
  condition counts as false (warning in the log).
- Actions at each drive (variables `cover`, `position`, `reason`, `trigger`), at a manual drive
  (`position`), at the end of the override and at rain protection.

## Notifications

Global, page *Extra conditions and actions*, group *Notifications*:

- **Notify services**: the notify actions of your phones, separated by commas, e.g.
  `notify.mobile_app_pixel_8, notify.mobile_app_iphone`. The Home Assistant app shows the message with buttons.
- **Also as a notification in Home Assistant** (default off): the same messages in the notifications of Home
  Assistant (bell), without buttons; removed by itself when the cause is over.
- What is sent (each can be switched off, default on):
  - **Rain at an open window**: when rain protection acts at an open window. Button *Close* (drives the cover
    to the closed position).
  - **Cover stuck**: the drive check found the cover elsewhere, also after a second try. Buttons *Drive
    again* (to the target) and *Automatic off* (for this cover).
  - **Emergency and panic**: buttons *Reset emergency* and *Reset panic*.
  - **Storm and hail warning**: when a warning starts (page *Protection*, *Weather warnings*).
  - **Service due**: button *Service done*.

  A button only works while its notification is current (not after the cause is over or after a restart).

The texts are in the language of Home Assistant. Without notify services and without the Home Assistant
notification nothing is sent.

## Catching up after a restart or a failure

*Catch up missed drives* (page *Drive behaviour*):

- *After a failure* (default): if Home Assistant was off when a morning or evening drive was due, every
  cover drives to its target 45 seconds after the start. If the cover itself was unavailable, the missed
  drive is done as soon as it is back.
- *Always after a restart*: to the target after every start.
- *Never*.

Catching up uses all rules (override, lock-out, window …). The state (override, drives done, protections)
is kept in the storage of Home Assistant and survives every restart.

## Statistics and maintenance

- The diagnostic sensor **Drives** of every cover counts the drives of ASC; attributes: drives today, since
  the last service, motor run time in hours (from the way and the travel time), last service and last
  calibration.
- **Service after drives** (page *Drive behaviour*, group *Maintenance*, default 0 = off): after this many drives the
  binary sensor **Service due** turns on, with a logbook entry and a notification (button *Service done*). The
  button **Service done** of the cover counts again from 0.
- **Calibration every** (default 7 days, only with *Timed positions*): when the cover has not reached an end
  stop for this long, ASC closes it once more at night while it is closed anyway and should stay closed. So
  the assumed position is right again. 0 = off.

## Check, logbook and diagnostics

- **Plausibility check**: at the start and after every change AutoShuttersControl checks the effective
  settings of every cover and reports mistakes under *Settings → Repairs*, e.g. earliest time after the
  latest, 0:00 as latest closing time, swapped thresholds, waterdrop protection without rain sensor, or entities
  that do not exist. When fixed, the issue disappears.
- **Minimum interval between automatic drives** (page *Drive*, default 0 = off): after a drive the next
  automatic drive (schedule, shading, residents …) waits at least this many minutes and follows afterwards if it
  still applies. Protects the motor when clouds come and go. The overview shows until when it waits. Protections
  (rain, wind, frost, force, emergency), windows, lock-out protection and own commands never wait.
- **Drive check** (*Check every drive*, on by default): after the *Drive time* plus 10 seconds the cover
  must be at its position (± tolerance, at least 2 %). If it is still moving, it is checked again later. If it
  stands elsewhere, the command is sent once more; if that does not arrive either, the diagnostic sensor
  *Stuck* turns on and a repair issue appears. Both clear at the next drive that arrives. A manual drive in
  between cancels the check. Only for covers that report a position.
- **Logbook** (*Logbook entries*, on by default): an entry at the cover for every drive with its reason, for
  every drive deliberately not done (e.g. "did not drive (Evening closing): Pause") and for manual drives.
- The diagnostic sensor **Not driven because** shows why the last decision did not drive.
- **Diagnostics** (entry → three dots → *Download diagnostics*): per cover the effective settings and the
  last 50 decisions with all inputs (situation, wishes, residents, window, shading, protections).

## Overview

The overview matches the *ASC Configuration and Information Summary* of FHEM. It is available in two places:

- right in the integration: *Configure* → **Overview** (state when opened, open again to refresh), one block
  per cover so that it is readable in the narrow dialog;
- optionally as the page **AutoShuttersControl** in the sidebar (switch *Overview in the sidebar* on the page
  **Overview**, default off), as a large table with all columns, refreshed every 10 seconds. The overview in
  the dialog links to it.

For administrators the checklist **Getting started** is at the top: add covers, sensors of the house (optional),
first drive or simulation, card on the dashboard and window contacts (optional). Every step ticks itself off once
it is done and has a button to the right place. *Later* folds it to a link, *Hide* removes it for good.
Once every step is done, it disappears by itself. The button
*Show getting started* on the central device brings it back at any time.

It shows:

- on top sun azimuth and elevation, forecast today, house status, current brightness (with global brightness
  sensors), active protection (rain as soon as a cover has rain protection, wind, frost) and all global
  switches;
- per cover: next opening and next closing, morning/evening drive by, residents up/down, shading, party
  mode, lock-out, last drive (reason, position, time), position and slats, target with reason, not driven
  because, shading state since, window, residents, and notes such as pause, simulation, manual until, quiet
  hours, hot day, rain/waterdrop/wind/frost;
- **Linked sensors and values** (as the monitored devices, NOTIFYDEV, in FHEM): every entity of the
  settings with its current value and unit (e.g. brightness sensor 23000 lx, rain, wind, temperatures,
  window contacts, residents), the setting, who uses it (global and/or covers) and when it last changed. A click
  on the heading folds or opens the section (folded at first with the room tiles and in the easy view, stored in
  the browser). A
  missing entity shows *missing*. At the bottom left is the time of the data, at the bottom right the installed version of ASC. With *Show control* the global switches above the table (Automatic,
  Weekend times, Pause, Shading …) also become toggles. With *Show control* (administrators only) the setting
  becomes a select:
  the entity can be moved to another fitting field of the same page (e.g. from *Contacts open* to *Contacts
  tilted*) or the link can be removed. This applies to every cover, profile and the global settings that
  have it in this field.

On the sidebar page a click on a cover or an entity opens its dialog.

In the easy view of the settings **Room tiles** is the default, in the expert view the **Table**. The button
**Expert view** / **Easy view** at the top right switches between both (in this browser, also for *Edit covers*). With the room
tiles a thin frame encloses the covers of each Home Assistant area (area of the cover or of its device, else *No
room*), one tile per cover with a picture, position → target, next opening and closing, the reason of the
target and coloured hints (e.g. *Not driven because*, pause, protections). Below is the **Day** from 0 to 24 h:
night (dark), privacy (hatched), sun on the window (yellow, from the direction and elevation limits of the
shading), the drives (blue) and now (red). Hover over it for the times. The **Table** with all columns is still
there.

The **?** next to the name opens **Why?**: every function that wants something right now with its position and
priority (highest first), which one decides and what holds the cover back (with *until*).

With *Show control* **View** appears at the top: *Room tiles* or *Table*, with the tiles *Rooms side by side*
(default on: the rooms fill the width of the page, the covers of a room stay in one row and only wrap when the
page is too narrow), and *Icons in the info bar* (default
on; the values of the bar with icons instead of names, the name is in the tooltip). Below are two rows of check
boxes (the columns only in the table). **Info bar** chooses the values above the table: outdoor temperature, wind and rain (on by default),
and on request the kind of today (workday, day off, calendar holiday, Holiday), the season (winter with the
24 hour mean, covers on their alternative profile) and the sun times. There are also buttons for all
covers: *All to target*, *End all overrides* (only while a cover has a manual override), *Release
deferred drives* (only while the switch *Advent* is on) and *Pause 1 h*.

**Columns** chooses which columns of the table are shown (default: all but *Party mode*, *Residents* and
*Day*). All choices apply to this browser, *Default* resets them.

The tab **Sun** shows a compass from above: the outer circle is the horizon, the middle straight overhead,
north at the top. The orange line is the path of the sun today with the time every two hours, the dot the sun
now. For every cover with shading a coloured area shows where the sun is on the window (sun range and
elevation limits of the shading), the line the window direction. *Window* picks one cover. So you see at a
glance whether the sun range and the elevation limits fit.

Hover over column headers, switches, fields and buttons: a tooltip explains them. The link **Help** at the top
right opens the [help](help.md) with step-by-step guides on GitHub.

### Edit covers

The page in the sidebar (switch it on with *Overview in the sidebar* on the page *Overview*) has the tabs
**Overview**, **Global**, **Sun** and **Edit covers** at the top. The last one shows all covers as a table with profile and the number
of own values.

- **Edit**: all pages as in the dialog, every field with the inherited value and where it comes from.
  *Global* deletes the own value, *Undo* takes back a change. Conditions and actions stay in the dialog.
- **Several at once**: tick covers → *Edit selected*. Only the fields you change are saved, for every selected
  cover. Fields in which the covers have different values say so.
- **Add**: choose covers from Home Assistant, optionally with a profile.
- **Duplicate**: new covers with the profile and the own values of another one. Window contacts and room
  sensors are not copied.
- **Remove**: takes covers out of AutoShuttersControl. The covers themselves stay.

The values are then stored exactly where the dialog stores them. Only administrators can change anything.

## Dashboard card

AutoShuttersControl brings two cards. They are loaded automatically, without an entry under *Resources*. After
the first installation reload the page in the browser once. Then you find them in the dashboard under *Add
card* → *Custom*:

- **AutoShuttersControl**: all or selected covers as *Grid*, *List* or *Compact*.
- **AutoShuttersControl cover**: one cover, fits into any section.

Every cover shows a window with the curtain at the current position, a dashed line at the target, the target
with its reason, *Not driven because* and the next drives. Below are the buttons Open, Stop, Close, *Drive to
target* and *Control by ASC*. During an override this button shows ✋. A click on it ends the override,
otherwise it switches the automatic of the cover. While the lock-out protection is active, the card asks before
closing. A click on the name opens the dialog of the cover.

Everything can be set in the card editor, also as YAML:

```yaml
type: custom:autoshutterscontrol-card
title: Covers
layout: grid          # grid, list or compact
covers:               # empty: all
  - cover.living_room
  - cover.kitchen
show_reason: true     # target and reason
show_times: true      # next drives
show_buttons: true
show_automatic: true
confirm_lockout: true # ask before closing at an open door
```

```yaml
type: custom:autoshutterscontrol-cover-card
entity: cover.living_room
```

## Import from FHEM

The names in FHEM and in Home Assistant may differ: you choose the mapping. Step by step with
the commands: [setup guide](setup.md#10-moving-from-fhem).

**Everything at once**: Options → *Import from FHEM*:

1. Paste the output of `list -r TYPE=AutoShuttersControl` and `list -r ASC=[12]` from the FHEM command line,
   the *Raw definition* of the devices (`defmod` and `attr`, several one below the other) or the whole
   `fhem.cfg`. Only `define`, `defmod` and `attr` lines are read, and of those only the ASC attributes. Other
   attributes such as `room`, `icon`, `userattr` or `webCmd` are skipped without a message.
2. Choose a Home Assistant cover for each FHEM shutter. Suggestions come from similar names.
3. Choose entities for the FHEM devices in the attributes (sensors, window contacts, residents).
   A window contact (`ASC_WindowRec`, also several) becomes a contact "open" with a binary sensor, and a window
   sensor with a state text with any other entity. If FHEM has `ASC_WindowRec_subType threestate` but the
   contact in Home Assistant is only a binary sensor, the import says so: a binary sensor knows no "tilted".
   Many integrations also offer a sensor with a state text for it.
4. The summary shows what is imported and what cannot be transferred (Perl code, unknown attributes).
   Covers that are already set up stay unchanged unless *Update covers that are already set up* is on.
   Submit creates the covers and saves the global settings. Every value has a check box (all checked at
   first); an unchecked value is not imported. The same applies to the import of a single cover.

The attributes of the ASC device become global settings, those of the shutters cover settings.
`ASC_autoShuttersControlMorning`, `…Evening` and `…Comfort` set the switches *Morning drive*, *Night drive*
and *Comfort* of the central device. `ASC_ShuttersPlace terrace` sets the preset *Patio door*, `awning` the
type *Awning*. Values all
shutters share move to the global settings; values that only repeat the default are dropped.

**One shutter**: on the cover *Reconfigure* → *Import from FHEM*. Paste the output of
`list -r <name in FHEM>` or the *Raw definition* of the device. With several shutters in the text you choose one. Then map its devices; the list shows every value
that is taken over. Values that equal what the cover inherits stay inherited. *Delete the own values of this
cover first* starts from scratch. *Submit* saves it.

## Export and import

Options → *Export* shows all settings as text (YAML): global, all profiles and all covers with their profiles.
Select, copy and keep it, e.g. as a file. Options → *Import* reads such a text back, also in another
installation:

- Profiles are matched by name, covers by their entity. Missing profiles are created, missing covers too if the
  entity exists.
- *Replace instead of adding* off: only the values in the text are set, everything else stays. On: what is not
  in the text goes back to the default or to inherit.
- Unknown fields and values outside the limits are not taken over and are shown first.

On a profile or cover, *Reconfigure* also offers *Export* and *Import*, for this one only. This copies the values
of one cover to another. An export of everything works here too: the entry with this entity or this name is
used. *Submit* saves it.

## Manual override

A drive that did not come from AutoShuttersControl (app, button, wall switch, other automation)
starts a manual override. AutoShuttersControl recognises its own drives by the Home Assistant
context; position reports during the *drive time* after its own command also count as its own. Up to three
drive times (at least 3 minutes) this also applies to reports while the cover is still moving towards the
target, and to the report with which it arrives (up to 5 % off). So slow covers and delayed reports of Shelly
or Homematic do not become manual drives. If it stops on the way or goes back, it is a manual drive. Why a
manual drive was detected is shown in the attribute `detail` of the sensor *Last drive reason*: position,
previous position, target and start of the last own drive, seconds since that drive and whether a user
started it.

- *Blocked during the override*: which drives wait (default: ventilation and shading, as in ASC).
- *The override ends*: after a duration (default 20 min), at a fixed time, at the next scheduled
  drive, or only by hand (button *End manual override*).
- *Opening by hand counts as morning drive*: opened by hand between the earliest opening and the
  scheduled time: no second morning drive that day. The same for closing.
- *Manual drive to a known position keeps the automatic* (default off): when a manual drive ends at *Open
  position*, *Closed*, *Shading*, *Sleep* or the *Night position* (± tolerance, at least 2 %), there is no
  override. The logbook notes it. Good for buttons that only go fully up or fully down.

Like ASC_blockAscDrivesAfterManual: tick everything in *Blocked during the override* (open, close,
ventilate, shading), *The override ends* = after a duration with the minutes you want, and turn on *Manual
drive to a known position keeps the automatic*. The import from FHEM sets it up this way.

## Rules

- *Opening never drives down*, *Closing never drives up* (ASC direction rule).
- Tolerance: within this distance a position counts as reached; nothing is driven.
- Delay: fixed plus random seconds before a scheduled drive (FHEM `ASC_Drive_DelayStart` and `ASC_Drive_Delay`,
  global `ASC_shuttersDriveDelay`).
- *Staggered drives* (global only, default 0): covers that are due at the same time start one after the
  other, the set number of seconds apart (radio, power). Force, waterdrop, wind and rain protection always drive
  at once.
- *Minimum gap between commands* (global only, default 0 = off): between two commands to any cover there are
  at least this many seconds, also for groups and protection drives. Helps with radio such as Homematic or
  Somfy when many commands at once get lost.
- *Quiet hours from/until* (page *Drive behaviour*, a fixed time or from an `input_datetime`/time entity,
  also across midnight): no automatic drives, except force, rain, waterdrop, wind and frost protection and self
  defense. *Ventilate in the quiet hours* (default on) still moves the cover to the ventilation position for
  an opened window. At the end of the quiet hours the cover goes to its target. Binary sensor *Quiet hours*
  per cover.
- *Simulation* (switch at the central device for all, at the cover for one): AutoShuttersControl decides and
  logs everything as usual but does not drive ("would drive to 30 % (Shading), simulation" in the logbook,
  event `autoshutterscontrol_drive` with `simulation: true`). The diagnostic sensor *Simulated drive* shows
  the last one. Drives by action (`autoshutterscontrol.drive`) still happen.
- *Intermediate positions by travel time* (default off): for covers without position feedback that only know
  open, close and stop (e.g. Somfy RTS, simple relays). Before, they went fully open or closed for an
  intermediate position. With the switch the cover drives in the right direction and stops after the matching
  time: the way in percent times *Travel time all the way up* or *… down* (empty = *Drive time*).
  AutoShuttersControl remembers the position. After a manual drive it is unknown, and the cover counts as fully
  open or closed again. Measure the travel times as exactly as possible.

## Entities

The names are short and built by topic (*Morning …* before *Night …*, *… position*, *Protection: …*,
*Weather: …*, *Sun: …*), because Home Assistant sorts the entities of a device alphabetically and cuts long names.

**Central device**: switches Automatic, Morning drive, Night drive, Drive times on weekends and
holidays, Pause (catch up afterwards), Simulation (log only), Comfort, Shading, Self defense, Party, Advent,
Hardware lock, Holiday; sensor House status; binary sensors Weather: rain, Weather: wind, Weather: frost,
Weather: winter, Emergency, Panic; cover *All covers* and one group per profile; diagnostics: sensors Sun: azimuth,
Sun: elevation (calculated from the location of Home Assistant), Weather: maximum today (forecast) (global
forecast sensor or daily forecast of the global weather entity), binary sensors Weather: sunny (weather now in
the list of the shading) and Weather: hot day (forecast) (from *Hot day from*); buttons Recalculate times, All
covers to target, Wiggle all, Release deferred drives, Reset emergency, Reset panic, Show
getting started.

The entities of a cover are on the device of the real cover (e.g. the Shelly or Homematic actuator), as
with the helpers of Home Assistant. A cover without a device (e.g. a template cover) gets an own device
"ASC ‹name›" below the central device.

**Per cover**:
- Controls: switch *Control by ASC* (off = ASC does not drive this cover, only force and emergency); buttons
  Drive to target, End manual override, Wiggle and Sun has left the window.
- Configuration: switches Pause (catch up afterwards), Simulation (log only) and Guest present; select Lock.
- **All settings as entities** (only with *Settings as entities*, settings page *Overview*, default off; off a
  cover has about 240 entities and 13 sub-devices fewer, the integration page, the start of Home Assistant and
  the recorder stay light, and you set everything in the dialog and on the overview page): they are on one
  sub-device per page of the cover dialog, e.g. "Living room · Shading" or
  "Living room · Window contacts". They are listed on the device page of the cover under *Connected devices*.
  Each sub-device has the button *Reset to inherited values* for the values of this page. Only fields that pick
  entities, conditions or actions stay in the dialog *Edit covers*.
- Numbers, times and texts show the effective value: with nothing set on the cover, the one from the profile or
  the global settings (attribute `source`). A value you set here applies to this cover only. An empty text
  field takes the inherited value again.
- Sensors: binary sensors Day, Manual override, Self defense, Protection: waterdrops, Protection: rain at the window,
  Protection: wind, Protection: frost, Force function, Hot day, Quiet hours, Guest, Glare protection and
  (diagnostic) Stuck. Sensors Next morning drive, Next night drive, Next privacy, Last drive
  reason, Target, Not driven because, Window, Residents, Shading, Simulated drive.

**Only for the diagnosis** (off by default, turn on under *Entities* of the device): per cover *Target*,
*Not driven because*, *Shading* and *Simulated drive*; on the central device *Sun: azimuth*, *Sun: elevation*,
*Weather: maximum today*, *Weather: sunny* and *Weather: hot day*. They change often and would otherwise fill the
database and history; AutoShuttersControl still uses all values internally. The update to 0.12.4 turns them off
once. Fast changing attributes (sun position, measured values, `effective_config`) are not stored in the history.

**Pause (catch up afterwards)**: nothing is driven, the target is still tracked; when the pause ends the cover
drives to its target. With *Pause ends after* (page *Special functions*, global, in the profile or on the
cover) the pause turns itself off after this time; the attribute `until` of the switch shows when.
**Simulation (log only)**: ASC decides and logs as usual but does not drive (see *Special functions*).
Automatic or *Control by ASC* off: nothing is driven, and nothing happens when it is turned on again.

**Link to the settings**: in the device info of the central device the link opens the page
AutoShuttersControl. On the settings devices of a cover (e.g. "Living room · Shading") and on its own ASC device
it opens *Edit covers* with this cover, also when the page is not in the sidebar (administrators only). The device
of the real cover belongs to its own integration (e.g. Shelly) and stays unchanged; AutoShuttersControl does not
appear there as a second integration, because a device belongs to one integration only in Home Assistant.

## Actions

| Action | Purpose |
|---|---|
| `autoshutterscontrol.drive` | Drive to a position or a named position (`open`, `closed`, …). |
| `autoshutterscontrol.apply_target` | Drive to the current target using all rules. |
| `autoshutterscontrol.recalculate` | Recalculate the drive times. |
| `autoshutterscontrol.clear_override` | End the manual override. |
| `autoshutterscontrol.set_option` | Set one setting of covers or of a profile; without value it inherits again. |
| `autoshutterscontrol.wiggle` | Move covers a little and back (function check). |
| `autoshutterscontrol.release_deferred` | Advent: do the closing deferred today now. |
| `autoshutterscontrol.set_lock` | Lock covers (`hold`, `open`, `closed`), optionally for `duration` minutes; `none` ends it. |

All actions take `entity_id` (the controlled covers) and/or `profile` (name); empty means all.

Events: `autoshutterscontrol_drive` (every drive, with `reason` and `trigger`) and
`autoshutterscontrol_manual` (manual drive detected) and `autoshutterscontrol_rain_window` (rain with an open
window, with `window`, `position`, `driven`, `blocked_by`).

## FAQ

**Why does a cover not move?** The sensor *Not driven because* and the logbook of the cover show the reason.
The sensor *Target* shows what would apply now and, in `effective_config`, where every value comes from.

**After a manual drive the cover no longer moves automatically.** That is the manual override. It ends
after the configured time or with the button *End manual override*.

**Can I switch AutoShuttersControl off for a while?** Switch *Pause (catch up afterwards)* (the target is
tracked and driven to afterwards, with *Pause ends after* also for a fixed time) or *Automatic* on the central device or *Control by ASC* on the cover (nothing happens, not
even when turned on again).

**Do I need profiles?** No. They save work when several covers share the same deviations, e.g. one facade for
shading.

**Can FHEM and Home Assistant run in parallel?** Yes, but control a cover from one side only. Otherwise each
side detects the drives of the other as manual drives.

## Translating

Each language is one file in `custom_components/autoshutterscontrol/translations/`. Field texts are
written once in `options.step.<section>`; run `python script/expand_translations.py` to copy them
into the profile and cover pages. Pull requests with new languages are welcome; see
[translating.md](translating.md).

## Thanks

AutoShuttersControl for HA (ASC) rebuilds the functions of the FHEM module AutoShuttersControl. Many thanks to its author **CoolTux**:

> AutoShuttersControl for FHEM
>
> (c) 2018-2026 Copyright: Marko Oldenburg (fhemdevelopment at cooltux dot net)

From the FHEM module, special thanks goes to:

- Bernd (Cluni): this module is based on the logic of his script "Rollladensteuerung für HM/ROLLO inkl. Abschattung und Komfortfunktionen in Perl" ([FHEM forum](https://forum.fhem.de/index.php/topic,73964.0.html))
- Beta-User for many tests, many suggestions and good discussions
- pc1246 write english commandref
- FunkOdyssey commandref style
- sledge fix many typo in commandref
- many User that use with modul and report bugs
- Christoph (christoph.kaiser.in) Patch that expand RegEx for Window Events
- Julian (Loredo) expand Residents Events for new Residents functions
- Christoph (Christoph Morrison) for fix Commandref, many suggestions and good discussions

The FHEM module grew in the FHEM forum. Thanks to everybody who tested, reported bugs and contributed ideas there,
among them Karflyer (daily maximum temperature from the forecast), enno (temperature for shading), hexenmeister
(position by the sun), Papaloewe, dk3572, moonsorrox and eurofinder, and Beta-User for the CommandTemplate
([forum](https://forum.fhem.de/index.php/topic,123659.0.html)). The threads:

- [Betatester für neues Modul AutoShuttersControl gesucht!](https://forum.fhem.de/index.php?msg=845404) (from September 2018)
- [Neues Modul zum automatisierten steuern von Rolläden](https://forum.fhem.de/index.php?msg=858357) (from October 2018)
- [Rolllos automatisiert steuern – Version 0.8.x](https://forum.fhem.de/index.php/topic,105390.msg1030321.html)
- [Rolllos automatisiert steuern – Version 0.10](https://forum.fhem.de/index.php/topic,112325.msg1067845.html)

### Ideas from other projects

These projects gave ideas for further functions. No code was taken from any of them.

| Project | License | Ideas for |
|---|---|---|
| Blueprint [Cover Control Automation (CCA)](https://community.home-assistant.io/t/cover-control-automation-cca-a-comprehensive-and-highly-configurable-roller-blind-blueprint/680539) | – | list of functions for the rebuild (e.g. alternative profile, force functions) |
| [helgeklein/ha-smart-cover-automation](https://github.com/helgeklein/ha-smart-cover-automation) | MIT | simulation, staggered drives, automatic slat angle, quiet hours, hot day, time from an entity, diagnostic sensors (0.7.3) |
| [abroeders/smart-shutter-control](https://github.com/abroeders/smart-shutter-control) | Apache-2.0 | drive check, horizon points, shading depth from the window geometry, glare protection, temperature limits, winter, holiday shift, lock with duration, storm end positions (0.9.0) |
| [Fab29-690/ha-shutter-captain](https://github.com/Fab29-690/ha-shutter-captain), modelled on [ioBroker shuttercontrol](https://github.com/simatec/ioBroker.shuttercontrol) | GPL-3.0 | command gap, group covers, emergency input, door and window presets, night position, golden hour, dashboard card, awnings (0.10.0) |
| [Mikasmarthome/SmartShading](https://github.com/Mikasmarthome/SmartShading) | MIT | seasonal lux threshold, low sun, export/import, heat build-up protection, facade groups (0.11.0) |
| [starwarsfan/shadow-control](https://github.com/starwarsfan/shadow-control) | MIT | look-through stage at the end of shading, winter sun, intermediate positions by drive time (0.11.0) |
| [basbruss/adaptive-cover](https://github.com/basbruss/adaptive-cover) | MIT | minimum interval between automatic drives, irradiance sensor in W/m² (1.1.1) |

### Foundations

- The icon uses a shutter from the OpenAutomation icon set (CC BY-SA 3.0 DE) and the FHEM logo, details in
  [NOTICE.md](../../NOTICE.md).
- [Home Assistant](https://www.home-assistant.io/) and the library [astral](https://github.com/sffjunkie/astral)
  (Simon Kennedy) for the sun positions.
