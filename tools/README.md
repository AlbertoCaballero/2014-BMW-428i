# `bmw_enet.py` — BMW F-series ENET reader

Read-only UDS diagnostics over BMW's HSFZ transport. No pip installs, no root
(except for binding discovery to a specific interface), Python 3.11+.

Tested against a simulated ZGW. **Not yet run on the car** — the first real
session is the validation.

## What it does

| Command | Purpose |
|---|---|
| `discover` | Find the car's gateway (UDP 6811 broadcast, TCP scan fallback) |
| `scan` | Probe diagnostic addresses `0x00`–`0xFF`, list which modules answer |
| `dtc` | Read fault codes from all responders (or `--addresses`) |
| `ident` | Read VIN / part number / software / supplier DIDs |
| `did` | Read arbitrary DIDs from one module |
| `clear` | Clear fault codes — **gated**, refuses without an explicit flag |

Every run writes a JSON capture under `captures/` with the raw hex of every
request and response. That is the file to keep and share.

## Quick start

```bash
cd ~/Projects/Automotive/2014-BMW-428i

# 1. Plug the ENET cable in, ignition ON (engine off), driver's belt buckled.
ip addr show            # the ENET interface should have a 169.254.x.x address
ip link show            # it must show "state UP" / carrier

# 2. Find the car
python3 tools/bmw_enet.py discover --interface <iface>

# 3. See which modules talk
python3 tools/bmw_enet.py scan --gateway <car-ip>

# 4. Read and save fault codes
python3 tools/bmw_enet.py dtc --gateway <car-ip>

# optional: identify modules, read a specific DID
python3 tools/bmw_enet.py ident --gateway <car-ip> --address 0x12
python3 tools/bmw_enet.py did   --gateway <car-ip> --address 0x12 --did F190,F187,F189
```

If `discover` finds nothing, pass `--gateway` explicitly once you know the IP
(`ip neigh show dev <iface>` after link-up often reveals it).

## Safety model

- Default traffic is **read-only**: `10` (session), `22` (read DID),
  `19` (read DTCs), `3E` (tester present).
- `clear` is the only mutating command and requires
  `--yes-i-have-saved-codes`. It is intentionally awkward.
- No coding, no flashing, no actuator tests. Those need ISTA/E-Sys and a
  stable power supply.
- Keep the battery on a charger for long sessions. Low voltage is how modules
  get bricked.

## Protocol notes (why this works on an F32)

- F-series uses **HSFZ**, not ISO 13400 DoIP: TCP **6801**, discovery UDP
  **6811**, tester `0xF4`, gateway `0x10`.
- HSFZ frame: `u32 length | u16 control | u8 src | u8 dst | UDS…`, where
  `length` counts `src + dst + UDS` (not the 6-byte header).
- `control 0x0001` = diagnostic message, `0x0002` = gateway ACK (ignored),
  `0x0040` = wrong tester address, `0x0011` = identification.
- Routing activation is **not** required, unlike DoIP.
- OBD pin 8 must be pulled up through the cable's ~510 Ω resistor, or the
  car never brings Ethernet up.

## Limitations

- No BMW fault-code **text** decoding, no test plans, no live-data map. It
  gives you exact codes, modules and raw responses; interpretation is manual
  (or ISTA).
- Address names beyond ZGW/DME/EGS/CAS are unverified. Trust `scan`, not the
  labels.
- Some ECUs need a specific session/security sequence before they answer
  certain reads; those will show "no response" rather than an error.
- Multi-frame UDS is not implemented, so very large DID responses may be
  truncated by the ECU (negative response, not corruption).

## Troubleshooting

| Symptom | Check |
|---|---|
| No interface / no link | Cable seated, ignition on, pin 8 resistor, try another USB-Ethernet adapter |
| Link up, no `discover` | Laptop IP is `169.254.x.x`; try `--interface`; try `tcpdump -i <iface> -n udp port 6811` |
| Module times out | Wrong address, module asleep, or needs a different session; increase `--timeout` |
| `gateway error 0x0040` | Tester address rejected; this build uses `0xF4` |
| Everything times out after one module | Vehicle went to sleep; cycle ignition, re-run |
