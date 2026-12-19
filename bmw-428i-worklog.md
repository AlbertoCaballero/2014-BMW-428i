# BMW 428i (F32) — Work Log & TO-DO

Vehicle: 2014 BMW 428i (F32), N20, ZF 8HP, ~154,000 km
Started: 2026-11-30
Companion: `bmw-428i-diagnosis-notes.md` (evidence + hypotheses), `STACK.MD` (tooling),
`tools/README.md` (reader usage)

> **Rule for this file:** log what was *actually done*, with date, result and
> the saved file. Don't log intentions here — those go in the TO-DO.

---

## ⚠️ Warnings — read before touching the car

1. **Stop cranking it.** Every attempt drains the battery further and, if the
   timing were the problem, could make it worse. Diagnose before cranking again.
2. **Charge before scanning.** Modules brown out at low voltage; a weak battery
   can *cause* a no-start and can corrupt modules during long sessions.
   Charge at **14.8 V from the engine-bay service port** — **never clamp the
   charger onto the IBS** on the negative terminal (SI B61 11 09).
3. **Do not clear fault codes** until the `dtc` capture is saved and reviewed.
   Clearing destroys freeze-frame evidence.
4. **No coding or flashing** until the fault is fixed and the battery is known
   good. A voltage drop mid-write can brick a module. Back up FA/SVT first.
5. **Don't drive it** while it is rough or stalling: you lose power steering and
   brake assist. Tow or flatbed if it needs to move far.
6. **Battery registration deletes the energy history.** Run Energy Diagnosis
   first if you plan to replace/register the battery.
7. **Transmission fluid service stays on hold** until the engine fault is fixed.
   The fill-level procedure is the risky part; read §7 of the notes first.
8. **Under-car work:** stands, not just a jack; chock the opposite side.
9. **Don't disconnect the battery** unless a procedure requires it; expect
   adaptations/clock/window resets if you do.

---

## Status at a glance

| Item | State |
|---|---|
| Symptom | Cranks but does not fire after bending fuse pins; “Ignition On” warning |
| Last ran | Cleared codes; 5 codes; CDA524 persists; **new EKP is the wrong part number**; DME commands pump ~40 l/h; prime heard; no start |
| Next action | **Return/exchange EKP for 16147411596 / 16147426095; fix the carrier; retest** |
| Codes read | **Yes** — BD300 scans + deep scan `Scan Reports/after-failed-communication.pdf` |
| Persistent code | DME `CDA524` — EKP still not reporting to the DME |
| New code | DME `138102` — exhaust flap activation: **short circuit to ground** (separate circuit) |
| EKP module | `0x17` silent **while the fuse contact was bad**; still the prime suspect for the no-start |
| Probable root cause | Rear fuse carrier was loose; **ENET routing to DME/EGS/CAS is down while the modules answer an OBD CAN scan → ZGW/PT-CAN routing suspect** |
| Other active codes | ZGW `801C20` (memory full); CAS mirror LIN `D90D0A`/`D90D0D`; SMFA `802A08` — unrelated |
| Battery / charging | 12.37 V rest; not fully charged. Measure crank voltage before condemning it |
| Parts replaced | Fuses 151 (5 A), 152 (5 A), 153 (5 A) |
| ENET cable | Working, but the gateway only routes to `0x60`/`0x63` right now |
| Reader | `tools/bmw_enet.py` working; live/partial scans saved |
| Next action | **Use the working tool for live data; check EKP power/output; inspect the exhaust-flap wiring; replace the carrier** |

---

## TO-DO

### Now — before any parts

- [x] **ENET verified** — link up, car reachable at `169.254.199.99` (HSFZ 6801).
- [ ] **Terminal 15 is not reaching the DME/EGS/CAS** — only `0x60`/`0x63` answer; check DME/IVM feed, PT-CAN and grounds.
- [ ] **Charge the battery.** 14.8 V, engine-bay service port, until float.
      Record start voltage, charger behavior, end voltage.
- [ ] **Photograph every dash message** (including 229/415 if present).
- [ ] **Record rested voltage** after the charge (1–2 h rest).
- [ ] **Record minimum voltage during crank** (multimeter min/max or a helper
      watching). Below ~9.5–10 V means power is part of the fault.
- [ ] Inspect: battery terminals, IBS connector/clamp, engine-to-body ground
      strap, engine-bay jump post.
- [ ] Find **Z6000\*4B** (engine block near the starter) and torque to **8 Nm**
      per SB 10051359. Photograph before/after.
- [x] **Connect ENET and scan** — 19 modules answered; DME `CDA524` is active; **EKP `0x17` did not answer**.
      Capture: `captures/20261202-live-dtc.json`.
- [ ] Observe and write down: **crank speed** (normal/slow), **tach needle
      moves?**, **fuel pump prime?**, **spark?**, any fuel smell.
- [ ] Send the `dtc` capture + those observations for interpretation.

### Next — rear fuse carrier / loose sockets

- [ ] **Do not drive it.** An intermittent main feed can cut the engine at speed.
- [ ] **Stop wiggling fuses with the engine running** — arcing/fire risk.
- [ ] **Stop bending the fuse pins.** You can spread or break terminals and move the fault to another circuit.
- [ ] **Charge the battery** (12.37 V is not full) and measure crank voltage at the posts; below ~9.5–10 V can cause a crank-no-fire.
- [ ] **Scan with ENET:** does DME `0x12` answer? Does EKP `0x17`? That splits ignition vs fuel.
- [x] **Fuse voltage checked:** 137/144/145/146 and the fuel fuses show battery voltage with ignition on; none blown. Power reaches the carrier at rest.
- [x] **Engine-bay fuse voltages:** with ignition on, 18/19/21/23/25/29/36/37/43/46/47/58 all show battery voltage; no blown fuses. The DME/IVM main relay is closing.
- [ ] **Main engine-to-chassis strap (optional rule-out):** heavy jumper from a clean
      engine-block ground point to a chassis ground. If the car starts, the strap is bad.
      Most useful for no-crank/slow-crank; this car cranks, so it is low priority.
- [ ] **Check Z6000\*4B** — M6, 8 Nm, next to the starter; see `docs/Z6000-ground-point.html`.
- [ ] **DME connector:** constant B+, ignition-switched B+, and ground (ground pin to battery negative < 0.1 V).
- [ ] **PT-CAN at OBD pins 6/14:** ~60 Ω ignition off, ~2.5 V on each with ignition on.
- [ ] **IVM/main relay output** — live fuses at the carrier do not prove the IVM is feeding the DME.
- [ ] **Check the IVM / DME switched power** at the DME connector: constant B+, ignition-switched B+, ground. Live fuses don't prove the IVM output.
- [ ] **Check PT-CAN:** at OBD pins 6/14, ~60 Ω ignition off and ~2.5 V on each with ignition on. DME/EGS/EKP are all offline together.
- [ ] **Check the engine ground strap / Z6000\*4B** and the DME ground.
- [ ] **Engine-bay DME/IVM fuses:** 19, 21, 23, 36, 37, 43, 46, 47; also 18 (OBD)
      and 25/29/58 (DSC). Check the DME main relay in the auxiliary panel.
- [ ] **Z6000\*4B ground:** M6 bolt, 8 Nm, next to the starter — see
      `docs/Z6000-ground-point.html`.
- [ ] **Check the DME/IVM fuses** in the trunk box: 137 (20 A), 144 (10 A), 145 (15 A), 146 (5 A). Also verify 149/150/151/165 and their ratings.
- [ ] **Check for spark and pump prime** if the DME answers.
- [x] **Fuses replaced:** 151, 152, 153. Car started immediately; 14.5 V across
      them; died when the box was wiggled. Sockets fit loosely.
- [ ] **Inspect the rear fuse carrier** (trunk box, positions 100–166):
      heat/melt/brown plastic around 151–153, spread or corroded terminals,
      water or rust in the box, and the back-side connectors/main feed.
- [ ] **Inspect the used carrier:** part number match/supersession, fuse layout,
      tight terminals at 151–153 / 137–146 / 149–151 / 165, no heat, water or
      corrosion, and intact back connectors. If it fails, don't install it.
- [ ] **Bench-check the current carrier** while sourcing a dry/new one — see
      `docs/fusebox-bench-check.md`. Re-tensioning is temporary; don't drive until stable.
- [ ] **Inspect the harness below the carrier:** factory splices vs aftermarket butt
      connectors/tape; wiggle with a meter/load on the main feed, ground and EKP/DME
      circuits; repair bad splices properly.
- [ ] **Replace the fuse carrier/holder.** New fuses are temporary; a spread
      terminal will loosen again. Match the part number and transfer fuses one
      by one (photograph the layout first).
- [ ] **Verify the EKP is the F-chassis variant** and cross-references
      16147411596 / 16147426095. Do not install an E-chassis module.
- [ ] **Install the EKP after the carrier**; keep the old module. Clear codes
      with the BD300; if it still does not communicate/start, coding may be
      required via ISTA/E-Sys (the BD300 cannot code).
- [ ] **Check the main feed and ground** to the box; with ignition off, wiggle
      the main connector and look for voltage changes.
- [ ] **After repair:** re-scan; EKP `0x17` should answer and `CDA524` should go
      historical. Save the scan before clearing anything.
- [ ] **Verify under load:** 14.5 V at 151/165 running, and no drop when the
      harness/box is flexed.
- [ ] Only if `0x17` is still silent on a known-good supply: measure EKP
      power/ground, then treat the module as suspect.
- [ ] Pump current ~8–12 A if you can measure it (a failing pump kills EKPs).
- [ ] Battery load/conductance test once charged (12.6 V is okay, but it is 3 years
      old and unregistered).
- [ ] **Passenger-seat yellow module:** scan ACSM/OCS after the car runs; fix the
      twisted pin with the battery disconnected. Airbag warning is separate from the no-start.
- [ ] **Move the car:** see `docs/8HP-neutral-release.md`.

### Later — only after it runs and drives

- [ ] Decide on battery replacement; if replacing, run Energy Diagnosis first,
      then register the new battery (correct type/capacity).
- [ ] ZF 8HP drain-and-fill with pan/filter (not a flush), per §7 of the notes.
- [ ] Optional: parasitic draw test (sleep current target ~<50 mA; BMW can take
      ~70 min to sleep).
- [ ] Optional: ISTA in a bridged Windows VM for guided diagnosis / coding.

---

## Voltage readings

Measured at fuse 151 (5 A, fuel-pump control) to ground, unless noted.

| Point | Condition | Reading |
|---|---|---|
| Fuse 151 | battery only | 12.2 V |
| Fuse 151 | ignition on | 12.1 V |
| Fuse 151 | cranking, no start | 11.1 V |
| Fuse 151 | second attempt, engine running rough | **9.3 V** |
| Fuse 151/152/153 | engine running, new fuses | **14.5 V** (then died when the box was wiggled) |

The 9.3 V running reading is abnormal and is the next thing to split: battery/charging collapse vs. a drop in the fuse/socket/wiring. Measure battery posts at the same moment.

---

## Session log

| Date | Action | Result | Evidence |
|---|---|---|---|
| 2026-11-30 | Reviewed notes, corrected 4 source/consistency issues | Loose-ground TSB was promoted to #1 at the time; superseded by the 12-01 scans | `bmw-428i-diagnosis-notes.md` |
| 2026-11-30 | Built native HSFZ/UDS reader | `discover`/`scan`/`dtc`/`ident`/`did`/`clear`; mock-tested against a fake ZGW | `tools/bmw_enet.py`, `tools/README.md` |
| 2026-12-01 18:27 | BD300 whole-vehicle scan, after low-voltage episode | 68 codes / 16 systems, mostly undervoltage; DME `CDA524` + `110001` + `11A002` | `Scan Reports/after-low-battery-voltage.pdf` |
| 2026-12-01 18:41 | Cleared codes, rescanned | 5 codes left; DME `CDA524` persists; rest unrelated | `Scan Reports/after-code-clearing.pdf` |
| 2026-12-01 18:45 | Started, ran rough, rescanned | Same 5; `CDA524` still current | `Scan Reports/after-code-clearing-and-rough-running.pdf` |
| 2026-12-01 18:51 | Battery check after rough run | 12.587 → 12.6 V; rough again immediately; then no start | this file |
| 2026-12-02 15:00 | ENET session attempt | Link up 100 Mb/s, laptop `169.254.91.76/16`; discovery + full `/16` ARP scan found no vehicle; DHCP timed out | this file |
| 2026-12-02 15:20 | Live ENET scan, car awake | 19 modules answered; DME `CDA524` active (`0x2F`); **EKP `0x17` absent**; other active codes unrelated | `captures/20261202-live-dtc.json` |
| 2026-12-02 15:31 | Generated visual topology | Self-contained HTML with bus map, module table, fault chain and next checks | `bmw-428i-topology.html` |
| 2026-12-02 | Fuse check 151 (5 A) + 165 (20 A) | Both continuity; 165 clean; 151 blades darkened (152/153 similar). 151 = fuel-pump control. Voltage-drop test pending | this file |
| 2026-12-02 | Fuse 151 voltage check | 12.2 V rest, 12.1 V ign, 11.1 V crank; second attempt started rough and 151 fell to **9.3 V**; no fuse heat | this file |
| 2026-12-02 | Replaced fuses 151/152/153 | Car started immediately; 14.5 V across fuses; died when the box was wiggled; sockets fit loosely | this file |
| 2026-12-02 | Adjusted fuse pins; now cranks but no fire | “Ignition On” warning; battery 12.37 V; fuse contact still suspect | this file |
| 2026-12-02 18:24 | ENET scan after pin adjustment | Only `0x63` and `0x60` answered; **DME `0x12`, EGS `0x18`, CAS `0x40` all offline** | `captures/20261202-182439-scan.json` |
| 2026-12-02 18:30 | Re-scan after ignition cycle | Same: only `0x60` and `0x63`; DME/EGS/CAS still offline | this file |
| 2026-12-02 | Fuse voltage check (137/144/145/146 + fuel) | All show battery voltage, none blown; DME still offline | this file |
| 2026-12-02 | Created fuse checklist + Z6000 locator | Fuse numbers grouped by box; ground point M6/8 Nm with TSB photo | `docs/` |
| 2026-12-02 | Engine-bay fuse voltages | Ignition on: 18/19/21/23/25/29/36/37/43/46/47/58 all battery voltage; no blown fuses | this file |
| 2026-12-02 | ENET re-check + functional addressing | Only `0x60`/`0x63` via HSFZ; `0xDF` reaches only those; no DME/EGS/CAS. Other tool reaches modules via OBD CAN. | this file |
| 2026-12-02 20:16 | Deep scan (other tool) | DME alive; `CDA524` + new `138102` exhaust flap short to ground; 15/19 systems normal | `Scan Reports/after-failed-communication.pdf` |
| 2026-12-03 | Inspected passenger-seat yellow module | Likely OC3/OCS SRS module; one connector pin twisted; airbag-related, not no-start | `pictures/` |
| 2026-12-04 | Reviewed Gemini main-ground suggestion | Jumper bypass is valid for the main strap; symptom is crank-no-fire, so Z6000/EKP/fuse carrier remain the priority | this file |
| 2026-12-08 | Z6000\*4B removed, cleaned, retightened | Ground was clean and tight; no change, still crank-no-fire | this file |
| 2026-12-08 16:40 | Scan before ground check | CDA524 + 138102; new ICM 482793 front-left ride height sensor invalid (car lifted) | `Scan Reports/before-engine-ground-check.pdf` |
| 2026-12-09 | Received used rear fuse carrier | Older unit, looks complete; inspect part number/terminals before fitting | this file |
| 2026-12-09 | EKP module received | Aftermarket EKPM3; seller claims no coding; BD300 cannot code | this file |
| 2026-12-09 | Used fuse carrier marking | “6114 V8” is a mold/short code; full 11-digit part number still to verify | this file |
| 2026-12-09 | Current fuse carrier inspected | Looks clean, no corrosion; bench check planned while sourcing a replacement; used box rejected (flood) | this file |
| 2026-12-09 20:22 | New EKPM3 installed; scan | `CDA524` persists; new REM `804843` tailgate lock short to ground; click near module; no start | `Scan Reports/after-new-ekpm3-module-installed.pdf` |
| 2026-12-09 20:56 | Cleared codes, rescanned | 5 codes: `CDA524`, `801C20`, CAS mirror, SMFA; exhaust flap/ICM/REM cleared | `Scan Reports/after-new-ekpm3-module-installed-cleaned-codes.pdf` |
| 2026-12-09 | Compared EKP labels | Original `1614 7371832 01`; new `1614 7276073 01` — different variant/software; likely wrong part | `pictures/ekpm3-module-compare.jpg` |
| 2026-12-09 | Seller listing checked | “Fits 428i” but OEM list is `16147276073`, `16147268462`, etc.; does **not** include `16147411596`/`16147371832` | this file |
| 2026-12-10 | Second EKP photo checked | `1614 7411596 01` → **16147411596** — correct F32 N20 part; coding may still be needed | this file |
| 2026-12-14 | Correct EKP 16147411596 arrived | Pre-install checks pending: harness splices, EKP power/ground/PT-CAN; carrier good; coding status unknown | this file |
| 2026-12-15 | Inspected second replacement EKP label vs box | **Wrong unit again:** module label reads `EKPM3 1614 7276073 01` (same as first replacement, SWFL `000.128.008`, HWEL `000.001.001`). Box label says `replaces 16147411595` — wrong suffix (`595`, not `596`). Do not install; return/exchange and require photo of actual label `1614 7411596 01` | this file |
| 2026-12-15 17:26 | Installed aftermarket EKPM3 and scanned | Still crank-no-start; same 5 codes; DME `CDA524` persists (EKP still not reporting to DME). 15 systems normal, 4 with faults | `scan/second-wrong-module.pdf` |
| 2026-12-16 18:35 | Installed aftermarket EKPM3 (third module) and scanned | Still crank-no-start; unchanged 5 codes; DME `CDA524` current. EKP still not reporting to DME — fault not resolved by module swap | `scan/with-new-after-market-module.pdf` |
| 2026-12-18 | Measured EKP connectors with ignition on | **White 16-pin main connector:** thick supply **12.1 V**; **blue/red 2.6 V** (one PT-CAN leg normal); **red 18 MΩ** (floating/open — PT-CAN leg open circuit); **red/green 11.1 V** (wake-up normal). **Black pump-output connector:** **0.9 Ω green–black** (pump winding/harness continuity; other pins shield/unused). Fault isolated to open red PT-CAN wire/branch, not EKP or open pump | this file |
| 2026-12-09 | Bench-tested current fuse carrier | Box looks good; harness below has split/joined connections — suspect splices/connectors, not the box | this file |

---

## Data inventory

| File / dir | Contents |
|---|---|
| `bmw-428i-diagnosis-notes.md` | Evidence, hypotheses, procedure references |
| `STACK.MD` | ENET / VM / tooling setup |
| `bmw-428i-worklog.md` | This file: actions, TO-DO, warnings |
| `tools/bmw_enet.py` | Read-only ENET reader |
| `tools/README.md` | Reader usage + protocol notes |
| `bmw-428i-topology.html` | Visual bus/module map, fault chain and next checks |
| `tools/make_topology.py` | Regenerates the topology HTML |
| `docs/fuse-checklist.md` | Fuse numbers to test, grouped by box |
| `docs/Z6000-ground-point.html` | Locator + procedure for the engine ground point |
| `docs/Z6000-ground-point.md` | Markdown version of the ground-point doc |
| `docs/z6000-ground-point.png` | Enhanced TSB locator photo |
| `tools/make_z6000_doc.py` | Regenerates the locator HTML |
| `docs/8HP-neutral-release.md` | How to move the car when it won't start |
| `docs/fusebox-bench-check.md` | Bench-check procedure for the rear fuse carrier |
| `docs/EKPM3-test.md` | EKPM3 power/output/pump test checklist |
| `docs/EKP-repair-options.md` | Repair options for the original EKP/EKPM3 |
| `docs/ekp-wiring-check.html` | Visual schematic of white 16-pin main / black 4-pin pump connectors, open red PT-CAN fault, test and repair steps |
| `pictures/` | Passenger-seat module/connector photos |
| `captures/` | JSON captures from the car (created on first run) |

---

## Decisions log

| Date | Decision | Why |
|---|---|---|
| 2026-11-30 | ENET/HSFZ is the primary diagnostic path; BD300 secondary | ENET reaches all modules + live data; BD300 likely can't show rail pressure/EKP data |
| 2026-11-30 | Charge before diagnosing | Low battery can cause the no-start and destabilize modules |
| 2026-11-30 | No parts ordered until codes are read | Symptoms are intermittent; guessing risks throwing parts at it |

---

## Open questions

- Is the 20 A EKP fuse intact, and what is the EKP part number?
- Does the EKP answer a scan (own codes / live data)?
- Rested voltage and crank voltage after charging?
- Crank speed and whether the tach moves?
- Does the fuel pump prime (listen at the rear seat / filler neck)?
- Is there spark?
- AGM or flooded battery, and what capacity?
- Does the P light on the shifter go out after locking?
