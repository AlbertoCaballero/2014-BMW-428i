#!/usr/bin/env python3
"""Generate bmw-428i-topology.html from the live scan data.

Self-contained: inline CSS, JS and SVG. No network access required.
Run: python3 tools/make_topology.py
"""

from __future__ import annotations

import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "bmw-428i-topology.html")

# ---------------------------------------------------------------------------
# Data (from captures/20261202-live-dtc.json + Scan Reports/*.pdf)
# ---------------------------------------------------------------------------

MODULES = [
    # addr, name, bus, stored, active, status, note, sub
    ("0x10", "ZGW", "Gateway", "35", ["801C20"], "warn",
     "central gateway; fault memory full", "gateway · HSFZ 6801"),
    ("0x63", "0x63 alias", "Gateway", "0", [], "unknown",
     "gateway-adjacent; no DTCs", "no DTCs"),
    ("0x12", "DME", "PT-CAN", "2", ["CDA524", "138102"], "fault",
     "engine electronics; EKP status + exhaust flap", "CDA524 + 138102"),
    ("0x17", "EKP", "PT-CAN", "—", [], "offline",
     "fuel-pump control; feed lost upstream", "NO RESPONSE · feed lost"),
    ("0x18", "EGS", "PT-CAN", "58", [], "ok",
     "transmission", "58 stored · 0 active"),
    ("0x29", "DSC/ABS", "FlexRay", "0", [], "ok",
     "likely DSC; 0 DTCs", "likely DSC · 0 DTCs"),
    ("0x30", "EPS", "FlexRay", "50", [], "ok",
     "electric power steering", "50 stored · 0 active"),
    ("0x40", "CAS", "K-CAN2", "188", ["D90D0A", "D90D0D"], "warn",
     "mirror LIN slaves active", "mirror LIN active"),
    ("0x60", "KOMBI", "K-CAN2", "128", [], "ok",
     "instrument cluster", "128 stored · 0 active"),
    ("0x72", "FEM/BDC?", "K-CAN2", "287", [], "unknown",
     "unconfirmed; 0301xx codes", "287 stored · 0 active"),
    ("0x78", "IHKA", "K-CAN2", "8", [], "ok",
     "climate control", "8 stored · 0 active"),
    ("0x6D", "SMFA", "K-CAN2", "142", ["802A08"], "warn",
     "driver seat module", "802A08 active"),
    ("0x6E", "SMBF", "K-CAN2", "152", [], "ok",
     "passenger seat module", "152 stored · 0 active"),
    ("0x56", "FZD", "K-CAN2", "56", [], "ok",
     "roof function centre", "56 stored · 0 active"),
    ("0x67", "CON", "K-CAN2", "20", [], "ok",
     "iDrive controller", "20 stored · 0 active"),
    ("0x35", "TBX", "K-CAN2", "7", [], "ok",
     "touchbox", "7 stored · 0 active"),
    ("0x3F", "ASD", "K-CAN2", "12", [], "ok",
     "active sound design", "12 stored · 0 active"),
    ("0x01", "ACSM", "K-CAN2", "22", [], "ok",
     "crash safety / airbag", "22 stored · 0 active"),
    ("0x5E", "PDC?", "K-CAN2", "21", [], "unknown",
     "unconfirmed; 8026xx codes", "21 stored · 0 active"),
    ("0x86", "KOMBI alias", "K-CAN2", "128", [], "unknown",
     "mirrors 0x60 code set", "mirrors 0x60"),
]

POS = {
    "0x12": (260, 125, 150, 58),
    "0x18": (450, 125, 150, 58),
    "0x17": (640, 125, 170, 58),
    "0x29": (260, 345, 150, 58),
    "0x30": (450, 345, 150, 58),
    "0x40": (200, 560, 155, 58),
    "0x60": (370, 560, 155, 58),
    "0x72": (540, 560, 155, 58),
    "0x78": (710, 560, 155, 58),
    "0x6D": (880, 560, 155, 58),
    "0x6E": (1050, 560, 155, 58),
    "0x56": (1220, 560, 155, 58),
    "0x67": (370, 690, 155, 58),
    "0x35": (540, 690, 155, 58),
    "0x3F": (710, 690, 155, 58),
    "0x01": (880, 690, 155, 58),
    "0x5E": (1050, 690, 155, 58),
    "0x86": (1220, 690, 155, 58),
}

LANE_Y = {"PT-CAN": 210, "FlexRay": 430, "K-CAN2": 650, "LIN": 860}
LANE_LABEL = {
    "PT-CAN": "PT-CAN",
    "FlexRay": "FLEXRAY",
    "K-CAN2": "K-CAN2",
    "LIN": "LIN",
}
BUS_ORDER = {"Gateway": 0, "PT-CAN": 1, "FlexRay": 2, "K-CAN2": 3}
STATUS_LABEL = {
    "fault": "ROOT CAUSE",
    "offline": "NO RESPONSE",
    "warn": "active",
    "ok": "responding",
    "unknown": "unidentified",
}

# ---------------------------------------------------------------------------
# SVG helpers
# ---------------------------------------------------------------------------

def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def chip(addr: str, name: str, sub: str, x: int, y: int, w: int, h: int,
         status: str) -> str:
    addr_text = (f'<text x="{x + 13}" y="{y + 18}" class="addr">{esc(addr)}</text>'
                 if addr else "")
    return (
        f'<g class="mod status-{status}" data-addr="{esc(addr)}">'
        f'<title>{esc(name)} ({esc(addr)}) — {esc(sub)}</title>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" class="box"/>'
        f'{addr_text}'
        f'<text x="{x + 13}" y="{y + 37}" class="name">{esc(name)}</text>'
        f'<text x="{x + 13}" y="{y + 52}" class="sub">{esc(sub)}</text>'
        f'</g>'
    )


def build_svg() -> str:
    w, h = 1500, 930
    out: list[str] = [
        f'<svg viewBox="0 0 {w} {h}" class="topology" role="img" '
        f'aria-label="BMW F32 diagnostic network topology">',
        "<defs>"
        '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M 0 0 L 10 5 L 0 10 z" class="arrowhead"/></marker>'
        '<marker id="arrowRed" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M 0 0 L 10 5 L 0 10 z" class="arrowhead red"/></marker>'
        "</defs>",
    ]

    # Laptop -> ZGW (ENET)
    out.append(chip("", "Laptop", "ENET 100BASE-TX", 40, 30, 170, 64, "ok"))
    out.append('<path d="M210 62 L 292 62" class="link" marker-end="url(#arrow)"/>')
    out.append('<text x="222" y="52" class="tiny">ENET</text>')

    # Gateway
    out.append(chip("0x10", "ZGW gateway", "gateway · HSFZ 6801", 300, 30, 220, 64, "warn"))

    # Backbone
    out.append('<path d="M410 94 L410 112 L180 112 L180 860" class="trunk"/>')

    # Lanes
    for bus, y in LANE_Y.items():
        out.append(f'<line x1="180" y1="{y}" x2="1460" y2="{y}" class="bus"/>')
        out.append(f'<text x="195" y="{y - 12}" class="lane-label">{esc(LANE_LABEL[bus])}</text>')

    # Stubs
    for addr, name, bus, stored, active, status, note, sub in MODULES:
        if addr not in POS or bus not in LANE_Y:
            continue
        x, y, bw, bh = POS[addr]
        lane = LANE_Y[bus]
        edge = y + bh if (y + bh) < lane else y
        out.append(f'<line x1="{x + bw / 2}" y1="{edge}" x2="{x + bw / 2}" '
                   f'y2="{lane}" class="stub"/>')

    # Modules
    for addr, name, bus, stored, active, status, note, sub in MODULES:
        if addr not in POS:
            continue
        x, y, bw, bh = POS[addr]
        out.append(chip(addr, name, sub, x, y, bw, bh, status))

    # Fuel chain
    out.append(chip("", "LPFP", "in-tank pump · not driven", 640, 250, 170, 58, "warn"))
    out.append(chip("", "HPFP", "rail pressure low", 880, 250, 170, 58, "warn"))
    out.append('<path d="M725 183 L725 242" class="fault-link" marker-end="url(#arrowRed)"/>')
    out.append('<path d="M810 279 L872 279" class="fault-link" marker-end="url(#arrowRed)"/>')
    out.append('<text x="900" y="340" class="tiny red">low pressure → rough / no-start</text>')

    # DME -> EKP relationship
    out.append('<path d="M410 125 C480 80 570 80 640 125" '
               'class="fault-link" marker-end="url(#arrowRed)"/>')
    out.append('<text x="535" y="108" class="tiny red">0x335 missing → CDA524</text>')

    # CAS -> LIN sub-bus
    out.append('<path d="M277.5 618 L277.5 860 L370 860" class="dash"/>')

    # LIN slaves
    out.append(chip("", "Mirror L", "LIN slave · active", 370, 785, 180, 58, "warn"))
    out.append(chip("", "Mirror R", "LIN slave · active", 570, 785, 180, 58, "warn"))
    out.append(chip("", "Rain/light", "LIN · historical", 770, 785, 180, 58, "unknown"))
    out.append(chip("", "Belt extender", "LIN · historical", 970, 785, 180, 58, "unknown"))

    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------------------
# Table
# ---------------------------------------------------------------------------

def build_table() -> str:
    rows = sorted(MODULES, key=lambda m: (BUS_ORDER.get(m[2], 9), m[0]))
    out: list[str] = []
    for addr, name, bus, stored, active, status, note, sub in rows:
        active_html = "".join(
            f'<span class="pill {status}">{esc(c)}</span>' for c in active
        ) or '<span class="muted">—</span>'
        name_html = esc(name)
        if status == "unknown":
            name_html += ' <span class="q">?</span>'
        out.append(
            f'<tr class="status-{status}" data-addr="{esc(addr)}">'
            f'<td><code>{esc(addr)}</code></td>'
            f'<td>{name_html}</td>'
            f'<td>{esc(bus)}</td>'
            f'<td class="num">{esc(stored)}</td>'
            f'<td>{active_html}</td>'
            f'<td><span class="pill {status}">{esc(STATUS_LABEL[status])}</span></td>'
            f'<td class="note">{esc(note)}</td>'
            "</tr>"
        )
    return "".join(out)


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2014 BMW 428i — diagnostic topology</title>
<style>
:root{
  --bg:#080d16; --panel:#0f1726; --panel2:#141e30; --panel3:#18243a;
  --border:#23324b; --text:#e8eef9; --muted:#8ea3c0; --faint:#61748f;
  --accent:#4da3ff; --ok:#34d399; --warn:#f5a623; --bad:#ff4d5e; --unknown:#7d8ca3;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; color:var(--text);
  background:
    radial-gradient(1200px 650px at 8% -12%, #12263f 0%, transparent 60%),
    radial-gradient(900px 520px at 100% 0%, #1b1330 0%, transparent 55%),
    var(--bg);
  font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Inter, sans-serif;
  line-height:1.5;
}
.wrap{max-width:1560px; margin:0 auto; padding:28px 28px 60px}
.hero{display:flex; justify-content:space-between; gap:24px; align-items:flex-end;
  padding-bottom:22px; border-bottom:1px solid var(--border); flex-wrap:wrap}
.eyebrow{margin:0 0 6px; color:var(--accent); font-size:11px; font-weight:700;
  letter-spacing:.20em; text-transform:uppercase}
h1{margin:0; font-size:clamp(28px,3.6vw,46px); line-height:1.08; letter-spacing:-.025em}
h1 span{color:var(--muted); font-weight:500}
.sub{margin:8px 0 0; color:var(--muted); font-size:14px}
.badges{display:flex; gap:8px; flex-wrap:wrap}
.badge{display:inline-flex; align-items:center; gap:6px; padding:6px 11px;
  border:1px solid var(--border); border-radius:999px; font-size:10.5px;
  letter-spacing:.10em; text-transform:uppercase; font-weight:700; color:var(--muted)}
.badge.bad{color:var(--bad); border-color:#5a2430; background:#1e1016}
.badge.warn{color:var(--warn); border-color:#5a4520; background:#1d1710}
.badge.ok{color:var(--ok); border-color:#1f4f3c; background:#0f1d18}

.cards{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:14px; margin:24px 0}
.card{background:linear-gradient(180deg,var(--panel2),var(--panel)); border:1px solid var(--border);
  border-radius:14px; padding:16px 17px; position:relative; overflow:hidden}
.card::before{content:""; position:absolute; inset:0 auto 0 0; width:4px; background:var(--accent)}
.card.bad::before{background:var(--bad)} .card.warn::before{background:var(--warn)}
.card.ok::before{background:var(--ok)}
.card .k{font-size:10px; letter-spacing:.14em; text-transform:uppercase; color:var(--faint); font-weight:700}
.card .v{font-size:19px; font-weight:750; margin-top:5px; letter-spacing:-.01em}
.card .d{font-size:12.5px; color:var(--muted); margin-top:4px}
.card.bad .v{color:var(--bad)} .card.warn .v{color:var(--warn)}

.panel{background:var(--panel); border:1px solid var(--border); border-radius:16px;
  padding:18px 18px 20px; margin-bottom:22px}
.panel-head{display:flex; justify-content:space-between; align-items:center; gap:14px;
  flex-wrap:wrap; margin-bottom:12px}
h2{margin:0; font-size:17px; letter-spacing:-.01em}
h2 .n{color:var(--faint); font-weight:500; font-size:13px; margin-left:8px}
.filters{display:flex; gap:8px}
.filters button{background:#0d1524; border:1px solid var(--border); color:var(--muted);
  padding:7px 12px; border-radius:8px; font-size:12px; cursor:pointer}
.filters button:hover{border-color:#3d5377; color:var(--text)}
.filters button.active{background:#16263f; border-color:#3d6da8; color:#cfe4ff}

.legend{display:flex; gap:16px; flex-wrap:wrap; color:var(--muted); font-size:12px;
  margin:2px 0 12px}
.lg{display:inline-flex; align-items:center; gap:7px}
.dot{width:9px; height:9px; border-radius:50%; display:inline-block}
.dot.ok{background:var(--ok)} .dot.warn{background:var(--warn)}
.dot.bad{background:var(--bad)} .dot.unknown{background:var(--unknown)}
.bus-key{color:var(--faint); font-size:11.5px; margin:-4px 0 10px}
.bus-key b{color:var(--muted); font-weight:700}

.svg-wrap{overflow-x:auto; background:
  radial-gradient(900px 500px at 20% 0%, #0e1b2e 0%, transparent 65%), #0a111d;
  border:1px solid #182338; border-radius:12px; padding:8px}
svg.topology{display:block; width:100%; min-width:1180px; height:auto}
.bus{stroke:#2b3b56; stroke-width:2}
.trunk{stroke:#3c5172; stroke-width:3; fill:none}
.stub{stroke:#2b3b56; stroke-width:1.5}
.link{stroke:#4f6a90; stroke-width:2; fill:none}
.dash{stroke:#3d5377; stroke-width:1.6; fill:none; stroke-dasharray:6 5}
.fault-link{stroke:var(--bad); stroke-width:2.2; fill:none; stroke-dasharray:7 5}
.arrowhead{fill:#5d7aa3} .arrowhead.red{fill:var(--bad)}
.lane-label{fill:var(--muted); font-size:11px; font-weight:700; letter-spacing:.12em;
  text-transform:uppercase; paint-order:stroke; stroke:#0a111d; stroke-width:4px;
  stroke-linejoin:round}
.tiny{fill:var(--muted); font-size:10.5px}
.tiny.red{fill:var(--bad); paint-order:stroke; stroke:#0a111d; stroke-width:4px;
  stroke-linejoin:round}
.mod .box{fill:var(--panel2); stroke:#2c3d58; stroke-width:1.6}
.mod.status-ok .box{stroke:#2f9e6f}
.mod.status-warn .box{stroke:var(--warn)}
.mod.status-fault .box{stroke:var(--bad); stroke-width:2.2; fill:#27131a}
.mod.status-offline .box{stroke:var(--bad); stroke-width:2.4; fill:#2a1218; stroke-dasharray:7 5;
  animation:pulse 1.9s ease-in-out infinite}
.mod.status-unknown .box{stroke:var(--unknown); stroke-dasharray:5 4; fill:#121a28}
.mod.status-fault .box, .mod.status-offline .box{filter:drop-shadow(0 0 7px #ff4d5e40)}
.mod:hover .box{stroke:#7fb8ff}
.mod.selected .box{stroke:var(--accent); stroke-width:3.2}
@keyframes pulse{0%,100%{opacity:.82} 50%{opacity:1}}
.addr{fill:var(--muted); font-size:10.5px; font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
  letter-spacing:.04em}
.name{fill:var(--text); font-size:13.5px; font-weight:700}
.sub{fill:#9fb2cc; font-size:9.5px}

body[data-filter="faults"] .mod.status-ok,
body[data-filter="faults"] .mod.status-unknown{opacity:.13}
body[data-filter="faults"] tbody tr.status-ok,
body[data-filter="faults"] tbody tr.status-unknown{display:none}

.table-wrap{overflow-x:auto}
table{width:100%; border-collapse:collapse; font-size:13px}
th{color:var(--faint); font-size:10.5px; letter-spacing:.11em; text-transform:uppercase;
  text-align:left; padding:9px 12px; border-bottom:1px solid var(--border); font-weight:700}
td{padding:9px 12px; border-bottom:1px solid #1a2539; vertical-align:middle}
tbody tr{cursor:pointer}
tbody tr:hover{background:#111a2b}
tbody tr:last-child td{border-bottom:0}
td.num{font-variant-numeric:tabular-nums; color:var(--muted)}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace; color:#8ec5ff; font-size:12px}
.note{color:var(--muted); font-size:12px}
.q{color:var(--warn)}
.muted{color:var(--faint)}
.pill{display:inline-block; padding:3px 8px; border-radius:999px; font-size:10.5px;
  font-weight:700; letter-spacing:.05em; border:1px solid var(--border); color:var(--muted);
  background:#0d1524; margin:1px 3px 1px 0}
.pill.ok{color:var(--ok); border-color:#1f4f3c}
.pill.warn{color:var(--warn); border-color:#5a4520}
.pill.fault,.pill.offline{color:var(--bad); border-color:#5a2430; background:#1e1016}
.pill.unknown{color:var(--unknown)}

.chain{display:flex; align-items:center; gap:10px; flex-wrap:wrap}
.node{background:var(--panel2); border:1px solid var(--border); border-radius:10px;
  padding:11px 14px; min-width:150px; text-align:center}
.node b{display:block; font-size:13.5px}
.node span{display:block; font-size:11px; color:var(--muted); margin-top:3px}
.node.bad{border-color:#5a2430; background:#1e1016}
.node.warn{border-color:#5a4520; background:#1d1710}
.chain .arr{color:var(--faint); font-size:18px}

.timeline{border-left:2px solid #24324a; margin-left:8px; padding-left:22px}
.t{position:relative; padding:0 0 18px}
.t:last-child{padding-bottom:0}
.t::before{content:""; position:absolute; left:-28px; top:5px; width:10px; height:10px;
  border-radius:50%; background:var(--accent); box-shadow:0 0 0 4px #0f1726}
.t.bad::before{background:var(--bad)} .t.warn::before{background:var(--warn)}
.t.ok::before{background:var(--ok)}
.t .when{font-size:11px; letter-spacing:.08em; color:var(--faint); text-transform:uppercase;
  font-weight:700}
.t .what{margin-top:3px; font-size:13.5px}
.t .what small{color:var(--muted); display:block; margin-top:2px}

.checks{list-style:none; margin:0; padding:0; counter-reset:step}
.checks li{position:relative; padding:10px 0 10px 38px; border-bottom:1px solid #1a2539;
  counter-increment:step; font-size:13.5px}
.checks li:last-child{border-bottom:0}
.checks li::before{content:counter(step); position:absolute; left:0; top:9px; width:24px;
  height:24px; border-radius:7px; background:#13213a; border:1px solid #2b4164;
  color:#8ec5ff; font-size:11px; font-weight:800; display:grid; place-items:center}
.checks b{color:#fff}
.checks span{color:var(--muted); display:block; font-size:12.5px; margin-top:2px}

.split{display:grid; grid-template-columns:1.15fr .85fr; gap:22px}
@media (max-width:1050px){
  .cards{grid-template-columns:repeat(2,minmax(0,1fr))}
  .split{grid-template-columns:1fr}
}
@media (max-width:620px){
  .wrap{padding:18px 14px 40px}
  .cards{grid-template-columns:1fr}
  .hero{align-items:flex-start}
}
footer{margin-top:34px; padding-top:18px; border-top:1px solid var(--border);
  color:var(--faint); font-size:12px}
footer b{color:var(--muted)}
</style>
</head>
<body data-filter="all">
<div class="wrap">

  <header class="hero">
    <div>
      <p class="eyebrow">Diagnostic topology · read-only scan</p>
      <h1>2014 BMW 428i <span>F32 · N20 · ZF 8HP</span></h1>
      <p class="sub">VIN <b>WBA3N3109EF709302</b> · ~154,000 km · compiled 2026-12-02</p>
    </div>
    <div class="badges">
      <span class="badge bad">Fuse box contact</span>
      <span class="badge bad">EKP offline — symptom</span>
      <span class="badge bad">CDA524 active</span>
      <span class="badge ok">19 modules scanned</span>
      <span class="badge warn">14.5 V running</span>
    </div>
  </header>

  <section class="cards">
    <div class="card bad">
      <div class="k">Root cause — reproduced</div>
      <div class="v">Rear fuse carrier</div>
      <div class="d">Loose sockets at 151/152/153. New fuses → immediate start; wiggling the box killed it.</div>
    </div>
    <div class="card bad">
      <div class="k">DME faults</div>
      <div class="v">CDA524 + 138102</div>
      <div class="d">EKP status missing; exhaust-flap output shorted to ground (separate circuit).</div>
    </div>
    <div class="card warn">
      <div class="k">Consequence</div>
      <div class="v">EKP offline → no start</div>
      <div class="d">Intermittent feed → 0x17 silent → low rail pressure → rough / no-start.</div>
    </div>
    <div class="card ok">
      <div class="k">Not the cause</div>
      <div class="v">14.5 V running</div>
      <div class="d">Battery and charging are fine when the contact is good. The 9.3 V was the loose contact.</div>
    </div>
  </section>

  <section class="panel">
    <div class="panel-head">
      <h2>Network topology <span class="n">addresses from the live HSFZ scan</span></h2>
      <div class="filters">
        <button data-filter="all" class="active">All modules</button>
        <button data-filter="faults">Faults only</button>
      </div>
    </div>
    <div class="legend">
      <span class="lg"><i class="dot bad"></i> active / no response</span>
      <span class="lg"><i class="dot warn"></i> active, unrelated</span>
      <span class="lg"><i class="dot ok"></i> responding, 0 active</span>
      <span class="lg"><i class="dot unknown"></i> unidentified / alias</span>
      <span class="lg">click a table row to highlight it</span>
    </div>
    <div class="bus-key">
      Bus key: <b>PT-CAN / PT-CAN2</b> powertrain · <b>FlexRay</b> chassis ·
      <b>K-CAN2</b> body · <b>LIN</b> body sub-bus
    </div>
    <div class="svg-wrap">
      {{SVG}}
    </div>
  </section>

  <section class="panel">
    <div class="panel-head">
      <h2>Fault chain <span class="n">why the car cranks but does not start</span></h2>
    </div>
    <div class="chain">
      <div class="node bad"><b>Rear fuse carrier</b><span>151/152/153 loose</span></div>
      <div class="arr">→</div>
      <div class="node bad"><b>Feed interrupt</b><span>EKP / DME power</span></div>
      <div class="arr">→</div>
      <div class="node bad"><b>EKP 0x17</b><span>drops offline</span></div>
      <div class="arr">→</div>
      <div class="node warn"><b>CDA524</b><span>no 0x335 status</span></div>
      <div class="arr">→</div>
      <div class="node bad"><b>No start</b><span>fuel pump not driven</span></div>
    </div>
    <p class="small" style="margin-top:12px">
      Separate from the no-start: <b>138102 exhaust flap activation — short circuit to ground</b>.
      Inspect the rear flap actuator/wiring after the car runs.
    </p>
  </section>

  <div class="split">
    <section class="panel">
      <div class="panel-head">
        <h2>Module map <span class="n">19 responders + EKP offline</span></h2>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Addr</th><th>Module</th><th>Bus</th><th>Stored</th>
              <th>Active</th><th>Status</th><th>Notes</th>
            </tr>
          </thead>
          <tbody>
            {{TABLE}}
          </tbody>
        </table>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2>Timeline</h2>
      </div>
      <div class="timeline">
        <div class="t warn">
          <div class="when">2026-12-01 · 18:27</div>
          <div class="what">Low-voltage scan<small>68 codes / 16 systems; mostly undervoltage, plus CDA524, 110001, 11A002.</small></div>
        </div>
        <div class="t">
          <div class="when">2026-12-01 · 18:41</div>
          <div class="what">Codes cleared, rescanned<small>63 of 68 gone; CDA524 persists. Four unrelated body codes remain.</small></div>
        </div>
        <div class="t">
          <div class="when">2026-12-01 · 18:45</div>
          <div class="what">Ran rough, rescanned<small>Same five codes; CDA524 still current.</small></div>
        </div>
        <div class="t warn">
          <div class="when">2026-12-01 · 18:51</div>
          <div class="what">Battery check<small>12.587 → 12.6 V; rough again immediately, then no start.</small></div>
        </div>
        <div class="t ok">
          <div class="when">2026-12-02 · 15:20</div>
          <div class="what">Live ENET scan<small>19 modules; CDA524 active 0x2F; EKP 0x17 absent.</small></div>
        </div>
        <div class="t">
          <div class="when">2026-12-02 · 15:30</div>
          <div class="what">“Braking and Stability” on dash<small>Transient during module sessions; no active DSC/ICM codes.</small></div>
        </div>
        <div class="t bad">
          <div class="when">2026-12-02 · fuse check</div>
          <div class="what">151/152/153 replaced<small>Engine started immediately; 14.5 V. Wiggling the box killed it; sockets fit loosely.</small></div>
        </div>
        <div class="t bad">
          <div class="when">2026-12-02 · 20:16</div>
          <div class="what">Deep scan via other tool<small>DME alive; CDA524 + 138102 exhaust flap short to ground; 15/19 systems normal.</small></div>
        </div>
      </div>
    </section>
  </div>

  <section class="panel">
    <div class="panel-head">
      <h2>Next checks <span class="n">cheap → expensive</span></h2>
    </div>
    <ol class="checks">
      <li><b>Replace the rear fuse carrier</b><span>Loose sockets at 151/152/153. New fuses are a temporary fix; a spread terminal will loosen again.</span></li>
      <li><b>Inspect for heat, water and loose terminals</b><span>Brown/melted plastic, corrosion, damaged back-side connectors or a loose main feed.</span></li>
      <li><b>Check the main feed and ground</b><span>With ignition off, wiggle the main connector and look for voltage changes. Do not wiggle fuses with the engine running.</span></li>
      <li><b>Re-scan after repair</b><span>EKP 0x17 should answer; CDA524 should go historical. Save the scan before clearing.</span></li>
      <li><b>Verify under load</b><span>14.5 V at 151/165 running, with no drop when the box or harness is flexed.</span></li>
      <li><b>Only then suspect the EKP</b><span>If 0x17 is still silent on a known-good supply, measure EKP power/ground and pump current.</span></li>
    </ol>
  </section>

  <footer>
    <p><b>Sources:</b> live HSFZ capture <code>captures/20261202-live-dtc.json</code>,
    BD300 reports in <code>Scan Reports/</code>, and <code>bmw-428i-diagnosis-notes.md</code>.
    <b>Read-only:</b> no coding, clearing or actuator tests were performed.</p>
    <p>Bus grouping is a diagnostic simplification, not a wiring diagram. Module names are
    inferred from DTC prefixes and the BD300 report; entries marked <span class="q">?</span>
    or “alias” are unconfirmed. The car’s link-local IP can change between sessions — use the
    reader’s <code>discover</code> command.</p>
  </footer>

</div>
<script>
const buttons = document.querySelectorAll('[data-filter]');
buttons.forEach(btn => btn.addEventListener('click', () => {
  buttons.forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.body.dataset.filter = btn.dataset.filter;
}));
document.querySelectorAll('tr[data-addr]').forEach(row => {
  row.addEventListener('click', () => {
    document.querySelectorAll('.mod.selected').forEach(el => el.classList.remove('selected'));
    const target = document.querySelector('.mod[data-addr="' + row.dataset.addr + '"]');
    if (target) target.classList.add('selected');
  });
});
</script>
</body>
</html>
"""


def main() -> None:
    svg = build_svg()
    table = build_table()
    html_doc = TEMPLATE.replace("{{SVG}}", svg).replace("{{TABLE}}", table)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html_doc)
    print(f"wrote {OUT} ({len(html_doc):,} bytes)")


if __name__ == "__main__":
    main()
