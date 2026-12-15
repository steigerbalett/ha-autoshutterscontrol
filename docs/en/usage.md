# User guide

This guide is for everyday use, also for housemates who never set anything up. It explains what the covers do
on their own, how you step in at any time and how to handle typical situations. How to set up
AutoShuttersControl is in the [setup guide](setup.md). Every setting in detail is in the
[documentation](README.md).

**Contents**

1. [What the covers do on their own](#1-what-the-covers-do-on-their-own)
2. [Where you operate it](#2-where-you-operate-it)
3. [Driving by hand](#3-driving-by-hand)
4. [The most important switches](#4-the-most-important-switches)
5. [Typical situations](#5-typical-situations)
6. [Why does the cover (not) move?](#6-why-does-the-cover-not-move)
7. [Protection that always applies](#7-protection-that-always-applies)

## 1. What the covers do on their own

A normal day looks like this:

- **In the morning** the covers open: at a fixed time, with the sun, from a certain brightness or when the
  residents wake up, depending on the settings. Weekends and public holidays have their own times.
- **During the day** covers on the sunny side close to the shading position while the sun shines on the window
  and it is bright and warm enough. When the sun has gone, they open again.
- **When a window is open**, the cover drives to the ventilation position. In front of an open patio door it
  does not close, so nobody is locked out.
- **In the evening** they close, again by time, sun, brightness or when the residents go to sleep.
- **With rain, storm or frost** they protect themselves, depending on what is set up.

There may be a short delay, so not all covers start at the same second.

## 2. Where you operate it

- **Dashboard card *AutoShuttersControl***: shows every cover with its position, target and reason and the
  next drives. Below are the buttons:
  - ▲ Open, ■ Stop, ▼ Close: drive at once, like a wall switch;
  - *Drive to target*: drives to where ASC wants the cover right now;
  - **A** or **✋**: *A* means ASC controls the cover. *✋* means it currently does not: either the automation
    waits after a manual drive, or *Control by ASC* is off. A click ends the wait after the manual drive or
    toggles *Control by ASC*.
  - If a door is open and lock-out protection is active, the card asks before closing.
- **Device of the cover** (*Settings → Devices & services → Devices*): switches, buttons and sensors. The
  settings are on the sub-devices per page, e.g. "Living room · Schedule" or "Living room · Shading".
- **Central device *AutoShuttersControl***: the switches for the whole house, e.g. *Automatic*, *Party* and
  *Holiday*.
- **Page *AutoShuttersControl* in the sidebar** (if switched on): the overview of all covers. The
  button *Show control* shows the column *Control* with the switches *Automatic* and *Pause* and the select
  *Lock* per cover. It is hidden at first, so that nothing is switched by accident. The tab *Global*
  shows every global setting; administrators change them there with *Edit*, and the covers and profiles in the
  tab *Edit covers*.
- **Voice assistants and automations**: there is the group *All covers* and one group per profile with the
  name of the profile, e.g. "South side". There are also actions such as `autoshutterscontrol.set_lock` (see the
  [documentation](README.md#actions)).

## 3. Driving by hand

You can drive every cover at any time as usual: with the wall switch, the remote, the manufacturer's app or in
Home Assistant. AutoShuttersControl detects this as a **manual drive** and holds back for a while:

- By default there is no shading and no ventilation for 20 minutes. The morning and night drives still
  come.
- After that the automation takes over again.
- Back to automatic at once: button *End manual override* on the cover, or ✋ on the card.
- If you open by hand in the morning before the morning drive comes, that counts as the morning drive. The
  cover does not open again that day. The same applies in the evening.

How long the wait lasts and what it blocks is set on the page *Manual override*.

## 4. The most important switches

| Switch | Where | What it does |
|---|---|---|
| **Automatic** | central device | Off: ASC drives no cover. Switching it on again does nothing until the next drive is due. |
| **Control by ASC** | cover | The same for one cover. Emergency and forced functions still apply. |
| **Pause (catch up afterwards)** | central device or cover | Nothing is driven, but ASC keeps track of the target. When the pause ends, the cover drives there. With *Pause ends after* it switches itself off. |
| **Morning drive / Night drive** | central device | Switches only the morning or night drive off for all covers. |
| **Shading** | central device | Switches shading off for all covers. |
| **Party** | central device | Covers with *Respect Partymode* do not drive automatically. Afterwards they drive to their target. |
| **Holiday** | central device | Shifts the morning and night drives by random minutes every day, so the house looks lived in. |
| **Guest present** | cover | In the guest room the cover does not open by itself in the morning. |
| **Lock** | cover | *Hold*, *Force open* or *Force closed* until you choose *None* or drive by hand. |
| **Simulation (log only)** | central device or cover | ASC does not drive but writes to the logbook what it would have done. Good for trying things out. |

## 5. Typical situations

**Sleeping in tomorrow.** Switch on *Pause* on the cover the evening before. It does not open in the morning.
When you switch the pause off, it opens. Or switch off *Morning drive* on the central device for one day.

**Movie in the afternoon.** Close the cover by hand. So it does not open again after 20 minutes, choose
*Force closed* under *Lock*. *None* releases it. An automation can do this with a duration: action
`autoshutterscontrol.set_lock` with `mode: closed` and `duration: 120`.

**Cleaning the windows or watering the plants.** Switch off *Control by ASC* on the cover, then it does not move
by itself. Switch it on again afterwards.

**Party on the patio.** Switch on *Party* on the central device. The covers with *Respect Partymode* stay as
they are until you switch *Party* off again.

**Guests in the guest room.** Switch on *Guest present* on that cover.

**Holiday.** Switch on *Holiday*. The covers keep driving, but at slightly different times every day.

**Advent.** With the switch *Advent* the evening close waits until you release it with the button *Release
deferred drives*, so the lights in the window stay visible. If an *Advent position* is set, the cover closes only
that far.

**Thunderstorm coming.** With a rain and a wind sensor set up, ASC reacts by itself. If you want everything
closed right away: close the group *All covers* and, so nothing opens again, switch on *Pause* on the central
device.

**Everything back to normal.** Button *All covers to target* on the central device. On a single cover the button
is called *Drive to target*.

## 6. Why does the cover (not) move?

- **Logbook of the cover**: every drive is there with its reason, e.g. "Morning drive → 100 %". When ASC does not
  drive, that is there too, with the reason, e.g. "not driven: window open".
- **Sensor *Last drive reason***: what drove last, e.g. *Morning drive* or *By hand*.
- **Sensors *Next morning drive* and *Next night drive***: when the next drives come.
- **Binary sensor *Manual override***: when on, the automation waits after a manual drive.
- **Card and overview** show the current target with its reason and, if the cover does not move, why. The
  **?** next to the name in the overview shows every function that wants something right now and which one
  decides.

Common reasons why nothing happens: window open (lock-out protection), a manual drive shortly before, pause,
party, quiet hours, *Control by ASC* off, or the cover is already where it should be.

## 7. Protection that always applies

Some drives go before manual drives and the schedules. Which of them are active for you depends on the setup:

- **Emergency / smoke / alarm** (alarm input at once, smoke detector after a few minutes): all covers open, awnings retract, also during a
  pause, a lock or with *Control by ASC* off. This stays until someone presses *Reset emergency* on the
  central device.
- **Panic** (e.g. panic button): all covers close at once; an open door with lock-out protection stays open.
  This stays until someone presses *Reset panic* on the central device.
- **Rain at the window** (on by default): when it rains while the window is tilted or open, the cover closes,
  at a door with lock-out protection only to the ventilation position. When it is dry again or the window is
  closed, it drives back.
- **Rain** (awnings, roof windows): awnings retract, roof window covers close.
- **Wind** (blinds, awnings): from the set wind speed they drive to the wind position or retract.
- **Frost**: depending on the setting the cover drives only part of the way or not at all, so it does not
  freeze to the window.
- **Forced functions**: a switch set up for this holds the cover at a fixed position.

What is active right now is shown by the binary sensors *Protection: …* on the cover and *Weather: …* on the
central device.
