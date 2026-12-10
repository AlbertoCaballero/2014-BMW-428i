# Rear fuse carrier — bench check

**Car:** 2014 BMW 428i (F32)
**Purpose:** decide whether the current carrier can be reused while a replacement is sourced.
**Reality check:** this is a **passive** distribution box. A bench check can find loose
terminals, cracked bus bars, heat damage and bad connectors. It cannot restore
fatigued spring tension permanently.

---

## Safety

- Disconnect the **battery negative** first and wait a minute.
- Work on a clean bench; don’t let screws or tools fall into the box.
- Don’t force brittle plastic or bend the back connectors.
- Don’t use emery cloth or a file on plated terminals — it removes the plating.
  Use contact cleaner and a brass brush only where appropriate.
- Photograph everything before disassembly.

---

## Remove it

1. Battery negative off.
2. Lift the trunk floor and remove the trim needed to reach the carrier.
3. Photograph the fuse/relay layout and the back connectors.
4. Unbolt the carrier and disconnect the back connectors. Note their positions.
5. Keep the fuses and relays organised; don’t mix ratings.

---

## Bench checks

### 1. Visual

- Brown/melted plastic around any fuse or connector.
- Green/white corrosion, water lines, mud.
- Cracks in the plastic or bus bars.
- Loose rivets, screws or bolted joints.
- Read and record the full 11-digit part number.

### 2. Terminal tension

Insert a spare fuse blade into each critical socket and wiggle it:

- **151, 152, 153**
- **137, 144, 145, 146**
- **149, 150, 151, 165**

It should require a firm push and not fall out. Compare the suspect sockets to a
known-good one. Loose = spread female terminal.

### 3. Continuity

With a wiring diagram, check from each fuse socket to its output/connector. The
box is a distribution network, not simple one-to-one wiring, so use the diagram.
Look for opens, high resistance, or a circuit that changes when you gently flex
the carrier.

### 4. Load test (the useful one)

A multimeter’s continuity test uses almost no current and can pass a bad joint.
Use a **12 V load** (e.g., a 21 W bulb) through the suspect circuit:

- connect the load, wiggle the fuse/socket and flex the carrier,
- measure voltage drop across the joint,
- **< 0.1–0.2 V** is good; a jump means a bad contact.

Do this on 151/165 and the DME/IVM feeds.

### 5. Main feed and high-current links

Inspect the large bus bars, the high-current fusible links and their bolted/riveted
joints. Gently flex while watching for a voltage change. A cracked main feed can
take down several modules at once — which fits the intermittent DME/EGS/CAS
symptoms.

### 6. Back connectors

- Pins straight, not pushed back.
- Latches intact.
- No corrosion or water marks.
- Connector seats fully with a click.

---

## Re-tensioning (temporary)

You can close a spread female terminal slightly with a proper **terminal pick** —
not a screwdriver — and test with a fuse blade. It may restore contact for a while,
but the metal is already fatigued. Treat it as a temporary measure while the
replacement is on order.

Do **not** re-tension the main bus bars or high-current joints unless you have the
right tools; a bad joint there is a fire risk.

---

## Reinstall and verify

1. Reconnect the back connectors; they should click.
2. Reinstall the carrier and fuses/relays.
3. Battery negative on.
4. Ignition on; measure voltage at 151/165 and the DME/IVM fuses.
5. Wiggle the box/harness and watch for drops.
6. Re-scan; EKP should answer and `CDA524` should go historical.

---

## Decision

| Finding | Action |
|---|---|
| Only mild terminal looseness, no heat/cracks | Re-tension, use temporarily, replace soon |
| Heat/melt, cracked bus bar, bad main feed | **Replace** — don’t reinstall |
| Corrosion/water | **Replace** — find and fix the leak |

Don’t drive the car until the feed is stable. The wiggle test already killed the
engine once; an intermittent main feed is a safety issue, not just a no-start.
