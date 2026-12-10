# Repairing the original EKP / EKPM3

**Why repair:** it is the correct part for your VIN, it keeps the original coding,
and it avoids the part-number/variant lottery. A repaired original is usually
plug-and-play — no coding.

---

## What usually fails

- The **pump driver** (MOSFET / half-bridge) — heat and pump current kill it.
- **Solder joints** at the heavy connector pins and power traces — cracked from heat/vibration.
- **Capacitors** and small driver components.
- **Corrosion/water damage** at the connector or board.

Symptoms match yours: no prime, intermittent stalling when hot, `CDA524`, pump
running at full speed or not at all.

---

## Option A — mail-in repair service (recommended)

Specialist services rebuild the original board and bench-test it. Examples:
UpFix, Module Repair Pro, and similar automotive-electronics shops. Some ship
internationally.

Ask them:

1. Do you repair the **BMW EKPM3 / EKP** specifically?
2. Do you **test under load and heat**, not just power-on?
3. Do you repair the **original board** (preserving coding), or swap the PCB?
4. What is the **warranty** (6–12 months)?
5. **Turnaround** and **international shipping**?
6. What happens if it is **not repairable** — refund, core, replacement?
7. Price, including return shipping.

Before sending:

- Remove the module (battery negative off, rear seat bolster).
- Photograph the label and connectors.
- Pack in an anti-static bag, insured.
- Record the tracking number.

## Option B — local automotive-electronics shop

Look for an **ECU/module repair** shop, not a general mechanic. Ask the same
questions, especially the **load/heat test**. A shop with a bench test can tell you
whether the module is actually bad before you spend on a replacement.

## Option C — DIY (only if experienced)

The module is often potted/conformal-coated and uses surface-mount parts. You need
hot-air rework, a microscope, and a good iron. The likely failure is the pump
driver or cracked connector solder joints. Replacing the whole board loses the
coding; repairing the original board preserves it. If you are not experienced with
SMD rework, don’t open it — you can destroy a part that is currently repairable.

---

## While it is away

- Bench-check/re-tension the **fuse carrier** (see `docs/fusebox-bench-check.md`).
- Inspect the **harness splices/connectors** below the carrier.
- If you can, measure **pump current** after it runs; a failing pump is what kills EKPs.
- Fix any water ingress in the trunk.

---

## Reinstall and verify

1. Battery negative off; install the repaired module; reconnect.
2. Battery on; ignition on; listen for prime.
3. Clear codes; scan — `CDA524` should clear and the EKP should report.
4. Start; check for fuel leaks.
5. Check **pump current** (~8–12 A) and rail pressure. If current is high, replace
   the pump so it doesn’t kill the repaired module.

---

## Bottom line

A mail-in repair of your original is the lowest-risk path: correct part, correct
coding, no compatibility guessing. Ask for a load/heat test and a warranty, and fix
the carrier/pump so the repaired unit survives.
