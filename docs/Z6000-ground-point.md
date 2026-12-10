# Z6000\*4B — engine ground point (N20)

**Vehicle:** 2014 BMW 428i (F32), N20
**What it is:** the DME/engine ground point on the engine block, next to the starter.
**Spec:** **M6 bolt, torque 8 Nm** (≈ 71 in-lb).
**BMW source:** SI B12 25 12 / NHTSA SB-10051359; recall 16V-919 also states the M6 / 8 Nm spec.

> The TSB is written for the F30 N20. Your F32 uses the same N20 engine family, so
> the ground point and procedure carry over. Verify the fastener and location on
> your engine before applying force.

---

## Why it matters

A loose Z6000\*4B can cause, sporadically:

- no start / crank-no-fire
- the engine stopping while running
- the transmission not shifting into gear
- the A/C compressor not turning on
- reverse lights not working
- various chassis and engine check-control messages

It is a **DME ground**, so a bad connection here can take the DME offline or make
it behave erratically — exactly the kind of fault that looks like a fuel or module
problem.

---

## Locator photo

![Z6000*4B ground point](z6000-ground-point.png)

*BMW TSB photo (SI B12 25 12 / SB-10051359). The white arrow points to the ground
point on the engine block next to the starter.*

The starter on the N20 sits under the intake manifold, on the left side of the
engine at the bellhousing. Z6000\*4B is the single M6 bolt on the block right next
to it, with a heavy ground cable attached.

---

## How to find it

1. **Battery negative off first.** The starter B+ cable is live at all times.
2. Let the engine cool completely. The turbo and exhaust are close to the starter.
3. **From below (RWD):** raise the car on stands, remove the engine undertray, and
   look up at the starter/bellhousing area with a bright light and a mirror.
4. **From above:** the factory route is to remove the engine cover and intake
   plenum. That gives the clearest view, but it is a bigger job.
5. Locate the **starter** — the large cylindrical motor at the bellhousing.
6. Look on the block **immediately next to the starter** for a single bolt with a
   heavy brown/black ground cable. That is Z6000\*4B.
7. Do not confuse it with:
   - the **engine-to-body braided strap** (usually near an engine mount),
   - the **battery negative cable** in the trunk,
   - the starter's large B+ cable (that one is live even with the battery connected).

If you cannot see it safely, stop. A shop with a lift can locate and torque it in
a few minutes; it is not worth guessing under a car on stands.

---

## Inspect and tighten

1. Disconnect the battery negative lead.
2. Clean the bolt head, cable terminal and block surface with contact cleaner and
   a brass brush. Look for corrosion, arcing marks or melted insulation.
3. If the bolt or cable terminal is damaged, replace it — do not just tighten a
   corroded joint.
4. Reassemble and torque the **M6 bolt to 8 Nm**. Use a 1/4" torque wrench; 8 Nm is
   near the bottom of a large wrench's range and easy to overtighten.
5. Reconnect the battery negative.
6. Re-scan before clearing anything. Save the codes first.

> The TSB says to clear codes if the ground was loose. Save the scan first; clear
> only after the repair is verified.

---

## Verify the repair

With the engine cranking (or running, if it starts):

| Test | Expected |
|---|---|
| Voltage drop, engine block to battery negative | **< 0.1–0.2 V** |
| Resistance, block to battery negative (meter leads zeroed) | **< 1 Ω** |
| DME `0x12` answers the ENET scan | yes |
| `CDA524` / no-start codes | historical or gone |

If the voltage drop is high, the ground is still bad. If it is good and the DME is
still offline, move to the DME/IVM feed and PT-CAN checks.

---

## Safety

- Battery negative disconnected before touching the starter area.
- Jack stands, never just a jack.
- Eye protection; the area is dirty and has sharp edges.
- No hot engine, no loose clothing near the starter/bellhousing.
- Do not overtighten the M6 bolt — 8 Nm only.

---

## Sources

- BMW SI B12 25 12, “Vehicle Does Not Start: Loose Ground Z6000\*4B”:
  https://static.nhtsa.gov/odi/tsbs/2012/SB-10051359-6131.pdf
- NHTSA recall 16V-919 (M6 bolt, 8 Nm):
  https://static.nhtsa.gov/odi/rcl/2016/RCRIT-16V919-3416.pdf
- Starter location: BMW F30 N20 repair information (starter under intake manifold,
  left side at the bellhousing).
