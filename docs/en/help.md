# Help

Step-by-step guides for AutoShuttersControl (ASC). The page *AutoShuttersControl* in the Home Assistant
sidebar links here with **Help** at the top right.

**Guides**

- [Getting started](getting-started.md): install, add, first covers, in 5 minutes.
- [Setup step by step](setup.md): from the installation to profiles, recipes for typical rooms and moving
  from FHEM.
- [User guide](usage.md): for everyone in the household. What the covers do by themselves, how to drive them
  by hand, why a cover moves (or not).
- [Documentation](README.md): every setting in detail.

**How do I …?**

1. [Where do I change settings?](#1-where-do-i-change-settings)
2. [Change several covers at once](#2-change-several-covers-at-once)
3. [Remove an own value again](#3-remove-an-own-value-again)
4. [Rain protection: close the cover when it rains and the window is open](#4-rain-protection-close-the-cover-when-it-rains-and-the-window-is-open)
5. [DWD rain radar instead of a rain sensor](#5-dwd-rain-radar-instead-of-a-rain-sensor)
6. [Lock-out protection at the patio door](#6-lock-out-protection-at-the-patio-door)
7. [Set up shading](#7-set-up-shading)
8. [Find out why a cover moves (or not)](#8-find-out-why-a-cover-moves-or-not)
9. [Debug log: track down errors](#9-debug-log-track-down-errors)
10. [TV privacy: nobody outside sees the screen](#10-tv-privacy-nobody-outside-sees-the-screen)
11. [Emergency / smoke / alarm and panic](#11-emergency--smoke--alarm-and-panic)
12. [Wake-up light: the cover opens before the phone alarm](#12-wake-up-light-the-cover-opens-before-the-phone-alarm)
13. [Storm and hail warnings of the weather service](#13-storm-and-hail-warnings-of-the-weather-service)
14. [Control the covers by voice (Assist, Alexa, Google)](#14-control-the-covers-by-voice-assist-alexa-google)
15. [Messages to the phone with buttons](#15-messages-to-the-phone-with-buttons)
16. [Holiday: pretend someone is at home](#16-holiday-pretend-someone-is-at-home)
17. [Keep an eye on drives and service](#17-keep-an-eye-on-drives-and-service)
18. [Integration page slow: fewer entities](#18-integration-page-slow-fewer-entities)

Hover over fields, column headers, switches and buttons: a tooltip explains them.

## 1. Where do I change settings?

Every value applies in this order: **cover → profile → global → default**. An empty field takes the value of
the next level.

- **Global** (all covers): page *AutoShuttersControl*, tab *Globals*, button *Edit*. Or *Settings → Devices &
  services → AutoShuttersControl → Configure*.
- **Profile** (a group, e.g. "South side"): tab *Edit covers*, at the bottom with the profiles.
- **Cover**: tab *Edit covers*, click the name of the cover.

The settings are spread over pages (Schedule, Sensors, Window contacts, Shading, Rain, wind and frost …).
Below every field it says what it does. Changes apply only after **Save**.

Can't find a setting? At first ASC shows the main ones only. Switch on the **expert view**: in the dialog
with the menu entry *Switch to the expert view*, in the tab *Edit covers* with the button *Expert view*. *Export*, *Import* and *Reset fields
to the default* are in the menu of the expert view only.

## 2. Change several covers at once

1. Open the tab *Edit covers*.
2. Tick the covers on the left.
3. Click **Edit selected**.
4. Change the value, e.g. on the page *Privacy*. Fields in which the covers have different values show
   *different values*. They stay as they are unless you change them.
5. **Save**.

## 3. Remove an own value again

- Number and time fields: empty the field.
- Selects: choose the entry with the brackets, e.g. *on (default)* or *off (global)*. The brackets show where
  the value comes from.
- Or click **Global** or **Default** next to the field.

Then **Save**. The cover takes the value of the profile, the global settings or the default again.

## 4. Rain protection: close the cover when it rains and the window is open

The rain protection is on from the start. It needs a rain sensor and a window contact.

1. Global, page *Sensors*: choose the **Rain sensor** (binary sensor, rain amount or the DWD rain radar, see
   [5](#5-dwd-rain-radar-instead-of-a-rain-sensor)).
2. On the cover, page *Window contacts*: enter the **window contact**.
3. Page *Rain, wind and frost*, at the top. The easy view shows only the switch there; the fields below are in
   the expert view (see [1](#1-where-do-i-change-settings)):
   - **Rain protection drives**: *Only at the start of the rain* (default) closes only if the window is open
     when the rain starts. If you open it during the rain for airing, the cover stays open. *Always* closes at
     every open window while it rains.
   - **Tilted window counts as**: *Half (50 %)* (default: only half the way, covers the upper, wider open
     part), *Open* or *Closed*.
   - **With lock-out protection**: *Lock-out protection wins* (default: nothing drives at an open door) or
     *Rain protection limited* (drives, but not further down than *Not further down than*, default 20 %).
   - **Rain protection position** (page *Positions*): where it drives, default 0 % = closed.
   - **Back after the rain**: *Previous position* (default) or *Target state*.
   - **Wait after the rain** (group *Expert*): how long the rain sensor must report dry before the rain counts
     as over (default 15 min). If you open the window after that, new rain counts as the start of the rain and
     the cover drives. If your sensor briefly reports "dry" in rain pauses, raise the value.
4. **Save**.

## 5. DWD rain radar instead of a rain sensor

Without an own rain sensor you can use the rain radar of the German weather service:

1. Install the integration [DWD Precipitation](https://github.com/steigerbalett/ha-dwd-precipitation) and add
   your location.
2. Add a **rain warning** there, e.g. "Windows". The lead time for "soon" is set there.
3. In ASC global, page *Sensors*: choose the entity *… Rain warning status* as **Rain sensor**.
4. Page *Rain, wind and frost*: to drive already at "rain soon", switch on **Already at "rain soon"** (expert
   view) for the waterdrop protection and/or the rain protection.
5. **Save**.

## 6. Lock-out protection at the patio door

1. On the cover, page *Window contacts*: enter the **door contact**.
2. Choose **Lock-out protection**: *Soft* (does not close while the door is open) or *Hard* (also locks the
   actuator, with an entity under *Hardware lock*).
3. **Save**.

The rain protection drives at an open door only if you allow it under *With lock-out protection* (see
[4](#4-rain-protection-close-the-cover-when-it-rains-and-the-window-is-open)). Waterdrop and wind protection
drive at an open door too, except with lock-out protection *Hard*.

## 7. Set up shading

1. Global, page *Sensors*: choose **Brightness sensors** and **Outdoor temperature**.
2. On the cover (or in the profile), page *Shading*: set **Shading** to *Always*, *Only when someone is at
   home* or *Only when nobody is at home*, and enter the **window direction**.
3. Check the thresholds (brightness, temperature, sun elevation). The overview shows in the column *Shading
   info* whether the sun is on the window and which brightness applies now.
4. **Save**.

More in the recipe [South side](setup.md#south-side-shading-in-sun-and-heat).

## 8. Find out why a cover moves (or not)

1. Page *AutoShuttersControl*, tab *Overview*.
2. Quickest: the **?** next to the name of the cover. It shows every function that wants something right now
   (highest priority first), which one decides and what holds the cover back.
3. In the tile or the row of the cover:
   - **Target**: where ASC wants it, below the reason.
   - **Not driven because**: why it is not there (e.g. manual, pause, lock-out protection).
   - **Last drive**: reason and time of the last drive.
4. The Home Assistant logbook lists every drive with its reason.
5. To try things without driving: switch on **Simulation**.

More under [Why does the cover (not) move?](usage.md#6-why-does-the-cover-not-move) and
[When something does not work](setup.md#12-when-something-does-not-work).

## 9. Debug log: track down errors

The debug log records why ASC drives or does not drive: sensor values, rain, wind and frost protection with
their waits, window changes, decisions and drive commands.

1. *Settings → Devices & services → AutoShuttersControl → Configure*, page *Overview*.
2. Switch on **Debug log** and **Submit**. In beta versions it is already on, in releases off.
3. When the error happens again: *Settings → System → Logs* (entries of `custom_components.autoshutterscontrol`)
   or, on the page of the integration, the three dots → **Download diagnostics**. The last 1000 lines are under
   `debug_log`.
4. Attach the file to an [issue](https://github.com/steigerbalett/ha-autoshutterscontrol/issues).
5. Switch the debug log off again afterwards.

## 10. TV privacy: nobody outside sees the screen

1. On the cover, page *Special functions*, group *TV privacy*: enter the **TV entities**, e.g. the media player
   of Android TV or a power sensor of the TV socket.
2. Optionally set the **TV position** (empty = privacy position, evening).
3. **Save**.

While a TV is on and it is dark (brightness at or below *TV privacy below brightness*, default 1000 lx), the
cover goes down to the TV position. When the TV is off, it goes back, but only if TV privacy
closed it. To leave it down then, switch **Go back up after TV privacy** off.
An evening drive closes as usual; a cover
that is already further down stays. With a power sensor the TV counts as on from *TV on from power* (default
20 W). The TV must be on for at least a minute before the cover
goes down. While it is *unavailable*, its last known state counts, for at most 10 minutes, also right after a
restart of Home Assistant.

## 11. Emergency / smoke / alarm and panic

Global, page *Special functions*, group *Emergency / smoke / alarm and panic*:

1. **Smoke input**: your smoke detectors, or the smoke alarm entity of another integration (e.g. AlarmMesh). When
   one stays on for **Smoke alarm after** (default 3 min), all covers open (*Emergency position*, page
   *Positions*) and awnings retract. If the alarm goes silent before, nothing happens.
   **Emergency / alarm input**: the same at once (or after *Emergency / alarm after*), e.g. an input boolean.
2. **Panic input**: e.g. a panic button (button, input button or event entity) or a switch. All covers close at
   once. An open door with lock-out protection stays open, so nobody is shut out.
3. **Save**.

Both stay until the buttons **Reset emergency** or **Reset panic** on the central device (switch off with
*… stays until reset*). Then the covers go back to their target.

Tip: the emergency input also works with an alarm system. Enter its alarm panel (it counts when *triggered*) or a
switch that an automation of the alarm system turns on under *Emergency / alarm input*: all covers open, e.g. so the
neighbours or the fire brigade see in. For an alarm that should close everything instead, use the panic input.

## 12. Wake-up light: the cover opens before the phone alarm

1. In the Home Assistant app on the phone switch on the sensor **Next alarm** (app → Settings → Companion app →
   Manage sensors).
2. On the bedroom cover, page *Special functions*, group *Wake-up light*: enter this sensor under **Alarm clock**
   (or a date/time helper).
3. Optionally **Open before the alarm** (default 15 min), **Steps** (default 3) and **Wake-up position** (empty =
   fully open).
4. **Save**.

The cover then opens in steps until the alarm, also while the residents still sleep and during quiet hours.
Afterwards it stays open until the morning drive (at most 3 hours). With the switch *Morning drive* off (e.g. on
holiday) nothing happens. Last reason *Wake-up light*.

## 13. Storm and hail warnings of the weather service

1. Set up an integration with warnings, e.g. **Deutscher Wetterdienst (DWD) Weather Warnings** or **Meteoalarm**.
2. Global, page *Protection*, group *Weather warnings*:
   - **Storm warning**: e.g. the sensor *Current warning level* of the DWD. From **Warning from level** (default 2)
     every cover with wind protection goes to its wind position before the first gust arrives.
   - **Hail warning**: a binary sensor that is on at hail (e.g. a template binary sensor on the DWD warnings with
     "hail" in the name). Every cover with **Hail protection** (default on) closes to the *Hail position* (page
     *Positions*, empty = closed), awnings go in.
3. **Save**.

When the warning ends, the covers go back to their target.

## 14. Control the covers by voice (Assist, Alexa, Google)

ASC needs nothing of its own for this: Home Assistant can drive every cover by voice. ASC also creates the group
**All covers** and one group per profile with the name of the profile (e.g. "South side").

1. *Settings → Voice assistants → Expose*: expose the groups and the covers to Assist (or Alexa or Google).
2. Then e.g. "Close all covers" or "Open South side to 50 percent".

A drive by voice counts like a manual drive: the automation waits afterwards (manual override).

## 15. Messages to the phone with buttons

1. *Developer tools → Actions*: search for `notify.mobile_app` and note the name of your phone, e.g.
   `notify.mobile_app_pixel_8`.
2. Global, page *Extra conditions and actions*, group *Notifications*: enter it under **Notify services**
   (several separated by commas).
3. Choose what to receive: rain at an open window, cover stuck, emergency and panic, storm and hail warning.
4. **Save**.

The message has buttons, e.g. *Close* at rain, *Drive again* or *Automatic off* when a cover is stuck, and
*Reset emergency*. Without a phone: switch on *Also as a notification in Home Assistant*. A button only works
while its message is current: once the cause is over (or after a restart of Home Assistant) ASC ignores it.

## 16. Holiday: pretend someone is at home

1. On the cover (or the profile or globally), page *Special functions*, group *Presence simulation*: switch on
   **Presence simulation on holiday**, optionally *Simulated drives per day* (default 2).
2. **Save**.
3. On holiday switch on **Holiday** of the central device (e.g. from a calendar by an automation).

The cover then goes half down and up again now and then by day, every day differently. The morning and evening
drives also shift by random minutes (*Holiday: shift the times up to*).

## 17. Keep an eye on drives and service

1. On the cover (or globally), page *Drive behaviour*, group *Maintenance*: set **Service after drives**, e.g. 5000.
2. **Save**.

The sensor **Drives** shows how often ASC drove (today, in total, motor run time). When a service is due,
**Service due** turns on and a message comes. After the service press the button **Service done**.

## 18. Integration page slow: fewer entities

By default ASC does not create the settings as entities, so the integration page stays fast also with many
covers. You set everything in the dialog and on the overview page.

If you need a setting as an entity (e.g. a position in an automation or a dashboard):

1. *Settings → Devices & services → AutoShuttersControl → Configure*, page *Overview*.
2. Switch on **Settings as entities** and **Submit**. ASC reloads and creates about 240 entities per cover and a
   sub-device per settings page.

With many covers the integration page then gets long and slow. Switching it off removes everything again.
