# ZF 8HP — moving the car when it won't start

**Car:** 2014 BMW 428i (F32), ZF 8HP automatic
**Goal:** get the car out of Park so it can be pushed/rolled onto a lift or ramps.

> Safety first: flat ground, chocks, two people, no one under the car unless it is
> on stands. Without the engine running you lose power steering and brake assist.
> Do not push on a slope, and do not tow far.

---

## Method 1 — power available (try this first)

The shifter is electronic (GWS); it needs terminal 15, not the engine running.

1. Reconnect the battery and put it on a charger/jump pack. A disconnected or low
   battery is the usual reason the shifter won't unlock.
2. Press **Start/Stop without the brake** — ignition on, cluster lit.
3. Press the **brake pedal**, press the **unlock button** on the shifter, and move
   it to **N**.
4. Release the **electronic parking brake** with the switch (brake pressed,
   ignition on). If the EPB stays on, the car will not roll even in neutral.

If the shifter still refuses, the GWS/terminal 15 side is not powered — go to
Method 2.

---

## Method 2 — mechanical park release (no power / shifter dead)

The 8HP has a mechanical park-lock release on the transmission.

1. Chock the wheels and make sure the car is on flat ground.
2. Get access under the transmission. On an F30/F32 this usually means removing
   the underbody panel; ramps or a safe lift are better than a jack.
3. Find the small **5 mm hex** release bolt below the small foot on the
   transmission (the exact position varies by 8HP variant).
4. Turn it **clockwise (right) until it clicks** — that releases the park pawl.
5. The car can now be rolled. **Back the bolt off afterwards** (counter-clockwise)
   or the car cannot return to Park when powered again.
6. Some later 8HP units need BMW’s special park-release tool (AGA; BMW part
   83 30 5 A0B 522, bulletin B04 20 19). If the 5 mm bolt is not present or does
   not click, stop and check the unit.

> The release only frees the **transmission park pawl**. If the **electronic
> parking brake** is applied, the rear wheels are still locked. You need power to
> release the EPB; a dead battery can leave it stuck.

---

## Moving the car without neutral

If you cannot get under the car safely, **wheel dollies / go-jacks** under all four
wheels let you move it without releasing Park. A mobile mechanic or a tow with
skates can also do it. Do not drag the car on its tires with the park pawl engaged.

---

## After you move it

- Put the park release back (counter-clockwise) before reconnecting power.
- Reconnect and charge the battery.
- Then check **Z6000\*4B** (M6, 8 Nm) — see `docs/Z6000-ground-point.html`.
- Re-scan before clearing codes.

---

## Sources

- BMW 4 Series owner’s manual, towing section.
- FCP Euro, ZF 8HP neutral safety switch bypass.
- AGA Tools, 8HP park release tool (BMW bulletin B04 20 19).
- This project’s `bmw-428i-diagnosis-notes.md`, §8.
