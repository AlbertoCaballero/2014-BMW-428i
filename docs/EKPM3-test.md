# EKPM3 module check — 2014 BMW 428i (F32, N20)

**Module:** EKPM3 / EKP fuel-pump control module
**Location:** under the right rear seat bolster/cushion, passenger side, near the fuel tank.
**Connectors:** a **16-pin** connector (power, ground, PT-CAN) and a **4-pin** connector (pump motor output). Verify pin numbers against the wiring diagram for your VIN.

> Safety: fuel vapours, battery, and a live starter cable are in this area. No sparks,
> no smoking, disconnect the battery negative before unplugging connectors, and
> don't probe SRS wiring.

---

## Tools

- Multimeter (DC volts, ohms)
- 12 V test light or a small 12 V bulb
- Fused jumper lead (for the direct pump test)
- Plastic trim tools, 10 mm socket, terminal pick
- Contact cleaner
- Battery charger
- Clamp meter (optional, for pump current)
- Scan tool (BD300 or the deep-scan tool)
- Wiring diagram / pinout for your VIN

---

## 1. Power and ground at the 16-pin connector

Ignition on, black probe on battery negative:

- **Constant B+** and **ignition-switched B+**: should be battery voltage.
- **Ground pin**: measure voltage drop from the EKP ground pin to battery negative; **< 0.1 V**.
- **Wiggle the fuse box, harness and connector** while watching the meter. A drop means the feed/carrier is still intermittent.

If input power/ground is missing or drops, stop here: the carrier/harness is the problem, not the module.

## 2. PT-CAN at the module

With ignition on, measure each PT-CAN wire to ground:

- approximately **2.5 V** on each line;
- 0 V or 5 V indicates a bus fault;
- check the pins for corrosion or being pushed back.

The EKP must be able to talk to the DME. If the bus is dead, the module cannot report status even if it is good.

## 3. Output at the 4-pin connector

Key-on prime and while cranking, measure the pump output:

- expect roughly **10–11.6 V** (a DMM may average the PWM);
- a 12 V bulb should light, dimly or brightly;
- **0 V with good input power/ground** means the EKP is not driving the pump.

Do not run the output into a short; use the pump or a suitable load.

## 4. Pump prime and direct test

- Listen for the LPFP prime at key-on (rear seat/filler neck).
- Disconnect the pump connector and feed the pump from a **fused** 12 V source.
  If it runs, the pump is fine and the EKP/command side is the problem.
  If it does not run, the pump is dead.

## 5. Pump current (if you have a clamp meter)

Healthy LPFP is roughly **8–12 A**. Much higher means the pump is drawing too much and may have damaged the EKP.

## 6. Scan tool / live data

- Read DME codes: is `CDA524` current?
- Read EKP codes/live data if the tool supports the module.
- Check rail pressure target vs actual during crank.
- If the tool has a fuel-pump activation test, command the pump and listen.

## 7. Visual

- Heat damage, water, corrosion or melted pins at the module and connectors.
- Loose or pushed-back pins.
- Correct part number and connector type.

---

## Interpretation

| Result | Conclusion |
|---|---|
| Input power/ground missing or drops when wiggled | **Fuse carrier/harness** — fix/replace it |
| Input good, PT-CAN good, output **0 V** | EKP not driving — **module or command** |
| Input good, output ~11 V, pump silent | **LPFP** is the problem |
| Pump runs on direct 12 V | Pump fine; EKP/command side |
| Rail pressure builds during crank | Fuel is okay; look at spark/immobilizer |
| `CDA524` persists with good power/ground/CAN | EKP communication/module suspect |

---

## Replacing the module

- Replace/repair the **fuse carrier first**; a loose feed can damage the new module.
- Keep the old module and packaging until the new one is proven.
- Aftermarket “no coding” EKPM3 units may be plug-and-play; genuine BMW units are
  usually uncoded and need coding. The BD300 cannot code — if the new module does
  not communicate, you’ll need ISTA/E-Sys or a shop.
- After it runs, check pump current and fuel pressure; a failing pump can kill the
  new module.
