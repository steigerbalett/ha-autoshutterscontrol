# Getting started

Ten minutes to your first cover that opens by itself in the morning and closes in the evening. That is all you
need to begin. Everything else you can switch on later, step by step.

After adding the integration, the page **AutoShuttersControl** (address `/autoshutterscontrol`, from 1.1) shows
the same steps as a checklist that ticks itself off. The button *Show getting started* on the device
AutoShuttersControl brings it back at any time.

## 1. Install

1. *Settings → Marketplace* (before Home Assistant 2026.11: HACS) → search for *AutoShuttersControl for HA (ASC)*
   and install it. If it is not found, add `https://github.com/steigerbalett/ha-autoshutterscontrol` as an
   *Integration* via the three dots → *Custom repositories*.
2. Restart Home Assistant.

## 2. Add the integration

1. *Settings → Devices & services → Add integration* → **AutoShuttersControl for HA (ASC)**.
2. Choose the sensors for the whole house that you have (workday, brightness, weather). **Every field may stay
   empty.** Without sensors the covers drive by the position of the sun.
3. *Submit*.

## 3. Add covers

On the page of the integration choose **Add covers**, pick one or more covers and *Submit*.

From now on they open on workdays at sunrise, not before 05:00 and not after 08:30. They close at sunset, not
before 16:00 and not after 22:00. When exactly is shown by the sensors *Next morning drive* and *Next night
drive* of the cover.

## 4. Try it first

Want to see what would happen first? Switch on **Simulation (log only)** on the device **AutoShuttersControl**.
Nothing drives, but the logbook shows every decision, e.g. "would drive to 0 % (evening)". When everything fits,
switch it off again.

## 5. On the dashboard

*Edit dashboard → Add card → Custom* → **AutoShuttersControl**. If the card is missing, reload the page in the
browser once. The card shows every cover with its target, reason and next drives, and has buttons to drive.

## Done. What next?

- **Your own times or positions**: integration → *Configure* → *Schedule* or *Positions*. Always finish with
  **💾 Save and close**.
- **Not every cover the same**: profiles (e.g. "South side") or own values on the cover, see the
  [setup guide](setup.md#7-profiles-for-groups-of-covers).
- **Shading, window contacts, residents, rain and wind**: [setup guide](setup.md), with recipes for typical
  rooms.
- **Moving from FHEM**: [Moving from FHEM](setup.md#10-moving-from-fhem).
- **Everyday use** (driving by hand, pause, party, holiday): [user guide](usage.md).
- **All settings**: [documentation](README.md).
