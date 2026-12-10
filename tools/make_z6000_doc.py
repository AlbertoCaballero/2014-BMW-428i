#!/usr/bin/env python3
"""Generate docs/Z6000-ground-point.html with the locator photo embedded."""

from __future__ import annotations

import base64
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, "docs", "z6000-ground-point.png")
OUT = os.path.join(ROOT, "docs", "Z6000-ground-point.html")

with open(IMG, "rb") as fh:
    img_b64 = base64.b64encode(fh.read()).decode("ascii")

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Z6000*4B — engine ground point</title>
<style>
:root{
  --bg:#080d16; --panel:#0f1726; --panel2:#141e30; --border:#23324b;
  --text:#e8eef9; --muted:#8ea3c0; --faint:#61748f;
  --accent:#4da3ff; --ok:#34d399; --warn:#f5a623; --bad:#ff4d5e;
}
*{box-sizing:border-box}
body{
  margin:0; color:var(--text); line-height:1.55;
  background:
    radial-gradient(1100px 600px at 8% -10%, #12263f 0%, transparent 60%),
    radial-gradient(800px 500px at 100% 0%, #1b1330 0%, transparent 55%),
    var(--bg);
  font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Inter, sans-serif;
}
.wrap{max-width:1100px; margin:0 auto; padding:32px 28px 64px}
.eyebrow{margin:0 0 6px; color:var(--accent); font-size:11px; font-weight:700;
  letter-spacing:.20em; text-transform:uppercase}
h1{margin:0; font-size:clamp(30px,4vw,48px); letter-spacing:-.03em; line-height:1.05}
h1 span{color:var(--muted); font-weight:500}
.sub{margin:10px 0 0; color:var(--muted); font-size:14px}
.warn{margin:24px 0; padding:15px 17px; border:1px solid #5a2430; background:#1e1016;
  border-radius:12px; color:#ffd7db; font-size:13.5px}
.warn b{color:var(--bad)}
.facts{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin:24px 0}
.fact{background:linear-gradient(180deg,var(--panel2),var(--panel)); border:1px solid var(--border);
  border-radius:13px; padding:14px 15px}
.fact .k{font-size:10px; letter-spacing:.13em; text-transform:uppercase; color:var(--faint);
  font-weight:700}
.fact .v{font-size:17px; font-weight:750; margin-top:4px}
.fact .d{font-size:12px; color:var(--muted); margin-top:3px}
.photo{background:var(--panel); border:1px solid var(--border); border-radius:16px;
  padding:14px; margin:24px 0}
.photo img{width:100%; height:auto; display:block; border-radius:10px}
.cap{margin:10px 4px 0; color:var(--muted); font-size:12.5px}
.cap b{color:var(--text)}
.grid{display:grid; grid-template-columns:1fr 1fr; gap:20px; margin:22px 0}
.card{background:var(--panel); border:1px solid var(--border); border-radius:16px; padding:18px}
h2{margin:0 0 10px; font-size:17px; letter-spacing:-.01em}
ol,ul{margin:0; padding-left:22px}
li{margin:7px 0; font-size:13.5px}
li b{color:#fff}
.small{font-size:12.5px; color:var(--muted)}
table{width:100%; border-collapse:collapse; font-size:13.5px; margin-top:6px}
th{text-align:left; font-size:10.5px; letter-spacing:.10em; text-transform:uppercase;
  color:var(--faint); padding:8px 10px; border-bottom:1px solid var(--border)}
td{padding:9px 10px; border-bottom:1px solid #1a2539}
td:last-child{color:var(--ok); font-weight:650}
.note{background:#121a29; border-left:3px solid var(--accent); padding:11px 14px;
  border-radius:8px; color:var(--muted); font-size:12.5px; margin-top:12px}
footer{margin-top:28px; padding-top:16px; border-top:1px solid var(--border);
  color:var(--faint); font-size:12px}
footer a{color:#8ec5ff}
@media (max-width:800px){
  .facts{grid-template-columns:repeat(2,minmax(0,1fr))}
  .grid{grid-template-columns:1fr}
}
</style>
</head>
<body>
<div class="wrap">

  <p class="eyebrow">Ground point locator · N20</p>
  <h1>Z6000<span>*4B</span></h1>
  <p class="sub">2014 BMW 428i (F32) · M6 bolt · torque <b>8 Nm</b> · engine block next to the starter</p>

  <div class="warn">
    <b>Battery negative off first.</b> The starter B+ cable is live at all times.
    Let the engine cool, use jack stands, and do not overtighten the M6 bolt.
  </div>

  <div class="facts">
    <div class="fact"><div class="k">Fastener</div><div class="v">M6 bolt</div><div class="d">single ground bolt</div></div>
    <div class="fact"><div class="k">Torque</div><div class="v">8 Nm</div><div class="d">≈ 71 in-lb</div></div>
    <div class="fact"><div class="k">Location</div><div class="v">Next to starter</div><div class="d">left side, under intake</div></div>
    <div class="fact"><div class="k">Function</div><div class="v">DME ground</div><div class="d">loose = no start / stalls</div></div>
  </div>

  <div class="photo">
    <img src="data:image/png;base64,{{IMG}}" alt="BMW TSB photo of the Z6000*4B ground point next to the starter">
    <p class="cap"><b>BMW TSB photo</b> (SI B12 25 12 / SB-10051359). The white arrow
    points to the ground point on the engine block next to the starter.</p>
  </div>

  <div class="grid">
    <div class="card">
      <h2>How to find it</h2>
      <ol>
        <li><b>Battery negative off.</b> Cool engine; jack stands only.</li>
        <li>Remove the engine undertray. From below, look up at the starter/bellhousing
            with a bright light and a mirror.</li>
        <li>The starter is the large cylindrical motor under the intake manifold,
            left side of the engine at the bellhousing.</li>
        <li>On the block <b>immediately next to the starter</b>, find the single M6
            bolt with a heavy brown/black ground cable. That is Z6000*4B.</li>
        <li>From above, the factory route is engine cover + intake plenum removal.
            Bigger job, clearer view.</li>
      </ol>
      <div class="note">Do not confuse it with the engine-to-body braided strap,
      the battery negative cable, or the starter B+ cable (live at all times).</div>
    </div>

    <div class="card">
      <h2>Inspect and tighten</h2>
      <ol>
        <li>Disconnect the battery negative lead.</li>
        <li>Clean the bolt head, cable terminal and block surface with contact
            cleaner and a brass brush.</li>
        <li>Look for corrosion, arcing marks or melted insulation. Replace damaged
            parts — don't just tighten a corroded joint.</li>
        <li>Torque the M6 bolt to <b>8 Nm</b> with a 1/4" torque wrench.</li>
        <li>Reconnect the battery. Re-scan and <b>save the codes before clearing</b>.</li>
      </ol>
      <div class="note">If you cannot see it safely, stop. A shop with a lift can
      locate and torque it in minutes.</div>
    </div>
  </div>

  <div class="card">
    <h2>Verify the repair</h2>
    <table>
      <thead><tr><th>Test</th><th>Expected</th></tr></thead>
      <tbody>
        <tr><td>Voltage drop, engine block to battery negative (cranking)</td><td>&lt; 0.1–0.2 V</td></tr>
        <tr><td>Resistance, block to battery negative (leads zeroed)</td><td>&lt; 1 Ω</td></tr>
        <tr><td>DME <code>0x12</code> answers the ENET scan</td><td>yes</td></tr>
        <tr><td><code>CDA524</code> / no-start codes</td><td>historical or gone</td></tr>
      </tbody>
    </table>
    <div class="note">If the drop is high, the ground is still bad. If it is good
    and the DME is still offline, move to the DME/IVM feed and PT-CAN checks.</div>
  </div>

  <footer>
    <p><b>Sources:</b> BMW SI B12 25 12 / NHTSA
    <a href="https://static.nhtsa.gov/odi/tsbs/2012/SB-10051359-6131.pdf">SB-10051359</a>;
    NHTSA recall
    <a href="https://static.nhtsa.gov/odi/rcl/2016/RCRIT-16V919-3416.pdf">16V-919</a>
    (M6 bolt, 8 Nm). Photo from the TSB, used for personal repair reference.</p>
    <p>The TSB covers the F30 N20; the F32 uses the same N20 engine family.
    Verify the fastener and location on your engine before applying force.</p>
  </footer>

</div>
</body>
</html>
"""

html_doc = TEMPLATE.replace("{{IMG}}", img_b64)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(html_doc)
print(f"wrote {OUT} ({len(html_doc):,} bytes)")
