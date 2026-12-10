**1. Hardware Requirements**

- **Cable:** Passive **ENET (RJ45-to-16-pin OBD2)** cable with a ~510–560 Ω activation resistor between pins 8 and 16.
- **Laptop Interface:** Built-in RJ45 Ethernet port or a standard USB-to-Ethernet adapter.

---

**2. Linux Network Interface Setup (Direct / Packet Inspection)**

Linux recognizes the ENET connection as a standard network interface (`eth0` or `enp*`). F-series BMWs put the Central Gateway (ZGW) on link-local addressing (`169.254.x.x`); individual ECUs sit behind the gateway.

> **Protocol note:** an F-series car (F30/F32 and siblings) uses BMW's proprietary **HSFZ** transport — TCP **6801** for diagnostics, UDP **6811** for discovery, tester address `0xF4`, gateway `0x10`. ISO 13400 **DoIP** (TCP/UDP 13400) is the newer G-series path; don't assume port 13400 on an F32.

```bash
# Identify your Ethernet interface name
ip link

# Assign a link-local IP address and bring the interface up
sudo ip addr add 169.254.1.10/16 dev <interface>
sudo ip link set <interface> up
```

- **Traffic inspection:** `wireshark` or `tcpdump -i <interface> -n` (look for UDP 6811 discovery and TCP 6801).
- **Read-only client:** `tools/bmw_enet.py` already does discovery, address scan, DTC reads and identification — see `tools/README.md`.

---

**3. Option A: Full-Featured Diagnostics & Coding (Windows VM on Linux)**

BMW's dealer and engineering tools require Windows `.NET` and Visual C++ runtimes. Running a Windows 10/11 VM (via QEMU/KVM, VirtualBox, or VMware) is the standard setup.

- **VM Network Configuration:**
    1. Set the VM network adapter to **Bridged Mode** mapped directly to your physical Ethernet port or USB-to-Ethernet adapter (do not use NAT).
    2. Disable Wi-Fi inside the Windows guest while connected to the car so traffic routes strictly over the `169.254.x.x` link-local Ethernet interface.
    3. Set the Windows Ethernet adapter IPv4 settings to **Obtain an IP address automatically (DHCP)**—Windows will automatically fall back to APIPA (`169.254.x.x`) and negotiate with the car's ZGW.
- **Software Stack:**
    - **BMW ISTA+ (Rheingold):** Full-system diagnostics, reading/clearing fault codes, live sensor telemetry, guided troubleshooting trees, and service functions (e.g., battery registration, transmission adaptations, electronic parking brake service).
    - **BMW E-Sys + PSdZData Lite:** FDL (feature) and VO (Vehicle Order) coding (e.g., Auto Start/Stop memory, mirror folding, digital speedometer). *Use **PSdZData Lite** (~2–4 GB) for coding; **PSdZData Full** (~100+ GB) is only needed for flashing ECU firmware.*

---

**4. Option B: Native Linux Open-Source Utilities**

While there is no native Linux GUI equivalent to ISTA+ or E-Sys, you can run command-line UDS diagnostics natively on Linux:

- **`tools/bmw_enet.py`** (in this repo): stdlib-only HSFZ/UDS client for F-series. `discover`, `scan`, `dtc`, `ident`, `did`; read-only by default; writes a JSON capture of every exchange. Start here.
- **EdiabasLib:** Open-source `.NET` EDIABAS interpreter supporting ENET/HSFZ. Runs on Linux via `mono-runtime` (`EdiabasTest.exe`), but needs BMW `.prg`/`.grp` ECU description files.
- **EdiabasX:** reported TypeScript/C11 port with CLI/TUI and a web interface. *(Unverified — confirm the project exists and supports HSFZ before relying on it.)*

---

**5. Vehicle Connection & Safety Checklist**

1. **Ignition State:** Press the Start/Stop button **without** pressing the brake pedal to turn ignition on (engine off).
2. **Prevent Sleep Mode:** Buckle the driver's seatbelt so the car does not time out and shut down modules mid-session.
3. **Voltage Stability:** Connect a battery charger/maintainer (**≥ 12.5 V**) before coding or extended diagnostics. Voltage drops during CAFD writes can corrupt control modules.
4. **Mandatory Backups:** In E-Sys, always read and save backups of your original **FA (Vehicle Order)** and **SVT/CAFD** files before modifying any parameters.

