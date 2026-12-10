# Fuse checklist — 2014 BMW 428i (F32, N20)

> **Your car's fuse card wins.** These numbers come from F30/F32 charts and are a
> guide, not a substitute for the card in the fuse box. Check the rating printed
> on the fuse and the card before replacing anything.

## How to test (not just continuity)

With the ignition on, black probe on battery negative:

1. Measure **both sides of the fuse to ground** — should be battery voltage.
2. Measure **across the fuse** (red on one side, black on the other) — should be
   **< 0.1 V**.
3. Repeat during **cranking / pump prime** — a marginal contact shows up under load.
4. Pull the fuse and inspect the socket: brown/melted plastic, loose or spread
   terminals, corrosion or water.

Continuity at rest does not prove the contact is good under load.

---

## Engine compartment — right side, under the plastic cover

| Fuse | Rating | Circuit |
|---|---|---|
| 18 | 15 A | OBD / diagnostic connector |
| 19 | 10 A | DME / IVM |
| 21 | 5 A | Start-stop system, DME / IVM |
| 23 | 10 A | DME / IVM (DDE on diesel) |
| 36 | 40 A | DME / IVM |
| 37 | 40 A | DME / IVM |
| 43 | 15 A | DME / IVM |
| 46 | 5 A | DME / IVM |
| 47 | 5 A | DME / IVM |
| 25 | 5 A | ABS / DSC |
| 29 | 5 A | ABS / DSC |
| 58 | 30 A | DSC |

Also check the **DME main relay** in the engine-bay auxiliary panel (some F30s
show it as R1). A live fuse does not prove the relay is closing.

## Luggage compartment — under the trunk floor (positions 100–166)

| Fuse | Rating | Circuit |
|---|---|---|
| 137 | 20 A | DME / IVM |
| 144 | 10 A | DME / IVM |
| 145 | 15 A | DME / IVM |
| 146 | 5 A | DME / IVM |
| 149 | 7.5 A | Fuel pump relay / control |
| 150 | 5 A | Fuel pump relay / control, door module, boot lid |
| 151 | 5 A | Fuel pump relay / control |
| 165 | 20 A | Fuel pump relay / control (power feed) |
| 152 | 5 A | Seatbelts |
| 153 | 5 A | Light module |
| 163 | 20 A | Door locks |

## If the DME is still offline

Live fuses only prove the carrier is delivering power at rest. The next checks are:

- **DME / IVM switched power** at the DME connector (constant B+, ignition B+, ground).
- **PT-CAN** at OBD pins 6/14: ~60 Ω ignition off, ~2.5 V on each with ignition on.
- **DME main relay** in the engine-bay auxiliary panel.
- **Engine ground** `Z6000*4B` — see `docs/Z6000-ground-point.html`.

## Source notes

- F30/F32 fuse charts (fuse-box.info, StartMyCar, service-tutorials).
- BMW SI B12 25 12 / SB-10051359 for the ground point.
- Verify every number against the card in your car before fitting a fuse.
