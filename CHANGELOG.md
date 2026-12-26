# Changelog

## 2026.12.7

This release contains 2026.12.7-beta.1 to beta.3 (details below), in short:

- **TV privacy only closes**: neither its start nor its end opens a cover any more that TV privacy did not close
  itself (or keep from opening). A cover closed by hand stays down when the TV is switched off.
- **Go back up after TV privacy** (new, page *Special functions*, group *TV privacy*, default on = as before): off
  leaves the cover down when the TV is switched off, until the next drive of another function (e.g. in the morning).
- **TV privacy starts and holds more reliably**: the cover only goes down once a TV is on for at least 1 minute;
  *unavailable* never starts the privacy and holds it for at most 10 minutes, also over a restart of Home Assistant.
- **Help texts** for about 50 settings that had none; ASC is in the HACS default list, the guides say so.

## 2026.12.7-beta.3

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **TV privacy only closes**: neither its start nor its end opens a cover any more that TV privacy did not close
  itself (or keep from opening). Before, a cover closed by hand went up when the TV was switched off, and with an
  open window the start of the privacy could lift a cover to the ventilation position.
- **Go back up after TV privacy** (new, page *Special functions*, group *TV privacy*, default on = as before): off
  leaves the cover down when the TV is switched off, until the next drive of another function (e.g. in the morning).

## 2026.12.7-beta.2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **TV privacy after a restart**: a privacy that was on before Home Assistant restarted now stays while the TV
  integration is still starting (TV *unavailable*, nothing known yet), at most 10 minutes. Before, it ended at the
  start and the cover went up and down again.
- **Help texts**: about 50 settings that had no explanation under the field now have one (times, positions,
  brightness and sun elevation, shading and glare, slats, wind and frost, Advent and summer, conditions).
- **Install**: ASC is in the HACS default list now; README and setup guide no longer describe a custom repository.

## 2026.12.7-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **TV privacy**: the cover only goes down once a TV is on at two checks in a row (at least 1 minute), so a
  *playing* that a TV reports for a moment when it reconnects no longer starts it. *Unavailable* or *unknown*
  never starts the privacy, and while it holds it keeps the last known state for at most 10 minutes, then the
  TV counts as off (a TV that drops off the network without reporting *off* no longer keeps the cover down).
  ASC checks every minute whether the TV is still on. A power sensor counts from its first value above the limit.

## 2026.12.6

This release contains 2026.12.6-beta.1 and the changes of 2026.12.5 (details below), in short:

- **Settings as entities** is now **off by default**. Behaviour change: on the update ASC removes the setting
  entities and the sub-device per settings page of every cover, unless *Settings as entities* was switched on
  (settings page *Overview*). Automations or dashboards that use such an entity: switch it on, the entities come
  back with the same IDs.
- Behaviour: the debug log is off by default in this release.

From 2026.12.5 (released just before, contained here as well):

- **Settings as entities** (new): off removes the setting entities and the sub-device per settings page of
  every cover; the integration page, the start of Home Assistant and the recorder get much lighter.
- **Overview page**: button *Expert view* / *Easy view* at the top right; *Settings as entities* is on the page
  *Overview* of the settings dialog.

## 2026.12.6-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Settings as entities** is now **off by default**. Behaviour change: on the update ASC removes the setting
  entities (numbers, switches, selects, times, texts) and the sub-device per settings page of every cover, unless
  *Settings as entities* was switched on in the settings (page *Overview*). Automations or dashboards that use
  such an entity: switch it on before or after the update, the entities come back with the same IDs.
- Help (EN, DE, FR) and README: *Settings as entities* default off.

## 2026.12.5

This release contains everything from 2026.12.5-beta.1 to 2026.12.5-beta.2 (details below), in short:

- **Settings as entities** (new, default on): off removes the setting entities and the sub-device per settings
  page of every cover, the integration page, the start of Home Assistant and the recorder get much lighter.
- **Overview page**: button *Expert view* / *Easy view* at the top right; *Settings as entities* is on the page
  *Overview* of the settings dialog.
- Behaviour: the debug log is off by default in this release.

## 2026.12.5-beta.2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Overview page**: new button *Expert view* / *Easy view* at the top right, next to *Show control*. It switches
  the view in this browser (also for *Edit covers*); room tiles or table and the folded *Linked sensors and
  values* follow it.
- Fix: *Settings as entities* (2026.12.5-beta.1) was missing on the page *Overview* of the settings dialog; it is
  there now, below *Debug log*, also in the easy view.

## 2026.12.5-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Settings as entities** (new, settings page *Overview*, default on): off removes the setting entities of the
  covers (numbers, switches, selects, times, texts, about 240 per cover) and the sub-device per settings page.
  The integration page, the start of Home Assistant and the recorder get much lighter (in a test with one cover: 68 instead
  of 290 entities and 2 instead of 14 devices); everything is set in the dialog and on the overview page
  as before. Automations that change a setting entity stop working while it is off.
- Help (EN, DE, FR): *Integration page slow: fewer entities*.

## 2026.12.4

This release contains everything from 2026.12.4-beta.1 to 2026.12.4-beta.3 (details below), in short:

- **Overview page**: default view *Room tiles* in the easy view, *Table* in the expert view; a thin frame per
  room and *Rooms side by side* (default on); *Linked sensors and values* can be folded; smaller **?** in the
  table. Fix: overview page and settings editor no longer share one stored view in the browser.
- **TV privacy**: an *unavailable* TV keeps its last known state again (a TV reports *off* before it drops off
  the network; a short network loss no longer ends the privacy).
- **Integration page**: ASC no longer folds its covers there (it patched an internal element of the Home
  Assistant frontend; from the review of the submission).
- README: badge *Marketplace | HACS Default*.
- Behaviour: the debug log is off by default in this release.

## 2026.12.4-beta.3

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Integration page**: ASC no longer folds its covers on *Settings → Devices & services → AutoShuttersControl*.
  It did so by patching an internal element of the Home Assistant frontend (`ha-config-sub-entry-row`, private
  field `_expanded`), which can change with any Home Assistant release (from the review of the submission). The
  covers are shown as Home Assistant shows them; the arrow in front of a cover folds it.
- README: badge *Marketplace | HACS Default* instead of *Custom*.

## 2026.12.4-beta.2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **TV privacy**: a TV entity that is *unavailable* or *unknown* keeps its last known state again (back to the
  behaviour before 2026.12.3-beta.8). A TV reports *off* before it drops off the network, so it is recognised as
  off; a short network loss while watching no longer ends the privacy. A TV that is unavailable since the start
  of Home Assistant counts as off.

## 2026.12.4-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Overview page, default view**: *Room tiles* in the easy view of the settings, *Table* in the expert view
  (until a view is chosen under *Show control* → *View*). Fix: the overview page and the settings editor stored
  their views under the same name in the browser, so choosing *Room tiles* could switch the editor to the expert
  view and the other way round. A view stored by an earlier version is no longer used.
- **Room tiles**: a thin frame encloses the covers of each room. New *Rooms side by side* (*Show control* →
  *View*, default on): the rooms fill the width of the page, the covers of a room stay in one row and only wrap
  when the page is too narrow.
- **Linked sensors and values** can be folded with a click on the heading; folded at first with the room tiles
  and in the easy view (stored in the browser).
- Table: the **?** (*Why?*) next to the name is smaller and grey until the mouse is over it.

## 2026.12.3

This release contains everything from 2026.12.3-beta.1 to 2026.12.3-beta.12 (details below), in short:

- **New names**: the protection at the open window is now the **rain protection**, the former rain protection
  (awnings) is the **waterdrop protection**; settings keep their values. Page order: rain at the window, wind,
  frost, waterdrops.
- **Debug log** (why ASC drives or not, last 1000 lines in the diagnostics): on by default in betas, off in
  releases.
- **Easy view simpler**, help checked, **help in French**; covers folded on the integration page.
- **TV privacy**: the cover goes down while a TV is on in the dark; an unavailable TV counts as off.
- **Emergency / smoke / alarm** with delays and **panic** (all covers close, button *Reset panic*).
- **Overview page**: icons for every entity, **room tiles**, **day timeline**, **Why?** dialog, info bar with
  icons, tab **Sun** with a compass.
- **Wake-up light** before the phone alarm, **storm and hail warnings** (DWD or binary sensors).
- **Notifications** to phones with buttons and in Home Assistant.
- **Presence simulation** on holiday, **drives statistics**, **service reminder** and **calibration** of timed
  covers.
- Fixes from the review of the Home Assistant brands/HACS submission and an own review: lock-out action is
  carried out (queued), units in the panel escaped, reading the editor settings is admin only, FHEM import and
  icons read in the executor, extra actions as background tasks with their own context, no `DeviceInfo`
  deprecation warnings with Home Assistant 2026.12.
- Review of this release: a button of a notification only works while that notification of ASC is open; a
  `mobile_app_notification_action` event fired by hand, or a button of an old notification after a restart, is
  ignored (logged).
- Behaviour: the debug log is off by default in this release.

## 2026.12.3-beta.12

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Presence simulation on holiday** (new, page *Special functions*, group *Presence simulation*, default off):
  while the switch *Holiday* is on, the cover goes *Simulated drives per day* times (default 2) by day to a
  random position (20–70 %) for 15–45 minutes and back; different for every cover and day. Only instead of
  "open by day". Last reason *Presence simulation*, flag in the overview.
- **Statistics and maintenance** (new): diagnostic sensor *Drives* per cover (total; attributes today, since the
  last service, motor run time). *Service after drives* (page *Drive behaviour*, group *Maintenance*, 0 = off)
  turns on the binary sensor *Service due* with a logbook entry and a notification; button *Service done*.
- **Calibration of timed covers** (*Calibration every*, default 7 days): a cover with *Timed positions* that has
  not reached an end stop for this long is closed once more at night while it is closed anyway.
- Notifications: *Service due* (button *Service done*).
- The icons of the overview page are read when the page asks first, not at the start (a test flaked).
- Help (EN, DE, FR): presence simulation, drives and service.
## 2026.12.3-beta.11

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Notifications** (new, global, page *Extra conditions and actions*, group *Notifications*): messages to
  phones via *Notify services* (e.g. `notify.mobile_app_pixel_8`) with buttons in the Home Assistant app, and
  optionally as a notification in Home Assistant. Rain at an open window (button *Close*), cover stuck (buttons
  *Drive again*, *Automatic off*), emergency and panic (button *Reset*), storm and hail warning; each can be
  switched off. Texts in the language of Home Assistant.
- Help (EN, DE, FR): messages to the phone.
## 2026.12.3-beta.10

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Wake-up light** (new, cover, page *Special functions*): with the sensor *Next alarm* of the Home Assistant
  app (or a date/time helper) under *Alarm clock* the cover opens in steps before the alarm (*Open before the
  alarm* 15 min, *Steps* 3, *Wake-up position* empty = open), also while the residents sleep and in quiet
  hours, and stays open until the morning drive (at most 3 hours). Only with the switch *Morning drive* on.
  Last reason *Wake-up light*.
- **Weather warnings** (new, global, page *Protection*): *Storm warning* counts as wind for every cover with
  wind protection, before the first gust. *Hail warning* closes every cover with *Hail protection* (default on)
  to the new *Hail position* (empty = closed), awnings go in. Binary sensors or warning level sensors (e.g. DWD,
  from *Warning from level*, default 2). Shown in the overview, diagnostics and the debug log.
- Help (EN, DE, FR): wake-up light, weather warnings, and how to control the covers by voice (Assist, Alexa,
  Google: no setting needed, expose the groups *All covers* and the profile groups).
## 2026.12.3-beta.9

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Icons**: every ASC entity has its own icon, also per state (e.g. *Last drive reason* shows a sunrise for
  the morning drive, a raindrop for rain protection, a padlock for a lock), and the actions have icons.
- **Overview page: room tiles** (new default view): one tile per cover, grouped by the Home Assistant area, with
  a picture, position → target, next drives, the reason and coloured hints. *Show control* → *View* switches
  between *Room tiles* and *Table* (stored in the browser).
- **Day timeline** in every tile (and as optional table column *Day*): night, privacy, sun on the window, the
  drives and now.
- **Why?**: the **?** next to a cover shows every function that wants something, with position and priority,
  which one decides and what holds the cover back.
- **Info bar with icons** (*Show control* → *Icons in the info bar*, default on).
- **New tab Sun**: compass with the path of the sun today, the sun now and the sun range of every window
  (direction and elevation limits of the shading).
## 2026.12.3-beta.8

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **TV privacy**: a TV entity that is *unavailable* now counts as off. Before, the last known state counted, so
  a TV that drops off the network when switched off (e.g. Android TV) could keep the cover at the TV position.
  After a restart ASC checks at once whether a TV is still on. Diagnostics and debug log show the states of the
  TV entities.

## 2026.12.3-beta.7

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Emergency / smoke / alarm** (new group *Emergency / smoke / alarm and panic* on the page *Special
  functions*): besides the *Emergency / alarm input* (as before, at once; new *Emergency / alarm after*, default
  0) there is a **Smoke input** (smoke detectors, the smoke alarm of another integration, a siren): the covers
  only go to the emergency position when it stays on for *Smoke alarm after* (default 3 min); if it goes silent
  before, nothing happens. Binary sensor *Emergency* has the attribute `pending_until` while a delay runs.
- **Panic** (new): *Panic input* (panic button as button, input button or event entity, or a switch / binary
  sensor): all covers close at once, also with the automatic off, pause or a lock; an open door with lock-out
  protection stays open. Stays until the new button *Reset panic* (*Panic stays until reset*, default on).
  New binary sensor *Panic*, last reason *Panic*.
- Help: emergency / smoke / alarm and panic (EN, DE, FR).

## 2026.12.3-beta.6

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **TV privacy** (new, page *Special functions*): while a TV is on (media player such as Android TV, switch,
  binary sensor or power sensor, on from *TV on from power*, default 20 W) and the brightness is at or below
  *TV privacy below brightness* (default 1000 lx; without a brightness sensor: sun below 3°), the cover goes down
  to the *TV position* (empty = privacy position, evening), so nobody outside sees the screen. It only closes,
  stays until the TV is off and then goes back to the target. An evening or other closing drive still closes as
  usual.
- **Waterdrop protection**: a closing drive of the other functions (evening, TV privacy) now goes further down
  instead of stopping at the waterdrop protection position (checked for every temporary position: rain at the
  window already did so; wind keeps its position on purpose, force, lock, trigger and emergency are commands).

## 2026.12.3-beta.5

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

Own review before the next submission (rights, escaping, event loop, settings against the code):

- **Lock-out action** runs queued: lock and unlock come one after the other, a quick open and close of the door
  can no longer end with the actuator locked (with a slower lock command the unlock could overtake it).
- **Extra actions** run as background tasks with their own context: an action that waits (delay, wait for a
  trigger) no longer holds up the start or stop of Home Assistant, no warning "Running script requires passing
  in a context" in the log, and actions that still run are stopped when ASC is unloaded.

## 2026.12.3-beta.4

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

Fixes from the review of the Home Assistant brands/HACS submission:

- **Lock-out action** (*Action on lock-out*, e.g. to lock a Homematic actuator) is now carried out while the door is
  open; it was defined and documented, but silently ignored.
- **Panel**: the unit of a sensor in the info bar (temperature, wind, rain) is escaped, so HTML in an entity
  attribute can no longer run in the panel.
- **Editor**: reading the stored settings (`editor/data`, `editor/level_data`) is admin only, like all other editor
  commands.
- **FHEM import**: the matching of FHEM devices to entities runs in the executor, so a large FHEM configuration with
  thousands of entities no longer blocks Home Assistant.

## 2026.12.3-beta.3

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Home Assistant 2026.12: no more deprecation warnings about `DeviceInfo` in the log (`DeviceInfo.keys()` /
  unpacking and setting `DeviceInfo['via_device_id']`, which stop working in 2027.12). The devices are built from
  keyword arguments, which works from Home Assistant 2026.10 on as before.

## 2026.12.3-beta.2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **Debug log** on by default in beta versions, off in releases (as before: page *Overview* of the settings).
- **Easy view simpler**: no *Export*, *Import* and *Reset* in the menu (expert view only); the times of
  days off only once they differ from the default (easy view: 42 main settings); details of a function that no
  profile or cover uses (e.g. *Wind from* and the wind sensor without wind protection, *Frost below* without
  frost protection) stay hidden in the global settings. Values already set stay visible and keep their value.
- **Help** checked and updated (German, English): expert-view fields marked, *Wait after the rain* explained,
  lock-out protection and waterdrop/wind protection corrected, new section *Debug log*.
- **Help in French** (`docs/fr/aide.md`), linked in the README and as **Help** on the overview page when Home
  Assistant runs in French.

## 2026.12.3-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- **New names**: the protection at the open window (formerly *water protection*) is now the **rain
  protection**, the former *rain protection* (for awnings, without a window) is the **waterdrop protection**.
  Only the texts change, every setting keeps its value.
- **Page Rain, wind and frost**: the rain protection at the open window is at the top (no longer in a folded
  group), then wind, frost and waterdrop protection. Same order on the page Positions and in the overview.
- **Debug log** (page *Overview* of the settings, off by default): writes why ASC drives or does not drive
  (sensor values, protections with their waits, window changes, decisions, drive commands) into the Home
  Assistant log and the last 1000 lines into *Download diagnostics*.
- **Integration page**: the covers are folded when the page opens (each cover brings a dozen devices, the
  open list made the page long and slow). The arrow in front of a cover opens it.
- Fix: the settings dialog no longer overwrites values that were saved meanwhile elsewhere (view switched in
  a cover dialog, overview page).

## 2026.12.2

This release contains everything from 2026.12.2-beta.1 to 2026.12.2-beta.7 (details below), in short:

- **Easy view** (new default) and **expert view** of the settings: the easy view shows 46 main settings on
  nine pages, everything already changed stays visible. Switch in the dialog menu or in *Edit covers*.
- **Water protection**: drives only at the start of the rain (default), tilted window counts as *Half (50 %)*
  (new default), *Open* or *Closed*, choice for the lock-out protection, never opens a cover further than
  it would be without it.
- **DWD Precipitation** as rain source, optionally already at "rain soon".
- **Privacy**: optional *On days off from the workday time*.
- **Overview page**: water and brightness in the header, choosable columns and info bar values (weather, kind
  of day, season, sun times) with *Show control*, buttons *All to target*, *End all overrides*, *Release
  deferred drives*, *Pause 1 h*, and the installed version at the bottom right of *Linked sensors and
  values*.
- **Help**: tooltips everywhere and a help page with step-by-step guides.
- Edit covers: no extra dropdown entry for the inherited value.
- Behaviour changes: water protection no longer drives when the window is opened during the rain and, with the
  lock-out protection active, no longer drives by default (choose *Always* / *Water protection limited* for
  the previous behaviour). Existing settings are converted.

## 2026.12.2-beta.7

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- New **easy view** (default) and **expert view**. The easy view shows only 46 main settings on nine pages
  (schedule, brightness, sensors, positions, window, shading, privacy, rain/wind/frost, manual override).
  Everything that differs from the default or has an own value on a profile or cover stays visible, hidden
  values stay as they are. Switch in the dialog with the menu entry *Switch to the expert view* / *Switch to
  the easy view* (for all dialogs), and in the tab *Edit covers* with the button *Expert view* / *Easy view*
  (remembered in the browser).
- The expert view shows every page and field as before, also *Import from FHEM*.

## 2026.12.2-beta.6

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Privacy: new setting *On days off from the workday time* (default off). On days off the morning privacy
  starts at the time of a workday, and the cover stays in the privacy position until the morning drive of the
  day off.
- Overview page: the choice of info bar values and columns is shown with *Show control* (no extra buttons).

## 2026.12.2-beta.5

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Water protection: *Tilted window counts as* has the new choice *Half (50 %)*, now the default. With a tilted
  window the cover drives only half the way to *Water protection position* (with 0 %: to 50 %) and covers
  the upper, wider open part. *Open* gives the previous behaviour.
- Water protection never opens a cover further than it would be without it (e.g. a cover closed for the
  night stays closed).
- Overview page: **Columns** chooses the columns of the cover table by check box (default all but *Party
  mode* and *Residents*), stored in the browser.
- Overview page: **Info bar** chooses the values above the table by check box, stored in the browser. New:
  outdoor temperature, wind and rain (shown by default, each can be hidden), kind of today (workday, day off,
  calendar holiday, Holiday), season (winter with the 24 hour mean, covers on their alternative profile) and
  sun times (these three on request).
- Overview page, with *Show control*: buttons *All to target*, *End all overrides* (only while a cover has a
  manual override), *Release deferred drives* (only while the switch Advent is on) and *Pause 1 h* (new
  websocket command `autoshutterscontrol/pause`).

## 2026.12.2-beta.4

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Overview page: the header shows *water* (as soon as a cover has water protection) instead of the global rain
  protection, and the current brightness of the global brightness sensors.
- Tooltips: column headers, global values, switches, controls and buttons of the overview page, fields and
  buttons of *Edit covers*, the global settings tab and the dashboard card explain themselves on hover.
- Help: new page with step-by-step guides on GitHub (`docs/de/hilfe.md`, `docs/en/help.md`), linked as **Help**
  in the header of the overview page, in the menus of the settings dialogs and in the README.

## 2026.12.2-beta.3

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Rain source DWD Precipitation: a rain sensor with the states dry / soon / rain (e.g. *Rain warning status* of
  the DWD Precipitation integration) can be used instead of a rain sensor. New settings *Already at "rain soon"*
  for the rain protection and for the water protection (default off): drive already at *soon*, before the rain
  arrives. Without them *soon* keeps the current state.
- Documentation: which DWD entities fit (rain warning status, rain warning, precipitation intensity now).

## 2026.12.2-beta.2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Edit covers: dropdowns no longer have an extra entry for the inherited value. The inherited value is
  marked in its own entry, e.g. *on (default)* and *off* instead of *Default (on (default))*, *on* and
  *off*. Choosing the marked entry removes the own value. Only when several covers with different
  inherited values are edited together the separate entry remains.

## 2026.12.2-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Water protection: new setting *Water protection drives*: *Only at the start of the rain* (default) drives
  only if the window is open when the rain starts; opening the window later while it rains (e.g. for airing)
  no longer drives the cover. *Always* keeps the previous behaviour.
- Water protection: *Tilted window counts as* *Open* (default) or *Closed* replaces the list of window
  states.
- Water protection: *With lock-out protection*: *Lock-out protection wins* (default, no drive) or *Water
  protection limited* (drives, but not further down than *Not further down than*, default 20 %). Replaces
  *Water protection closes completely despite the lock-out*.
- Behaviour change: with the lock-out protection active the water protection no longer drives to the
  ventilation position by default. Existing settings are taken over: tilted not in the list = *Closed*,
  *closes completely despite the lock-out* on = *Water protection limited* with 20 %. Backups of older
  versions are converted the same way.

## 2026.12.1

This release contains everything from 2026.12.1-beta.1 to 2026.12.1-beta.4 (details below) and a new choice
for the morning privacy, in short:

- New setting *Morning: start* for the privacy before the morning drive: *By time* (minutes before opening),
  *By brightness* (from the earliest opening as soon as it is bright enough), *Time and brightness* (default:
  within the minutes before opening and bright enough, both must be met) or *Time or brightness* (whichever
  comes first, as in FHEM and as before). With only one of the two values set, *Time and brightness* uses
  that one. Only the fields of the chosen way are shown. The FHEM import sets it from
  `ASC_PrivacyUpValue_beforeDayOpen` (`1800` = by time, `-1:600` = by brightness, `1800:600` = time or
  brightness).
- Behaviour change: covers with both minutes and a brightness for the morning privacy now need both (new
  default). Choose *Time or brightness* for the previous behaviour.
- FHEM import checked against the FHEM module: `ASC_TempSensor` is the outdoor temperature, positions of
  `ASC 1` shutters are converted (0 = open in FHEM), slat values (`30:75`) and the slat device, saved states
  (`setstate`: ascEnable, controlShading, partyMode, selfDefense, sunriseTimeWeHoliday, hardLockOut,
  ASC_Enable), weekend time, random delay, wind and rain defaults and the second external trigger.
- Internal: the runtime is split into the folder `runtime/`.

## 2026.12.1-beta.4

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

No change in behaviour; internal clean-up for easier maintenance:

- The runtime of the integration (one file with 5000 lines) is split into the folder `runtime/`: the manager,
  the cover controller and its parts (drive times, protection, special functions, shading, decisions, driving,
  window contacts, overview) each in its own file.
- Tests run with a fixed version of `pytest-homeassistant-custom-component`; Dependabot proposes updates.

## 2026.12.1-beta.3

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- FHEM import takes the saved states (`setstate` lines of `list -r`): `ascEnable`, `controlShading`,
  `partyMode`, `selfDefense`, `sunriseTimeWeHoliday` and `hardLockOut` become the switches *Automatic*,
  *Shading*, *Party*, *Self defense*, *Drive times on weekends and holidays* and the hardware lock of the
  central device; `ASC_Enable` of a shutter becomes the switch *Automatic* of the cover. Each can be
  deselected in the summary.
- FHEM import takes slat values: `ASC_Shading_Pos 30:75` (also open, closed, sleep, ventilate, comfort and
  privacy position) sets the slat position of that position; `ASC_SlatPosCmd_SlatDevice dim:DEVICE` maps the
  slat device to the slat entity of the cover.

## 2026.12.1-beta.2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- FHEM import: the waiting time of `ASC_rainSensor` (`CLOSEDPOS:WAITINGTIME`) is the wait after the rain
  before the shutter drives back, as in FHEM. 2026.12.1-beta.1 took it as the wait before the rain
  protection.

## 2026.12.1-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

FHEM import checked attribute by attribute against the FHEM module:

- `ASC_TempSensor` is the outdoor temperature (before: indoor). On a shutter it is the outdoor sensor of
  that cover, which FHEM uses for its shading.
- Shutters with `ASC 1` (FHEM: 0 = open, 100 = closed): all positions are converted to the Home Assistant
  scale (100 = open). Before, they were taken over unchanged.
- Positions with a slat value or a fixed command (`30:75`, `30:Beschattung`) are no longer skipped; the
  position before the colon is used.
- `ASC_Time_Up_WE_Holiday` only sets the earliest opening on days off, like in FHEM. The latest opening comes
  from the workday, so that the sun can still decide on weekends.
- `ASC_shuttersDriveDelay` is the global random delay (`ASC_Drive_Delay`) as in FHEM, no longer the staggered
  drive.
- `ASC_WindParameters`: `-1` switches wind protection off for the shutter; without a position the shutter
  drives to its open position (FHEM default); a position like `ASC_Closed_Pos` no longer skips the whole
  attribute.
- `ASC_rainSensor`: without a hysteresis the rain protection ends at 0 like in FHEM; the waiting time
  (`CLOSEDPOS:WAITINGTIME`) is taken over; without a position a shutter uses its closed position.
- `ASC_ExternalTrigger`: the second value and position (`VALUEACTIVE2:POSACTIVE2`) are taken over.

Covers that were imported before keep their values. A new import (all at once or per cover) applies the
corrections. A temperature sensor that was imported as indoor sensor can be moved in the table *Linked
sensors and values* with *Show control*.

## 2026.12.0

New version numbers: from now on like Home Assistant, year.month.number (2026.12.0, 2026.12.1 …, 2027.1.0).
Home Assistant and HACS see 2026.12.0 as newer than every 1.x version, the update is offered as usual. Betas
are named like `2026.12.1-beta.1`.

This release contains everything from 1.1.1-beta.1 to 1.1.1-beta.11 (details below) and the new mode *Not by
ASC*, in short:

- New mode *Not by ASC* for the morning and evening drive: ASC does not drive the cover then. The day still
  runs from sunrise to sunset for shading, privacy and protections; after shading by day the cover goes back
  up. The overview and the sensors show no next drive for it.
- New preset *Only shading* (e.g. an awning only for shading): no morning or evening drive, shading always
  on, no residents, self defense, ventilation, lock-out, frost, advent or party function. Choose it when
  adding covers (dialog and page *Edit covers*) or load it with the button *Preset: only shading* when editing
  covers.
- Settings dialogs: every page is saved with *Submit*, closing with the X no longer loses changes, *✔ Done*
  closes the dialog. The pages are shorter: important fields at the top, the rest in collapsed groups, rarely
  needed values in the group *Expert*.
- Adding covers is a quick start with window contact and window direction; adding or removing covers no
  longer reloads the whole integration, and saving no longer stalls Home Assistant.
- New: mode *Schedule helper*, fallback for days without an alarm, brightness sensors in W/m², minimum
  interval between automatic drives, lock of the opposite drive after a brightness drive.
- Overview: global switches as toggles with *Show control*, move or remove linked entities, the reason when
  shading cannot start, *Used by* wraps.
- Empty special values take the general value of the same level first (e.g. times of days off take the
  workday times).
- FHEM import lists every value with what happens to it, reads `ASC_WindowRec_subType`, and old window fields
  are repaired at start.
- Less writing to the disk (alive time every 15 minutes), no refresh of cards and overview in background tabs.

Nothing changes in the stored settings; an update from 1.1.0 or a 1.1.1 beta needs no steps.

## 1.1.1-beta.11

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Settings pages are shorter: the important fields are at the top, the others in collapsed groups (for
  example *Shading*: Sun position and window, Brightness, Temperature and weather, Glare protection, Winter,
  Times and delays). Rarely needed values are in the group *Expert* at the end of a page. On a profile or
  cover a group opens by itself when it holds an own value. Nothing changes in the stored settings.
- Adding covers is a quick start: besides the covers and the profile you can set the window contact (for a
  single cover) and the window direction right away. Everything else is inherited; all settings stay under
  *Reconfigure*.
- Home Assistant's *Advanced mode* in the user profile is not used for this: Home Assistant marks it as
  outdated and recommends such groups instead.

## 1.1.1-beta.10

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Settings dialogs: every page is saved as soon as you click *Submit*, globally and on an existing profile or
  cover. Closing the dialog with the X no longer loses changes. The last menu item is now *✔ Done* and only
  closes the dialog. A new profile or cover is still created with *✔ Done*, because it needs its name first.

## 1.1.1-beta.9

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Less writing to the disk (SD card): the time Home Assistant last ran (for catching up missed drives) is
  saved every 15 minutes and at shutdown instead of every minute. Before, the whole state file was written
  1440 times a day.
- Cards and overview page no longer ask for new data while the browser tab is in the background and refresh
  when it is shown again. Several cards on one dashboard share one refresh every 30 seconds.

## 1.1.1-beta.8

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Overview: with *Show control* the global switches (Automatic, Weekend times, Morning drive, Night drive,
  Pause, Comfort, Shading, Self defense, Party, Advent, Hardware lock, Simulation, Holiday) become toggles
  (administrators only).
- Linked sensors and values: the column *Used by* wraps, a long list of covers no longer makes the row very
  wide.

## 1.1.1-beta.7

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Linked sensors and values: with *Show control* an administrator can move an entity to another fitting field
  of the same page or remove the link, for every cover, profile and the global settings at once.
- Window fields repaired: up to 0.12.3 the FHEM import put binary sensors into *Window sensors with a state
  text*, where their on/off never counted as open. At start they move to *Contacts open*, other entities from
  the contacts to the window sensors with a state text.
- Linked sensors no longer list a field that only takes over the general field (e.g. shading brightness
  sensors from the brightness sensors).

## 1.1.1-beta.6

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- An empty special value takes the general value of the same level first, then the inherited special value:
  times of days off take the workday times, sleep position the closed position, morning privacy the evening
  privacy, alternative shading position the shading position, shading brightness sensors the brightness
  sensors. Example: a cover with own workday closing times no longer closes on a day off at the global
  16:00. The editor shows the general value as the source.
- Settings saved while new covers were being set up are no longer missed.
- Test that every own value of a cover beats the profile and the global settings.

## 1.1.1-beta.5

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Brightness: the closing threshold may now be above the opening threshold (e.g. close at 55 lx in the
  evening, open from 25 lx in the morning). New setting *Lock the opposite drive* (page Brightness and sun
  elevation, default 60 minutes): after a morning or evening drive by brightness the opposite drive by
  brightness waits at least this long. The repair issue *brightness thresholds swapped* only appears when the
  windows for opening and closing overlap and the lock is off.
- Thanks: the documentation now thanks the testers and threads of the FHEM forum and lists every project that
  gave ideas, with license and version. The README keeps the thanks to CoolTux and links there.
- Window fields with clearer names: *Contacts open (binary sensor, on = open)*, *Contacts tilted (binary
  sensor, on = tilted)* and *Window sensors with a state text (open / tilted / closed)*. The last one also fits
  a sensor that only knows open / closed.
- FHEM import reads `ASC_WindowRec_subType`. If a window is `threestate` in FHEM but its contact in Home
  Assistant is only a binary sensor, the import report says that tilted cannot be recognised that way.

## 1.1.1-beta.4

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Clearer names of the time entities of a cover: *Morning earliest (workday)* … *Night latest (day off)*
  (German *Öffnen frühestens (Arbeitstag)* … *Schließen spätestens (freier Tag)*). Entity IDs stay the same.
- Morning/evening by *Entity* (e.g. next alarm of the phone app): new setting *Morning/Evening without a time
  from the entity or schedule* for days without an alarm: latest morning / earliest evening time (as before),
  *as mode Time* or *as mode Sun*. The offset (e.g. −10 = 10 minutes before the alarm) is documented.
- New mode *Schedule helper*: a "Schedule" helper of Home Assistant gives the times per weekday (start of the
  first block opens, end of the last block closes, plus offset; not limited by the earliest/latest times).
  Changes of the helper apply at once. Repair issue when the mode has no helper.
- Brightness sensors in W/m² (solar irradiance) work as an alternative to lux for every brightness setting
  (morning/evening, privacy, shading): the value times *Conversion W/m² to lx* (page Sensors, default 120)
  is compared with the lux thresholds.
- *Minimum interval between automatic drives* (page Drive, default off): an automatic drive (schedule,
  shading, residents …) waits until this many minutes have passed since the last drive, then follows if it
  still applies. Protections, windows, lock-out protection and own commands never wait. The overview shows
  *next drive after the minimum interval HH:MM*.

## 1.1.1-beta.3

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Adding or removing covers no longer reloads the whole integration. Only the new covers are set up and
  their entities added; the other covers keep running. With about 230 entities per cover a reload had to
  remove and create every entity of every cover. Measured with 18 covers: adding 3 covers 1.5 s → 0.3 s.
  A new or removed profile, a changed cover type (shutter/blind) or another device of the cover still
  reload the integration.
- *Edit covers*: after adding, duplicating or removing, the page shows the result as soon as the covers
  run, instead of waiting a fixed time.
- Overview, column *Shading info*: when shading cannot start, the reason is shown below the state:
  **INFO: shading is switched off globally** (switch *Shading* of the central device, highlighted), shading
  off for this cover, not for the current residents status, outside the shading time, or at night.

## 1.1.1-beta.2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Home Assistant no longer stalls for seconds after saving or adding covers. One save that changes several
  covers (editor, FHEM import) used to set up every cover again once per changed cover, and adding covers
  reloaded the integration once per new cover (an FHEM import of 20 shutters: 20 reloads). Now a save reacts
  once, only covers whose settings really changed are set up again, and adding covers reloads once. Measured
  with 20 covers: saving all 1.5 s → 0.1 s, adding 3 covers 6.5 s → 1.7 s.
- *Edit covers*: while saving, adding, duplicating or removing, a wait indicator (spinner and running bar)
  covers the page until the covers are set up again.
- FHEM import in *Edit covers*: right after *Read* the list **These values come from FHEM** shows every value
  with what will happen to it (*will be entered*, *already so*, *as inherited*, *will be inherited again*),
  before *Enter values*. It follows changes of the entities.
- Repair issues of a cover that no longer apply disappear after a reload of the integration too (they stayed
  until the next restart).

## 1.1.1-beta.1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- FHEM import in *Edit covers*: after *Enter values* the list **Taken from FHEM** shows every value from FHEM
  with its page and status (*entered*, *already so*, *as inherited*, *inherited again*), not only the notes
  about devices without an entity and attributes that are not transferred. A click on the page opens it; on
  phones one block per value.
- FHEM import in the dialog (one cover and the whole house): the summary also lists the FHEM values that are
  the same as the inherited or global ones and therefore stay inherited.
- Betas are now named like `1.1.1-beta.1` instead of `1.1.1b1`. Home Assistant and HACS compare versions with
  AwesomeVersion, which does not see e.g. `1.1.10` as newer than `1.1.10b1`, so no update would be shown. A test
  checks the scheme.

## 1.1.0

End of the 1.1 beta. Everything from 1.1.0b1 to 1.1.0b5 (details below), in short:

- Welcome checklist for new users on the page *AutoShuttersControl*, with *Later*, *Hide* and a button on the
  central device to show it again.
- FHEM import for one cover in *Edit covers*; better suggestions for window contacts; values that all shutters
  share become global settings.
- Overview with more details (thresholds, shading brightness, window open since, blocked until, residents,
  position changes), tab *Global* with every global setting, editing of the global settings and the profiles
  on the page, every cover setting on the sub-device of its page.
- Holiday calendar: days with an all-day or multi-day event drive like the weekend (global, profile or cover).

New in 1.1.0:

- Overview: the column *Control* (quick switches *Automatic*, *Pause*, *Lock*) is hidden; the button *Show
  control* shows it, so that nothing is switched by accident.
- Overview, *Shading info*: why the sun is not on the window, with the values, e.g. "sun too low (16.4° <
  25°)", "sun not in the window direction (320°)", "sun too high", "sun behind an obstacle". Before it only said
  "sun not on the window".
- Overview, column *Shading*: the direction of the window and the sun range, e.g. "window 180° S · sun 87–297°".
- Overview, *Position*: only the time of the last change (without "changed").
- Phones: the tabs of the page are in their own row below the title and scroll sideways; the page no longer gets
  wider than the screen. The name column of the overview stays visible while the table scrolls sideways.
- Large screens (4K): the page is at most 2400 px wide and centred, the edit form at most 1400 px.
- Dashboard card, layout *Grid*: the buttons stay in one row on small tiles.
- FHEM import of the window direction: `ASC_Shading_InOutAzimuth` wins over the old `ASC_Shading_Direction`
  with `ASC_Shading_Angle_Left`/`_Right` (current FHEM ignores those); the old angles default to 85° as in FHEM
  (was 75°), and an asymmetric range keeps the real direction as *Window direction*. A shutter that shades in
  FHEM without any of these attributes gets the FHEM default 95–265°.

## 1.1.0b5

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- New: **Holiday calendar** (page *Sensors*). A calendar from Home Assistant, e.g. school holidays: on every day
  with an all-day or multi-day event the covers drive like on the weekend, with the times of days off, e.g. to
  sleep longer. It can be set globally, in a profile (e.g. for a room) or on a single cover; several calendars
  are possible. *Holiday events containing* counts only events with this text in the title. Short events
  (under 20 hours) do not count. A holiday beats the workday sensor. The calendar is read at the start, on every
  change and otherwise every 15 minutes, once for all covers.
- Overview: "holiday (weekend times)" at a cover on such a day.

## 1.1.0b4

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Overview: below *Morning by* / *Evening by* the thresholds of the brightness and sun elevation modes in small
  grey text (e.g. "≥ 800 lx · ≥ 3°").
- Overview: *Linked sensors and values* shows each entity once; several settings of one entity are combined
  (as *Used by*).
- New tab *Global* on the page *AutoShuttersControl*: every global setting by page, values that are only the
  default marked as such. For every user; administrators can edit them right there (*Edit*, same form as *Edit
  covers*, *Default* removes a value).
- *Edit covers* lists the profiles below the covers; administrators edit a profile (name and values) in the same
  form.
- Overview, more details in small grey text: shading with the brightness against the threshold and whether the
  sun is on the window; window open since; *Not driven because* until when (manual override, lock, pause);
  residents with the persons or devices that give the status; position with the time of its last change.
- Overview: new column *Control* with quick switches per cover: *Automatic* (Control by ASC), *Pause* and *Lock*.
- Welcome checklist: *Card on the dashboard* is also checked when the card is on a dashboard that was not
  opened since the update.
  `lovelace` is listed in `after_dependencies` of the manifest (hassfest *[DEPENDENCIES]*).
- FHEM import of the whole house: covers that are already set up are updated by default. FHEM values that end
  up in the global settings (because all shutters share them, e.g. *Morning by: brightness*) replace the old own
  value of the cover, so the cover inherits them.
- Every setting of a cover is now on the sub-device of its page, e.g. *Morning from brightness* on "Living room ·
  Brightness and sun elevation", the times on "Living room · Schedule". Before, the most used values sat on the
  device of the cover and were missing on their page. The cover device keeps the switches (Control by ASC,
  Pause, Simulation, Guest present), the select Lock, the buttons and the sensors. Entity ids stay the same;
  *Reset to inherited values* of each page now covers all of its values.

## 1.1.0b3

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- FHEM import: for window contacts the suggestion is the contact (binary sensor with device class window, door
  or opening), no longer the battery of the same device. Diagnostic entities and batteries are never suggested
  for a sensor field; the entity has to fit the field (domain, device class), the name of the device counts too.
- *Edit covers* on the page *AutoShuttersControl*: **Import from FHEM** for one cover. Paste the output of
  `list -r`, check the suggested entities, *Enter values*: the values appear as marked changes in the form and
  are saved with *Save*.

## 1.1.0b2

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Welcome checklist: *Later* folds it to the link *Show the getting started checklist*, *Hide* removes it for
  good. Once every step is done, it disappears by itself, the link too.
- Button *Show getting started* on the central device (configuration): brings the checklist back at any time,
  also when every step is done, with a notification that links to the page.

## 1.1.0b1

Beta: HACS offers it once *Show beta versions* is switched on for the repository.

- Welcome checklist for new users at the top of the page *AutoShuttersControl* (administrators): add covers,
  sensors of the house (optional), first drive or simulation, card on the dashboard, window contacts
  (optional). Every step checks itself from the configuration; the card counts once it is shown on a dashboard.
  Each open step has a button to the right place. *Hide* removes it, a link at the bottom brings it back.
- After adding the integration the message points to *Add covers*, the checklist and the getting started guide.

## 1.0.1

- New page *Getting started* (docs/en/getting-started.md, docs/de/erste-schritte.md): the first cover in ten
  minutes.
- New user guide for everyday use (docs/en/usage.md, docs/de/bedienung.md): what the covers do by themselves,
  driving by hand, the switches, typical situations and why a cover (does not) drive.
- README: how to import the settings from FHEM. Setup guide: current sensor names. No code changes.

## 1.0.0

First stable release. Everything from the pre-releases 0.1 to 0.12.5, in short:

- One integration for all covers: morning and evening drives by time, sun, brightness or residents, with
  weekend times, privacy positions and a delay of the scheduled drives.
- Every setting inherits from global to profile to cover type to cover; all settings of a cover are entities on
  its device (sub-device per settings page) and in the dialog *Edit covers*.
- Shading by sun direction, elevation, brightness, temperature and weather, with hot day, glare and seasonal
  values; facade groups.
- Window contacts (several, open/tilted/3 states), lock-out protection, rain, wind, frost, water and self defense.
- Manual drives are detected and respected; pause, simulation, quiet hours, party, advent, guests, holiday.
- Overview page and dashboard card in the language and formats of the user; import of the settings from FHEM
  AutoShuttersControl; export and import of the settings; diagnostics.
- Cover types: window, window ground floor, roof window, awning, blind (slats), door, door ground floor, curtain.

Changes since 0.12.5:

- The device of a real cover (another integration, e.g. Shelly) is no longer changed: the link to the settings
  stays on the settings devices of the cover; links set by 0.11.2 to 0.12.5 are removed once.
- The tab *Edit covers* is shown to administrators only.
- The release ZIP no longer contains `strings.json` (only the source of the English texts).
- The browser keeps the files of the card and the page (cache headers); their address carries the version and a
  hash of the files, so an update is loaded at once. Before, every start of the frontend asked for the card again.
- NOTICE: license of the FHEM logo in the icon (GPL-2.0).

Updating from a 0.x version keeps all settings. New functions keep coming as pre-releases first (e.g.
`1.1.0b1`, shown with *Show beta versions*), the stable versions without a suffix.

## 0.12.5

- Overview page and dashboard card follow the user profile: language (also the values from the integration, e.g.
  modes and drive reasons, were in the language of the server), number format, time format (12/24 h), date
  format and time zone; the forecast uses the temperature unit of Home Assistant.
- Overview: entities of the global settings first; *Not driven because* stays empty when the cover is already at
  the target or nothing is to do.

## 0.12.4

- Entities only for the diagnosis are off by default and turned off once on the update: per cover *Target*,
  *Not driven because*, *Shading*, *Simulated drive*; central *Sun: azimuth / elevation*, *Weather: maximum
  today / sunny / hot day*. Fast changing attributes are not recorded (less CPU, database and history).
- Import from FHEM: `ASC_WindowRec` with one or several devices; a binary sensor becomes a contact "open", other
  entities a sensor with three states (was always three states). One brightness sensor is shown correctly in
  the summary (was split into letters).
- *Delay of the scheduled drives* (was *Fixed delay*) with a clearer description.

## 0.12.3

- Manual override: up to three drive times after an own drive, reports while the cover is still moving towards
  the target and the arrival (up to 5 % off) count as the own drive (slow covers, delayed Shelly/Homematic
  reports). Stopping on the way or going back is a manual drive.
- Attribute `detail` of the sensor *Last drive reason*: why a manual drive was detected.

## 0.12.2

- Several window contacts per cover (open, tilted and 3-state sensors): the most open window counts.
- Several brightness sensors (page *Sensors* and for shading) with *Several brightness sensors*: highest
  (default), lowest value or average. Stored single entities are converted on the update.
- Manual override: a late position report with which the cover arrives at the target of its own drive (up to
  three drive times, at least 3 minutes) no longer counts as a manual drive.

## 0.12.1

- Name: *AutoShuttersControl for HA (ASC)*.
- *Cover type* (page *Positions*): Window (default), Window ground floor, Roof window, Awning, Blind, Door,
  Door ground floor, Curtain. Each type brings matching values unless set on the cover (e.g. ground floor: self
  defense also with closed windows, roof window: rain protection, door: like the preset Terrace door, curtain:
  no rain, wind, frost protection and self defense). Slats only for blinds (page, entities, driving); covers
  with own slat settings become a blind on the update. From FHEM: `ASC_ShuttersPlace` EG_window / terrace and
  `ASC_SlatPosCmd_SlatDevice`.
- The dialog leaves out fields that are not needed (e.g. the forecast sensors with a weather entity, fields of
  another choice, on the cover the details of a function that is off). Fields with an own value stay.
- Import from FHEM: a check box per value; unchecked values are not imported.
- "Inherit" in selects is now called "Global".
- Clearer descriptions of the weather entity and the forecast sensors.

## 0.12.0

- All cover settings as entities: the most used values on the cover device (now also ventilate, sleep and
  comfort position, brightness for opening and closing, shading azimuth, elevation, brightness and outdoor
  temperature, Respect Partymode / Adventmode), all others on one sub-device per settings page below the cover,
  e.g. "Living room · Shading", with a button *Reset to inherited values*. New text entities for text fields
  (empty = inherited).
- The per-cover options *Party* and *Advent* are now called *Respect Partymode* and *Respect Adventmode*.

## 0.11.4

- *Do not close before opening* / *Do not open before closing* (page *Schedule*, minutes): no drive in the
  other direction shortly before the scheduled drives (ASC_BlockingTime_beforeDayOpen / _beforeNightClose).
- *Shading only in these time windows*: several windows, e.g. `09:00-13:00 14:00-18:00`
  (ASC_Shading_BetweenTheTime).
- *Action on hardware lock* with the variable `locked`, e.g. for Homematic inhibit (ASC_LockOut_Cmd).
- Import from FHEM: the blocking times, all shading windows and `ASC_blockAscDrivesAfterManual` (manual
  override blocks all drives, a manual drive to a known position keeps the automatic).

## 0.11.3

- Shorter entity names, morning before evening on the device page (German: *Öffnen …* before *Schließen …*,
  English: *Morning …* before *Night …*), e.g. *Öffnen ab Arbeitstag* / *Morning from workday*.
- *Pause ends after* is also a config entity on the cover device, next to the *Pause* switch.
- Smart shading (*Shading kind* = *Smart*): shades only when it is warm: outdoor temperature now at least
  *Smart: from temperature* (23 °C), or today's forecast maximum that high and the night not colder than *Smart:
  lowest at least* (10 °C). Otherwise the sun warms the room. Maximum and minimum from the weather entity (e.g.
  DWD) or from sensors (new *Sensor for the minimum*).
- Import from FHEM: `ASC_Self_Defense_AbsentDelay`, `ASC_Shading_BetweenTheTime` (one window from the first
  start to the last end) and `ASC_WindowRec_PosAfterDayClosed`.

## 0.11.2

- Privacy: *Morning: when brighter than*: the morning privacy starts as soon as it is this bright (from the
  earliest opening until the morning drive), like ASC_PrivacyUpValue_beforeDayOpen with a brightness value.
- Import from FHEM: `ASC_PrivacyUpValue_beforeDayOpen` and `ASC_PrivacyDownValue_beforeNightClose` with
  `seconds:brightness` (e.g. `1800:600`) take over both values; `-1` and `-` mean off.
- The cover switch *Automatic* is now *Control by ASC* and sits with the controls of the cover device.
- Entity names by topic, so that the device page (sorted alphabetically) shows them together: *Drive in the
  morning …* / *Drive in the evening …* (switches, selects, times, next drive), *Pause (catch up afterwards)*,
  *Simulation (log only)*, *Protection: …*, *Weather: …*, *Sun: …*. Entity IDs of existing installations stay.
- *Pause ends after* (page *Special functions*): the *Pause* switch turns itself off after this time; attribute
  `until` on the switch.
- The config entities (positions and times) are enabled, also on existing installations (unless disabled by
  hand).
- Link from the device info to the settings: the central device opens the AutoShuttersControl page, the device
  of a cover opens *Edit covers* with this cover (only if the device has no address of its own). The page is
  always reachable by its address now, in the sidebar only with *Overview in the sidebar*.

## 0.11.1

- The action *Set option* changes the stored configuration and is now, like the editor, only allowed for
  administrators. Automations and scripts are not affected (they run as system).
- CI: GitHub Actions pinned to commit SHAs.

## 0.11.0

- *Brightness threshold by season* (default off): *Start from brightness* is the winter threshold, it rises
  to the *Summer threshold* towards summer and follows a sine over the day down to the *Minimum threshold* at
  sunrise and sunset.
- *Low sun below* / *Low sun threshold*: a lower brightness threshold for shading and glare protection while the
  sun is low.
- Slats: *Look through after*: while the end of the shading waits, the slats turn horizontal first.
- Options *Export* and *Import* (all settings as YAML), also per profile and cover. Profiles by name, covers by
  entity; checked against the settings, what does not fit is listed.
- *Heat build-up protection: at least open*: shading and glare protection never close further.
- *Use the winter sun* (default off): in winter the cover opens while the sun shines brightly on the window and
  the room is cooler than *Winter sun up to room temperature*. New drive reason *Winter sun*.
- *Facade group* (profile or cover): covers of one group share the lowest shading position.
- *Intermediate positions by travel time* (default off) for covers without a position: drive, then stop after
  the travel time; the position is remembered.

## 0.10.1

- Import from FHEM also reads the *Raw definition* of devices (`defmod` and `attr` lines), globally and on the
  cover. Only the ASC attributes count; `room`, `icon`, `userattr`, `webCmd` and the like are skipped without a
  message.
- Import of more ASC attributes: `ASC_autoShuttersControlMorning`/`Evening`/`Comfort` (switches of the
  central device), `ASC_advStartDate`, `ASC_advEndDate`, `ASC_PrivacyUp_Pos`, `ASC_Shading_InOutAzimuth`,
  `ASC_ShuttersPlace` (terrace → preset *Patio door*, awning → type *Awning*), the spelling
  `ASC_AutoAstroMode…` of newer ASC versions and `ASC_rainSensor` with a text instead of a threshold. The list of
  a single shutter shows options in the language of Home Assistant.
- *Advent mode from*: new option *Sunday before Advent* (Totensonntag).
- Sun event *Blue hour* (sun 4° below the horizon).
- The switch *Overview in the sidebar* moved from *Drive behaviour* to the page *Overview*; its first line shows
  whether the page is on.

## 0.10.0

- Sidebar page, tab *Edit covers*: all covers as a table; edit one or several at once (only the changed fields
  are saved for every selected cover), with the inherited value and its source next to every field; add,
  duplicate and remove covers. The values stay in the subentries. Only administrators can change anything.
- Dashboard cards, loaded automatically: `custom:autoshutterscontrol-card` (all or selected covers as grid,
  list or compact) and `custom:autoshutterscontrol-cover-card` (one cover). Animated window with position and
  target, target with reason, not driven because, next drives, buttons open, stop, close, drive to target and
  automatic (ends a manual override). Asks before closing while the lock-out protection is active. Card editor.
- Groups: cover entity *All covers* and one per profile on the central device. Commands go to every member as a
  manual drive; the lock-out protection of every member holds. Awnings are not part of groups.
- *Minimum gap between commands* (global, default off): all commands to covers go through one queue.
- *Manual drive to a known position keeps the automatic* (default off).
- Emergency: *Emergency input* (e.g. smoke detectors) drives all covers to the *Emergency position* (default
  100 %) and retracts awnings, before everything else. Latched until the button *Reset emergency* (default on).
  Binary sensor *Emergency*.
- A window contact that is unavailable or unknown counts as not closed (lock-out protection holds) and raises a
  repair issue after 2 minutes.
- Window presets *Patio door*, *Vent window* and *Protection only* (profile and cover); own fields win.
- *Close in the evening as soon as on* (e.g. the light) with *Close by entity not before*; night position as a
  second stage from a time or an entity.
- Sun event *Golden hour* (sun 6°).
- *Do not close in summer* with *Summer from/until*; *Advent position*: in Advent the closing goes to this
  position instead of waiting.
- Awnings: *Type* = *Awning* extends for shading by day and retracts otherwise, at night and with wind, rain
  and frost.
- Docs: recipes for school holidays and smoke detectors in the setup guide.
- Sidebar overview: the switch *Holiday* shows its name.

## 0.9.1

- Setup guide step by step in German and English (`docs/de/einrichtung.md`, `docs/en/setup.md`), with recipes
  for typical rooms and the move from FHEM. Linked from the README.
- Import of one shutter from FHEM: on the cover *Reconfigure* → *Import from FHEM*, paste the output of
  `list -r <name>`. The names may differ; with several shutters in the text you choose one. Values equal to
  the inherited ones stay inherited; optionally the own values of the cover are deleted first.
- Import of everything from FHEM: the help names the commands `list -r TYPE=AutoShuttersControl` and
  `list -r ASC=[12]`; new option *Update covers that are already set up*.
- The menu item *Save* is now *💾 Save and close* with a hint below it, in the global menu, in profiles and in
  covers.
- The overview in the dialog shows one block per cover instead of a wide table, so it is readable in the
  narrow dialog, and links to the overview in the sidebar.

## 0.9.0

- Drive check (*Check every drive*, default on): after the drive time the cover must be at its position;
  otherwise the command is sent once more, and if that does not arrive either the diagnostic binary sensor
  *Stuck* turns on and a repair issue appears. Both clear at the next drive that arrives.
- Horizon per window: the button *Sun has left the window* stores the direction and elevation of the sun as a
  point of the horizon (field *Horizon of the window*, editable). Below the horizon the sun does not count as
  on the window (shading, glare, hot day).
- Shading by the depth of the sun: with window sill, window height and *Sun may reach into the room* the cover
  goes down only as far as needed, never below the shading position.
- Glare protection (default off): own position for bright sun on the window, whatever the temperature, only
  by day and not while nobody is at home. Binary sensor *Glare protection*, drive reason "Glare protection".
- Temperature limits: close above or below an outdoor temperature (1 °C hysteresis). Binary sensor *Winter*
  (24 hour mean of the outdoor temperature below *Winter below*, default 12 °C), usable as the entity of the
  alternative profile.
- *Nobody at home: heat limits lower by* (default 0 = off).
- Switch *Holiday*: the morning and the evening drive shift every day by random minutes (*Holiday: shift the
  times up to*, default 30), the same after a restart.
- Lock: select *Lock* per cover and action `autoshutterscontrol.set_lock` (hold, force open, force closed,
  optionally with a duration). Ends with a manual drive or *End manual override*.
- Wind protection drives to: wind position (as before), nearest end, always open or always closed. A cover
  moved by hand in between goes back to an end.

## 0.8.0

- Devices: the entities of a cover are now shown on the device of the real cover (as the helpers of Home
  Assistant do). The own device "ASC ‹name›" is only kept for covers without a device and is removed
  otherwise; entity ids stay the same.

- Overview as the ASC Configuration and Information Summary in FHEM, right in the integration (*Configure*
  → *Overview*) and optionally as the page **AutoShuttersControl** in the sidebar: all covers with next opening/closing, modes, party mode, lock-out, last drive, position, target,
  not driven because and shading info, plus global switches, sun, forecast and house status.
- Linked sensors and values (as the monitored devices in FHEM): every entity of the settings with its value
  and unit, the setting, who uses it and when it changed; missing entities are marked.
- New global setting *Overview in the sidebar* (default off). Websocket command
  `autoshutterscontrol/summary` with the same data.
- Guests per cover: *Guests in this room* (person, device tracker, switch, input boolean) or the switch
  *Guest present*. While a guest is present the cover does not open in the morning; it is caught up when
  the guest is gone. Binary sensor *Guest*. Setting *If a guest is present*: no morning drive (default), no
  morning and evening drive, or only manual drives (force and protection still drive).

## 0.7.3

- Simulation: switch at the central device (all covers) and per cover. Everything is decided and logged,
  nothing is driven; logbook "would drive to …", event `autoshutterscontrol_drive` with `simulation: true`,
  diagnostic sensor *Simulated drive*.
- Staggered drives (global): covers due at the same time start the set seconds apart; not for force, rain,
  wind and water protection. FHEM `ASC_shuttersDriveDelay` is imported.
- Slat angle from the sun: while shading the slats follow the sun (profile angle and slat distance/width),
  in steps of 5 %. New settings slat distance/width, tilt horizontal/vertical, window direction.
- Quiet hours (fixed or from an `input_datetime`/time entity, across midnight): no automatic drives except
  force and protection; ventilation optional (default on); at the end the cover goes to its target. New
  block "Quiet hours", binary sensor per cover, repair issue for only start or only end.
- Hot day (optional, default off): with a hot (and sunny) forecast the morning drive goes straight to the
  shading position while the sun will still shine on the window today; nothing moves at night so the rooms
  can cool down. Ends when the sun has passed the window or the normal shading ends. New drive reason
  "Hot day", binary sensor per cover.
- Morning/evening time from an entity (mode *Entity*): `input_datetime`, time entity or timestamp sensor
  (e.g. next alarm of the phone), with offset, kept between earliest and latest time. Repair issue for a
  missing entity.
- Diagnostic entities at the central device: sun azimuth, sun elevation, forecast maximum today, sunny,
  hot day.

## 0.7.2

- Advent: own period. *Advent mode from* first Sunday of Advent or an own day, *Advent mode until* 6 January,
  2 February or an own day (DD.MM., across the new year). Repair issue for a missing or invalid own day.
- Alternative profile: period of the year (*from*/*until* as DD.MM., e.g. 1.11. to 31.3. for winter),
  checked at midnight, in addition to the entity (either is enough).
- Repository: the HACS action now runs all checks (brand icon from `brand/`), weekly as well; the release
  draft waits until Tests and Validate succeeded; Dependabot once a month; new tests for the requirements of
  HACS/Marketplace default and hassfest (manifest, hacs.json, brand icons, translations, services).
- README and documentation: thanks to CoolTux, author of FHEM AutoShuttersControl, and to everyone thanked in
  the FHEM module. README split into an English part on top and a German part below. Internal notes
  (stage overview, pre-release note in the README) removed.

## 0.7.1

- Water protection: when it is dry again or the window is closed, the cover goes back to its position from
  before the water protection, unless another target applies by now (other drive, shading, manual
  override). New setting *Back after the rain* (previous position / target state, default previous
  position). New drive reason "After the rain".
- Workflow "Release draft": after every push to main a draft release for the version in manifest.json, with
  the CHANGELOG section as notes. Versions 0.x and betas are marked as pre-release. The draft gets
  `autoshutterscontrol.zip`, which HACS/the Marketplace installs.
- README: badges and installation via the Marketplace.
- New icon: a shutter from the OpenAutomation icon set of FHEM with the FHEM logo as a badge, black with a
  white variant for the dark theme (CC BY-SA 3.0 DE, see NOTICE.md).

## 0.6.0b1

- Alternative profile per cover while an entity shows a value (e.g. summer/winter, CCA `instance_active`,
  concept 6.7). Switching drives to the new target in any direction; the last state counts while the entity
  is unavailable. The sensor Target shows the active profile.

## 0.5.0b1

Stage 5 of the concept.

- Catching up: after a restart (Home Assistant was off when a morning/evening drive was due) or when the
  cover is available again, the target is driven to; mode never / after a failure (default) / always.
- Plausibility check of the effective settings of every cover as repair issues (time order, 0:00 as latest
  closing time, swapped thresholds, empty sun elevation range, wind hysteresis, equal positions, functions
  without their sensor, entities that do not exist).
- Logbook entries at the cover for drives, deliberately skipped drives and manual drives, in the language of
  Home Assistant (can be switched off). New diagnostic sensor "Not driven because".
- Diagnostics: the last 50 decisions per cover now contain all inputs.
- Import from FHEM in the options: paste fhem.cfg, map shutters to covers and FHEM devices to entities
  (suggestions by name), summary with what cannot be transferred.
- Brand icon in `brand/`, docs: catching up, check/logbook/diagnostics, FHEM import, FAQ, translating.

## 0.4.0b1

Stage 4 of the concept.

- Rain, wind and frost with thresholds, hysteresis and waits in both directions; unavailable sensors keep
  the last state. Water protection (on by default): rain with a tilted/open window drives to the water
  protection position, limited to the ventilation position by the lock-out protection unless allowed;
  event `autoshutterscontrol_rain_window` once per rain. Rain and wind protection (off by default) drive to
  their positions and win over manual override, self defense and schedules. Frost modes soft (frost
  position), morning, afternoon, hard.
- Lock-out protection hard: rain and wind protection wait too; optional hardware lock entity (switch, lock,
  input boolean) locked while the door is open, global switch Hardware lock.
- Force close/open/ventilate/shading per cover (above everything, back to target when off), pause entity,
  party (global switch, participation per cover), advent (evening closing deferred from the 1st Sunday of
  Advent until 6 January or 2 February, release by button or action), external trigger with two values,
  wiggle (button, action).
- Extra conditions (all drives, open, close, ventilate, shading) and actions (each drive, manual drive,
  end of override, water protection) with the Home Assistant editors.
- New entities: switches Party, Advent, Hardware lock; binary sensors Rain, Wind, Frost; buttons Wiggle all,
  Release deferred drives; per cover binary sensors Rain/Water/Wind/Frost protection and Force function,
  button Wiggle. New actions `wiggle` and `release_deferred`.
- Direction rules and extra conditions do not apply to force and protections.

## 0.3.0b1

Stage 3 of the concept.

- Residents: house status (global, profile or cover) and room status (per cover) from persons, device
  trackers, zones, bed/sleep sensors, alarm panels, sensors and selects, with own value mapping, "gone" after
  hours away and last known state while unavailable. Sleep closes to the sleep position, waking up opens;
  morning drive, ventilation and shading wait while asleep unless allowed. Morning/evening drive always,
  only when someone / nobody is at home, or never. New mode "Residents" for the morning/evening drive.
- Self defense (global switch, off by default): covers with an open or tilted window (optionally all) close
  when the residents are gone, or absent after a delay; wins over lock-out protection and manual override.
- Shading: sun direction, sun elevation, brightness (with average), outdoor/indoor temperature, forecast
  temperature (sensor or weather daily forecast), weather condition, own binary sensor; Must and Or lists;
  hysteresis for brightness and temperatures; ASC state machine with start/end waits, end at once when the
  sun leaves; time window, presence mode, alternative position, only downwards, back to target only from the
  shading position; heat protection until the evening.
- Slats: tilt position per drive, up to 4 shading steps by sun elevation, order (after wait, at standstill,
  slats first), time limit, close first, tolerance, own slat entity.
- New entities: switches Shading and Self defense, sensor House status; per cover sensors Residents and
  Shading, binary sensor Self defense, select Shading, number Shading position.

## 0.2.0b1

Stage 2 of the concept.

- Morning/evening modes brightness, sun elevation, and brightness + sun elevation (OR/AND): drive as soon
  as the condition holds for the minimum duration between earliest and latest time; the latest time is
  the deadline. Elevation threshold fixed, from a sensor, or sensor + offset.
- Calendar as source of the earliest/latest times (event titles for opening and closing).
- Window contacts per cover (open, tilted, three-state sensor): ventilation, full ventilation with the
  global switch Comfort, back to target or previous position, delays, lock-out protection (drive is done
  when the door is closed). New sensor Window.
- Privacy before the evening and/or morning drive, and in the evening by brightness. New sensor Next
  privacy.

## 0.1.0b1

First beta, stage 1 of the concept.

- One main entry, profiles and covers as subentries; every setting inherits cover → profile → global → default.
- Schedule: time or sun (real, civil, nautical, astronomical twilight, own elevation) with offset,
  earliest/latest times for workdays and days off, workday sensors for today and tomorrow, evening by
  tomorrow's day type.
- Arbiter with priorities (prepared for all later functions), direction rules, tolerance.
- Manual override detected by context, ends after a duration, at a time, at the next scheduled drive or by
  hand; blocked drive kinds selectable; manual drive can count as the scheduled drive.
- Fixed and random delay.
- State survives restarts.
- Entities, actions, events, diagnostics, repair issue for a missing cover.
- English and German.
