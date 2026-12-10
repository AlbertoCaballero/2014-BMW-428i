#!/usr/bin/env python3
"""
bmw_enet.py -- read-only diagnostics for BMW F-series over an ENET cable.

Transport : BMW HSFZ (proprietary), TCP 6801, UDS payloads.
            Routing activation is NOT required (unlike ISO 13400 DoIP).
Discovery : UDP 6811 broadcast ("00 00 00 00 00 11"), with a TCP fallback
            scan of the link-local /24s.
Addressing: tester 0xF4, ZGW/gateway 0x10 (BMW convention).

Read-only by default. The only mutating command is `clear`, and it refuses
to run unless --yes-i-have-saved-codes is passed. All traffic is written to
a JSON capture so a session can be reviewed offline.

No third-party packages. Tested on Python 3.11+ / Linux.

Examples
--------
    python3 bmw_enet.py discover
    python3 bmw_enet.py scan --interface enp0s31f6
    python3 bmw_enet.py dtc
    python3 bmw_enet.py dtc --gateway 169.254.1.20 --addresses 0x12,0x18,0x40
    python3 bmw_enet.py ident --address 0x12
    python3 bmw_enet.py did --address 0x12 --did F190,F187,F189

Exit codes: 0 ok, 1 no vehicle / no responder, 2 usage or safety refusal.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import ipaddress
import json
import os
import socket
import struct
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

# ---------------------------------------------------------------------------
# Protocol constants
# ---------------------------------------------------------------------------

HSFZ_TCP_PORT = 6801
HSFZ_UDP_PORT = 6811
TESTER_ADDR = 0xF4
ZGW_ADDR = 0x10
BROADCAST_LINKLOCAL = "169.254.255.255"

CTRL_DIAG = 0x0001        # diagnostic request / response (UDS inside)
CTRL_ACK = 0x0002         # gateway acknowledgement, no UDS
CTRL_TERMINAL15 = 0x0010
CTRL_IDENT = 0x0011       # vehicle identification data
CTRL_ALIVE = 0x0012
CTRL_ERRORS = {
    0x0040: "incorrect tester address",
    0x0041: "incorrect control word",
    0x0042: "incorrect format",
    0x0043: "incorrect destination address",
    0x0044: "message too large",
    0x0045: "diagnostic application not ready",
    0x00FF: "out of memory",
}

DISCOVERY_REQUEST = b"\x00\x00\x00\x00\x00\x11"   # len=0, control=0x0011

# Common F-series diagnostic addresses. Unverified beyond ZGW/DME/EGS/CAS;
# `scan` is the authoritative source. Values are decimal.
KNOWN_ADDRESSES = {
    0x17: "EKP / fuel-pump control (absent on this car — no comms)",
    0x18: "EGS transmission (common)",
    0x63: "gateway / ZGW (observed on this car)",
    0x60: "body module, large DTC memory (observed; likely CAS/FEM)",
    0x10: "ZGW on some F-series (not this car)",
    0x12: "DME engine electronics (common)",
    0x40: "CAS / car access (common)",
}

DTC_STATUS_BITS = [
    (0x01, "testFailed"),
    (0x02, "testFailedThisOperationCycle"),
    (0x04, "pendingDTC"),
    (0x08, "confirmedDTC"),
    (0x10, "testNotCompletedSinceLastClear"),
    (0x20, "testFailedSinceLastClear"),
    (0x40, "testNotCompletedThisOperationCycle"),
    (0x80, "warningIndicatorRequested"),
]

IDENT_DIDS = {
    0xF190: "VIN",
    0xF187: "spare part number",
    0xF188: "ECU serial number",
    0xF189: "software version",
    0xF18A: "supplier",
    0xF191: "hardware version",
}


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _hex(data: bytes | None) -> str:
    return "" if data is None else data.hex(" ").upper()


def _ascii(data: bytes) -> str:
    printable = bytes(c if 32 <= c < 127 else 0x2E for c in data)
    return printable.decode("ascii", "replace").strip("\x00 .")


def _now_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _decode_status(status: int) -> list[str]:
    return [name for bit, name in DTC_STATUS_BITS if status & bit]


def _parse_address(value: str) -> int:
    """Accept 0x12, 18, or bare hex such as F190."""
    value = value.strip()
    try:
        return int(value, 0)
    except ValueError:
        return int(value, 16)


# ---------------------------------------------------------------------------
# HSFZ connection
# ---------------------------------------------------------------------------

class HsfzError(RuntimeError):
    pass


class HsfzConnection:
    """One TCP/6801 session to the vehicle gateway."""

    def __init__(self, ip: str, timeout: float = 5.0, verbose: bool = False):
        self.ip = ip
        self.verbose = verbose
        self.history: list[dict] = []
        self.sock = socket.create_connection((ip, HSFZ_TCP_PORT), timeout=timeout)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(timeout)

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass

    def __enter__(self) -> "HsfzConnection":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # -- low level ---------------------------------------------------------

    def _recv_exact(self, n: int) -> bytes:
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise HsfzError("vehicle closed the TCP connection")
            buf += chunk
        return buf

    def _recv_frame(self) -> tuple[int, bytes]:
        header = self._recv_exact(6)
        length = struct.unpack(">I", header[:4])[0]
        control = struct.unpack(">H", header[4:6])[0]
        body = self._recv_exact(length) if length else b""
        return control, body

    def _send_frame(self, control: int, body: bytes) -> None:
        self.sock.sendall(struct.pack(">I", len(body)) + struct.pack(">H", control) + body)

    # -- UDS ---------------------------------------------------------------

    def request(self, target: int, uds: bytes, timeout: float = 1.0) -> bytes | None:
        """Send a UDS request and return the UDS response, or None on timeout."""
        body = bytes([TESTER_ADDR, target]) + uds
        self._send_frame(CTRL_DIAG, body)
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self._record(target, uds, None, "timeout")
                return None
            self.sock.settimeout(remaining)
            try:
                control, frame = self._recv_frame()
            except (socket.timeout, TimeoutError):
                self._record(target, uds, None, "timeout")
                return None

            if control == CTRL_ACK:
                continue
            if control in CTRL_ERRORS:
                if control == 0x0043:  # invalid destination: normal while scanning
                    self._record(target, uds, None, "invalid-destination")
                    return None
                raise HsfzError(f"gateway error 0x{control:04X}: {CTRL_ERRORS[control]}")
            if control in (CTRL_IDENT, CTRL_ALIVE):
                continue
            if control != CTRL_DIAG or len(frame) < 2:
                continue

            src, dst, payload = frame[0], frame[1], frame[2:]
            if src != target:
                # Stray/echoed frame for another module; keep listening.
                continue
            # BMW ECUs commonly answer 7F <sid> 78 (responsePending) first.
            if len(payload) >= 3 and payload[0] == 0x7F and payload[2] == 0x78:
                deadline = max(deadline, time.monotonic() + 5.0)
                continue
            self._record(target, uds, payload, "ok", src=src, dst=dst)
            return payload

    def _record(self, target: int, req: bytes, resp: bytes | None, status: str, **kw) -> None:
        entry = {
            "t": _now_iso(),
            "dst": f"0x{target:02X}",
            "request": _hex(req),
            "response": _hex(resp),
            "status": status,
        }
        entry.update(kw)
        self.history.append(entry)
        if self.verbose:
            arrow = "<--" if resp is not None else "   "
            print(f"  {self.ip} 0x{target:02X}  > {_hex(req)}  {arrow} {_hex(resp)}")


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------

def discover_udp(interface: str | None, timeout: float) -> list[dict]:
    """Broadcast a HSFZ identification request and collect responses."""
    found: dict[str, dict] = {}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if interface:
        if hasattr(socket, "SO_BINDTODEVICE"):
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, interface.encode())
            except OSError as exc:
                print(f"warning: could not bind to {interface}: {exc}", file=sys.stderr)
        else:
            print("warning: SO_BINDTODEVICE not available; ignoring --interface",
                  file=sys.stderr)

    try:
        sock.bind(("", HSFZ_UDP_PORT))
    except OSError:
        sock.bind(("", 0))

    sock.settimeout(0.4)
    targets = [BROADCAST_LINKLOCAL, "255.255.255.255"]
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for host in targets:
            try:
                sock.sendto(DISCOVERY_REQUEST, (host, HSFZ_UDP_PORT))
            except OSError:
                pass
        try:
            data, (ip, _port) = sock.recvfrom(4096)
        except (socket.timeout, TimeoutError):
            continue
        if len(data) < 6:
            continue
        control = struct.unpack(">H", data[4:6])[0]
        body = data[6:]
        if control != CTRL_IDENT:
            continue
        ident = _ascii(body)
        found[ip] = {"ip": ip, "ident": ident, "raw": _hex(data)}
    sock.close()
    return list(found.values())


def _local_linklocal_networks() -> list[ipaddress.IPv4Network]:
    nets: set[ipaddress.IPv4Network] = set()
    try:
        out = subprocess.run(
            ["ip", "-o", "-4", "addr", "show"],
            capture_output=True, text=True, timeout=3,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        out = ""
    for line in out.splitlines():
        parts = line.split()
        if "inet" not in parts:
            continue
        cidr = parts[parts.index("inet") + 1]
        if cidr.startswith("169.254."):
            try:
                net = ipaddress.ip_network(cidr, strict=False)
            except ValueError:
                continue
            # /16 is too big to scan; use /24 around the laptop.
            nets.add(ipaddress.ip_network(f"{net.network_address}/24", strict=False))
    nets.add(ipaddress.ip_network("169.254.1.0/24"))
    return sorted(nets)


def _tcp_open(host: str, port: int, timeout: float) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        return s.connect_ex((host, port)) == 0
    finally:
        s.close()


def discover_tcp_scan(timeout: float = 0.08, workers: int = 512) -> list[dict]:
    """The car picks a random 169.254.x.x address, so scan the whole /16."""
    net = ipaddress.ip_network("169.254.0.0/16")
    found: list[dict] = []
    lock = threading.Lock()

    def probe(host: str) -> None:
        if _tcp_open(host, HSFZ_TCP_PORT, timeout):
            with lock:
                found.append({"ip": host, "ident": "", "raw": ""})

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(probe, (str(h) for h in net.hosts()), chunksize=128))
    return found


def discover(interface: str | None, timeout: float) -> list[dict]:
    results = discover_udp(interface, timeout)
    if results:
        return results
    print("no HSFZ announcement; falling back to TCP scan of link-local /16...",
          file=sys.stderr)
    return discover_tcp_scan()


# ---------------------------------------------------------------------------
# UDS services (read-only)
# ---------------------------------------------------------------------------

def read_dtcs(conn: HsfzConnection, address: int, timeout: float) -> dict | None:
    # Enter extended session first; most BMW ECUs need it for DTC reads.
    conn.request(address, b"\x10\x03", timeout)
    resp = conn.request(address, b"\x19\x02\xff", timeout)
    if resp is None:
        return None
    if resp and resp[0] == 0x7F:
        # 0x22 conditionsNotCorrect -> retry in default session
        conn.request(address, b"\x10\x01", timeout)
        resp = conn.request(address, b"\x19\x02\xff", timeout)
        if resp is None:
            return None
    if not resp or resp[0] != 0x59 or len(resp) < 3:
        return {"address": address, "error": _hex(resp), "dtcs": []}

    mask = resp[2]
    data = resp[3:]
    dtcs = []
    for i in range(0, len(data) - 3, 4):
        hi, mid, lo, status = data[i:i + 4]
        dtcs.append({
            "code": f"{hi:02X}{mid:02X}{lo:02X}",
            "status": f"0x{status:02X}",
            "status_bits": _decode_status(status),
        })
    return {"address": address, "status_availability_mask": f"0x{mask:02X}", "dtcs": dtcs}


def read_did(conn: HsfzConnection, address: int, did: int, timeout: float) -> bytes | None:
    resp = conn.request(address, bytes([0x22, (did >> 8) & 0xFF, did & 0xFF]), timeout)
    if not resp or resp[0] != 0x62:
        return None
    if len(resp) >= 3 and ((resp[1] << 8) | resp[2]) != did:
        return None
    return resp[3:]


def read_ident(conn: HsfzConnection, address: int, timeout: float) -> dict:
    info: dict[str, str] = {}
    for did, name in IDENT_DIDS.items():
        raw = read_did(conn, address, did, timeout)
        if raw is None:
            continue
        info[name] = _ascii(raw)
    return info


def scan_addresses(conn: HsfzConnection, timeout: float, progress: bool) -> list[int]:
    found: list[int] = []
    for address in range(0x100):
        if address == TESTER_ADDR:
            continue
        try:
            resp = conn.request(address, b"\x3e\x00", timeout)
        except HsfzError:
            continue
        if resp and resp[0] == 0x7E:
            found.append(address)
            label = KNOWN_ADDRESSES.get(address, "")
            print(f"  0x{address:02X} responds" + (f"  ({label})" if label else ""))
        if progress and address % 0x20 == 0x1F:
            print(f"  ... scanned through 0x{address:02X}", file=sys.stderr)

    # Some ECUs (notably the DME at 0x12) answer slower than the fast scan window.
    for address in (0x12, 0x17, 0x18, 0x40, 0x60, 0x63):
        if address in found:
            continue
        try:
            resp = conn.request(address, b"\x3e\x00", max(timeout * 5, 1.0))
        except HsfzError:
            continue
        if resp and resp[0] == 0x7E:
            found.append(address)
            label = KNOWN_ADDRESSES.get(address, "")
            print(f"  0x{address:02X} responds (slow probe)"
                  + (f"  ({label})" if label else ""))
    return sorted(found)


# ---------------------------------------------------------------------------
# Capture + reporting
# ---------------------------------------------------------------------------

def write_capture(conn: HsfzConnection, path: str, extra: dict) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    payload = {"meta": {"created": _now_iso(), "gateway": conn.ip, **extra},
               "exchanges": conn.history}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return path


def default_capture_path(command: str) -> str:
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    return os.path.join("captures", f"{stamp}-{command}.json")


# ---------------------------------------------------------------------------
# CLI commands
# ---------------------------------------------------------------------------

def cmd_discover(args: argparse.Namespace) -> int:
    results = discover(args.interface, args.timeout)
    if not results:
        print("No vehicle found.")
        print("Check: cable seated, ignition on, link LED, and that the laptop got a")
        print("169.254.x.x address on the ENET interface (ip addr).")
        return 1
    for item in results:
        print(f"gateway  {item['ip']:<16} {item['ident'] or '(no ident string)'}")
    return 0


def _connect(args: argparse.Namespace) -> tuple[HsfzConnection, str]:
    gateway = args.gateway
    if not gateway:
        found = discover(args.interface, args.timeout)
        if not found:
            raise HsfzError("no vehicle found; run `discover` and check the cable/ignition")
        gateway = found[0]["ip"]
        print(f"Using gateway {gateway}")
    conn = HsfzConnection(gateway, timeout=args.connect_timeout, verbose=args.verbose)
    return conn, gateway


def cmd_scan(args: argparse.Namespace) -> int:
    conn, gateway = _connect(args)
    try:
        print(f"Scanning diagnostic addresses 0x00-0xFF on {gateway} ...")
        found = scan_addresses(conn, args.scan_timeout, progress=True)
    finally:
        conn.close()
    if not found:
        print("No module answered. Ignition on? Cable activation resistor (pin 8/16)?")
        return 1
    print(f"\n{len(found)} module(s) responded: " + ", ".join(f"0x{a:02X}" for a in found))
    path = write_capture(conn, args.capture or default_capture_path("scan"),
                         {"command": "scan", "found": found})
    print(f"capture: {path}")
    return 0


def cmd_dtc(args: argparse.Namespace) -> int:
    conn, gateway = _connect(args)
    try:
        vin = None
        for candidate in (0x63, ZGW_ADDR, 0x60, 0x12):
            vin = read_did(conn, candidate, 0xF190, args.timeout)
            if vin:
                break
        if vin:
            print(f"VIN: {_ascii(vin)}")

        addresses = args.addresses
        if not addresses:
            print("No addresses given; scanning ...")
            addresses = scan_addresses(conn, args.scan_timeout, progress=False)
            addresses = [a for a in addresses if a not in (ZGW_ADDR,)]
        if not addresses:
            print("No responding modules.")
            return 1

        all_dtcs: dict[str, list] = {}
        print()
        for address in addresses:
            label = KNOWN_ADDRESSES.get(address, "")
            result = read_dtcs(conn, address, args.timeout)
            # Return the module to its default session so it doesn't sit in
            # extended diagnostic mode (which can leave cluster warnings).
            try:
                conn.request(address, b"\x10\x01", args.timeout)
            except HsfzError:
                pass
            print(f"0x{address:02X} {label}")
            if result is None:
                print("   no response to 19 02")
                continue
            if result.get("error"):
                print(f"   unexpected reply: {result['error']}")
                continue
            dtcs = result.get("dtcs", [])
            if not dtcs:
                print("   no DTCs")
            for dtc in dtcs:
                bits = ", ".join(dtc["status_bits"]) or "no status bits"
                print(f"   {dtc['code']}  status {dtc['status']}  {bits}")
            all_dtcs[f"0x{address:02X}"] = dtcs
    finally:
        conn.close()

    path = write_capture(conn, args.capture or default_capture_path("dtc"),
                         {"command": "dtc", "vin": _ascii(vin) if vin else None,
                          "dtcs": all_dtcs})
    print(f"\ncapture: {path}")
    print("Do not clear codes. Send this file for interpretation.")
    return 0


def cmd_ident(args: argparse.Namespace) -> int:
    conn, gateway = _connect(args)
    try:
        addresses = args.addresses or [0x63, 0x60, 0x12, 0x18, 0x40]
        for address in addresses:
            info = read_ident(conn, address, args.timeout)
            print(f"\n0x{address:02X} {KNOWN_ADDRESSES.get(address, '')}")
            if not info:
                print("   no identification DIDs")
            for name, value in info.items():
                print(f"   {name:<20} {value}")
    finally:
        conn.close()
    path = write_capture(conn, args.capture or default_capture_path("ident"),
                         {"command": "ident"})
    print(f"\ncapture: {path}")
    return 0


def cmd_did(args: argparse.Namespace) -> int:
    conn, gateway = _connect(args)
    try:
        addresses = args.addresses or [0x12]
        dids = [_parse_address(d) for d in args.did.split(",") if d.strip()]
        for address in addresses:
            print(f"\n0x{address:02X} {KNOWN_ADDRESSES.get(address, '')}")
            for did in dids:
                raw = read_did(conn, address, did, args.timeout)
                if raw is None:
                    print(f"   DID {did:04X}: no response")
                else:
                    print(f"   DID {did:04X}: {_hex(raw)}   |{_ascii(raw)}|")
    finally:
        conn.close()
    path = write_capture(conn, args.capture or default_capture_path("did"),
                         {"command": "did"})
    print(f"\ncapture: {path}")
    return 0


def cmd_clear(args: argparse.Namespace) -> int:
    if not args.yes_i_have_saved_codes:
        print("REFUSED: clearing codes destroys evidence and freeze-frame data.")
        print("Run `dtc`, save the capture, and interpret it first.")
        print("If you are sure, re-run with --yes-i-have-saved-codes.")
        return 2
    conn, gateway = _connect(args)
    try:
        addresses = args.addresses or [0x12]
        for address in addresses:
            conn.request(address, b"\x10\x03", args.timeout)
            resp = conn.request(address, b"\x14\xff\xff\xff", args.timeout)
            print(f"0x{address:02X}: {'cleared' if resp and resp[0] == 0x54 else _hex(resp)}")
    finally:
        conn.close()
    path = write_capture(conn, args.capture or default_capture_path("clear"),
                         {"command": "clear"})
    print(f"capture: {path}")
    return 0


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--gateway", help="vehicle gateway IP (default: auto-discover)")
    common.add_argument("--interface", help="Ethernet interface to bind discovery to")
    common.add_argument("--timeout", type=float, default=0.6,
                        help="per-UDS-request timeout in seconds (default 0.6)")
    common.add_argument("--connect-timeout", type=float, default=5.0)
    common.add_argument("--capture", help="output JSON capture path")
    common.add_argument("--verbose", action="store_true", help="print every UDS exchange")

    parser = argparse.ArgumentParser(
        description="Read-only BMW F-series diagnostics over ENET (HSFZ/UDS).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("discover", parents=[common], help="find the vehicle gateway")
    p.set_defaults(func=cmd_discover)

    p = sub.add_parser("scan", parents=[common], help="scan diagnostic addresses 0x00-0xFF")
    p.add_argument("--scan-timeout", type=float, default=0.12,
                   help="per-address probe timeout (default 0.12)")
    p.set_defaults(func=cmd_scan)

    p = sub.add_parser("dtc", parents=[common], help="read fault codes (read-only)")
    p.add_argument("--addresses", type=_parse_address, nargs="+",
                   help="module addresses, e.g. 0x12 0x18 (default: scan)")
    p.add_argument("--scan-timeout", type=float, default=0.12)
    p.set_defaults(func=cmd_dtc)

    p = sub.add_parser("ident", parents=[common], help="read identification DIDs")
    p.add_argument("--address", dest="address", type=_parse_address,
                   help="single module address (default: common set)")
    p.set_defaults(func=cmd_ident)

    p = sub.add_parser("did", parents=[common], help="read arbitrary DIDs")
    p.add_argument("--address", dest="address", type=_parse_address,
                   help="single module address")
    p.add_argument("--did", required=True, help="comma-separated hex DIDs, e.g. F190,F187")
    p.set_defaults(func=cmd_did)

    p = sub.add_parser("clear", parents=[common], help="clear fault codes (gated)")
    p.add_argument("--addresses", type=_parse_address, nargs="+")
    p.add_argument("--yes-i-have-saved-codes", action="store_true")
    p.set_defaults(func=cmd_clear)
    return parser


def _normalize_addresses(args: argparse.Namespace) -> None:
    # `ident`/`did` expose --address; fold it into args.addresses when present.
    if getattr(args, "address", None) is not None:
        args.addresses = [args.address]


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    _normalize_addresses(args)
    try:
        return int(args.func(args))
    except HsfzError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\ninterrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
