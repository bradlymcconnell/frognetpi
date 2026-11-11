#!/usr/bin/env python3
"""
Standalone local demo server for FrogNet-Pi.
Serves BOTH:
1. The modern Lily Pad Collage, Stats, Amphibian Atlas, Species Postcards, and Admin Menu at `/`
2. The Classic BirdNET-Pi Frog Console (with frog logos, Today's Detections, Overview, Spectrogram, Best Recordings, Tools) at `/index.php` and `/views.php`

Supports `?empty=1` or clicking the `1H` window pill to demonstrate the empty lily pad state when no frogs/toads have been heard in the window.
"""
import json
import mimetypes
import os
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"
ASSETS_DIR = ROOT / "assets"
HOMEPAGE_IMAGES = ROOT / "homepage" / "images"

# Realistic Florida Frog & Toad detections for the demo
DEMO_SPECIES = [
    {
        "sci": "Dryophytes cinereus",
        "com": "Green Treefrog",
        "slug": "dryophytes-cinereus",
        "n": 42,
        "allTime": 318,
        "conf": 0.96,
        "firstDate": "2026-04-12",
        "lastDate": "2026-11-10",
        "lastTime": "20:41:18",
        "hours": [4, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 7, 11, 9, 4, 2, 0],
    },
    {
        "sci": "Dryophytes gratiosus",
        "com": "Barking Treefrog",
        "slug": "dryophytes-gratiosus",
        "n": 27,
        "allTime": 184,
        "conf": 0.94,
        "firstDate": "2026-04-18",
        "lastDate": "2026-11-10",
        "lastTime": "20:38:05",
        "hours": [3, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 5, 8, 6, 2, 1, 0],
    },
    {
        "sci": "Lithobates catesbeianus",
        "com": "American Bullfrog",
        "slug": "lithobates-catesbeianus",
        "n": 19,
        "allTime": 146,
        "conf": 0.92,
        "firstDate": "2026-03-29",
        "lastDate": "2026-11-10",
        "lastTime": "20:29:44",
        "hours": [2, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 4, 4, 2, 1, 0],
    },
    {
        "sci": "Dryophytes squirellus",
        "com": "Squirrel Treefrog",
        "slug": "dryophytes-squirellus",
        "n": 16,
        "allTime": 209,
        "conf": 0.89,
        "firstDate": "2026-04-03",
        "lastDate": "2026-11-10",
        "lastTime": "20:19:12",
        "hours": [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 3, 2, 0, 0, 0],
    },
    {
        "sci": "Anaxyrus terrestris",
        "com": "Southern Toad",
        "slug": "anaxyrus-terrestris",
        "n": 14,
        "allTime": 112,
        "conf": 0.91,
        "firstDate": "2026-04-09",
        "lastDate": "2026-11-10",
        "lastTime": "19:54:30",
        "hours": [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 4, 4, 2, 1, 0, 0],
    },
    {
        "sci": "Gastrophryne carolinensis",
        "com": "Eastern Narrow-mouthed Toad",
        "slug": "gastrophryne-carolinensis",
        "n": 11,
        "allTime": 95,
        "conf": 0.88,
        "firstDate": "2026-05-01",
        "lastDate": "2026-11-10",
        "lastTime": "19:42:09",
        "hours": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 4, 2, 1, 0, 0],
    },
    {
        "sci": "Eleutherodactylus planirostris",
        "com": "Greenhouse Frog",
        "slug": "eleutherodactylus-planirostris",
        "n": 9,
        "allTime": 163,
        "conf": 0.86,
        "firstDate": "2026-03-15",
        "lastDate": "2026-11-10",
        "lastTime": "19:15:52",
        "hours": [1, 0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 0],
    },
    {
        "sci": "Acris gryllus",
        "com": "Southern Cricket Frog",
        "slug": "acris-gryllus",
        "n": 8,
        "allTime": 87,
        "conf": 0.87,
        "firstDate": "2026-04-21",
        "lastDate": "2026-11-10",
        "lastTime": "18:48:33",
        "hours": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2, 2, 1, 0, 0, 0, 0],
    },
    {
        "sci": "Dryophytes femoralis",
        "com": "Pine Woods Treefrog",
        "slug": "dryophytes-femoralis",
        "n": 6,
        "allTime": 64,
        "conf": 0.85,
        "firstDate": "2026-05-08",
        "lastDate": "2026-11-10",
        "lastTime": "18:22:10",
        "hours": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2, 1, 0, 0, 0],
    },
    {
        "sci": "Lithobates sphenocephalus",
        "com": "Southern Leopard Frog",
        "slug": "lithobates-sphenocephalus",
        "n": 5,
        "allTime": 78,
        "conf": 0.90,
        "firstDate": "2026-03-22",
        "lastDate": "2026-11-10",
        "lastTime": "18:05:47",
        "hours": [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
    },
]


def render_classic_console(view: str = "Todays Detections") -> str:
    """Renders a realistic preview of the Classic BirdNET-Pi Frog Console (/index.php & /views.php)."""
    rows_html = ""
    for idx, s in enumerate(DEMO_SPECIES):
        bg = "#eef6ec" if idx % 2 == 0 else "#ffffff"
        conf_pct = f"{s['conf']*100:.0f}%"
        rows_html += f"""
        <tr style="background:{bg};border-bottom:1px solid #d4e3d0;">
          <td style="padding:10px 14px;font-weight:600;color:#233d1f;">{s['lastDate']}</td>
          <td style="padding:10px 14px;font-family:monospace;color:#2b4c25;">{s['lastTime']}</td>
          <td style="padding:10px 14px;">
            <div style="display:flex;align-items:center;gap:10px;">
              <img src="/avian/assets/illustrations/{s['slug']}.png" style="width:42px;height:42px;object-fit:contain;background:#f5f2e9;border-radius:6px;padding:2px;border:1px solid #ccd9c7;" alt="{s['com']}">
              <div>
                <div style="font-weight:700;color:#1a3317;font-size:15px;">{s['com']}</div>
                <div style="font-style:italic;color:#546e50;font-size:12.5px;">{s['sci']}</div>
              </div>
            </div>
          </td>
          <td style="padding:10px 14px;">
            <span style="display:inline-block;padding:4px 10px;border-radius:12px;background:#2f6c2a;color:#fff;font-weight:700;font-size:13px;">{conf_pct}</span>
          </td>
          <td style="padding:10px 14px;">
            <div style="display:flex;align-items:center;gap:8px;background:#e3efe0;padding:6px 12px;border-radius:20px;width:210px;">
              <span style="color:#234f1e;font-size:13px;">▶</span>
              <div style="flex:1;height:4px;background:#b7d1b1;border-radius:2px;position:relative;">
                <div style="width:45%;height:100%;background:#2f6c2a;border-radius:2px;"></div>
              </div>
              <span style="font-family:monospace;font-size:11px;color:#395835;">0:03 / 0:03</span>
            </div>
          </td>
          <td style="padding:10px 14px;font-size:12.5px;color:#3e5c3a;">
            <a href="https://en.wikipedia.org/wiki/{s['sci'].replace(' ', '_')}" target="_blank" style="color:#2b6329;text-decoration:none;font-weight:600;margin-right:10px;">Wikipedia ↗</a>
            <a href="https://www.inaturalist.org/taxa/search?q={urllib.parse.quote(s['sci'])}" target="_blank" style="color:#2b6329;text-decoration:none;font-weight:600;">iNaturalist ↗</a>
          </td>
        </tr>
        """

    nav_buttons = [
        ("Overview", "Overview"),
        ("Todays Detections", "Today's Detections"),
        ("Spectrogram", "Spectrogram"),
        ("Species Stats", "Best Recordings"),
        ("Streamlit", "Species Stats"),
        ("Daily Charts", "Daily Charts"),
        ("Weekly Report", "Weekly Report"),
        ("Recordings", "Recordings"),
        ("View Log", "View Log"),
        ("Tools", "Tools"),
    ]
    nav_html = ""
    for val, label in nav_buttons:
        active_style = (
            "background:#2f6c2a;color:#ffffff;font-weight:700;"
            if val == view
            else "background:#74b566;color:#142811;"
        )
        nav_html += f'<a href="/index.php?view={urllib.parse.quote(val)}" style="text-decoration:none;padding:10px 15px;border-radius:4px;font-size:13.5px;transition:0.15s;{active_style}">{label}</a>'

    total_today = sum(s["n"] for s in DEMO_SPECIES)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>FrogNet-Pi — Classic Detection &amp; Management Console</title>
  <link rel="shortcut icon" href="/images/bird.png">
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: #f4f7f2;
      color: #1c2e19;
    }}
    .banner {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #d7ecd1;
      border-bottom: 2px solid #9ec995;
      padding: 8px 20px;
      height: 82px;
    }}
    .banner .logo img {{
      height: 58px;
      width: auto;
      display: block;
    }}
    .banner h1 {{
      margin: 0;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .banner .topimage {{
      height: 62px;
      width: auto;
      display: block;
    }}
    .banner .stream {{
      display: flex;
      gap: 10px;
      align-items: center;
    }}
    .btn-top {{
      background: #2f6c2a;
      color: #fff;
      border: none;
      padding: 9px 14px;
      border-radius: 6px;
      font-weight: 600;
      font-size: 13px;
      cursor: pointer;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.12);
    }}
    .btn-top.secondary {{
      background: #4e8946;
    }}
    .centered-sub {{
      text-align: center;
      background: #e6f2e2;
      padding: 6px 12px;
      font-size: 13px;
      font-weight: 600;
      color: #2c5227;
      border-bottom: 1px solid #c5dec0;
    }}
    .topnav {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      justify-content: center;
      background: #87c778;
      padding: 10px 16px;
      box-shadow: inset 0 -1px 0 #68a65a;
    }}
    .summary-strip {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      max-width: 1220px;
      margin: 18px auto;
      padding: 0 20px;
    }}
    .stat-card {{
      background: #fff;
      border: 1px solid #cbe0c6;
      border-radius: 8px;
      padding: 14px 18px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }}
    .stat-card .k {{
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: #557550;
      font-weight: 700;
    }}
    .stat-card .v {{
      font-size: 26px;
      font-weight: 800;
      color: #1e421a;
      margin-top: 4px;
    }}
    .stat-card .sub {{
      font-size: 12px;
      color: #5c7a57;
      margin-top: 2px;
    }}
    .table-wrap {{
      max-width: 1220px;
      margin: 0 auto 36px;
      padding: 0 20px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: #fff;
      border-radius: 8px;
      overflow: hidden;
      border: 1px solid #c8dec2;
      box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }}
    th {{
      background: #2f6c2a;
      color: #fff;
      text-align: left;
      padding: 12px 14px;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
  </style>
</head>
<body>
  <div class="banner">
    <div class="logo">
      <a href="https://github.com/bradlymcconnell/frognetpi" target="_blank">
        <img src="/images/bird.png" alt="FrogNet-Pi Frog Logo">
      </a>
    </div>
    <h1>
      <a href="/index.php">
        <img class="topimage" src="/images/bnp.png" alt="FrogNET-Pi Banner">
      </a>
    </h1>
    <div class="stream">
      <a class="btn-top" href="/">🪷 Lily Pad Collage</a>
      <a class="btn-top secondary" href="/index.php?stream=play">🔊 Live Audio</a>
    </div>
  </div>
  <div class="centered-sub">
    FrogNet-Pi — Acoustic Amphibian Station (Fyvadio HY-MIC07 USB Condenser · 48 kHz PCM · 41 Anuran Species Filter)
  </div>
  <div class="topnav">
    {nav_html}
  </div>

  <div class="summary-strip">
    <div class="stat-card">
      <div class="k">Today's Chorus Calls</div>
      <div class="v">{total_today}</div>
      <div class="sub">100% Frogs &amp; Toads (Non-anurans filtered)</div>
    </div>
    <div class="stat-card">
      <div class="k">Amphibian Species Today</div>
      <div class="v">{len(DEMO_SPECIES)}</div>
      <div class="sub">Most active: Green Treefrog (42 calls)</div>
    </div>
    <div class="stat-card">
      <div class="k">All-Time Pond Life List</div>
      <div class="v">10 / 41</div>
      <div class="sub">BirdNET V2.4 Global 6K Anuran Whitelist</div>
    </div>
    <div class="stat-card">
      <div class="k">Microphone &amp; Engine</div>
      <div class="v" style="font-size:18px;margin-top:8px;">HY-MIC07 · Online</div>
      <div class="sub">ALSA hw:CARD=Device · Sensitivity 1.25</div>
    </div>
  </div>

  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Date</th>
          <th>Time</th>
          <th>Frog / Toad Species</th>
          <th>Confidence</th>
          <th>3s Chorus Clip</th>
          <th>References</th>
        </tr>
      </thead>
      <tbody>
        {rows_html}
      </tbody>
    </table>
  </div>
</body>
</html>"""


class FrogNetDemoHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def send_json(self, payload, status=200):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def serve_file(self, file_path: Path):
        if not file_path.is_file():
            self.send_error(404, f"Not found: {file_path.name}")
            return
        ctype, _ = mimetypes.guess_type(str(file_path))
        if not ctype:
            ctype = "application/octet-stream"
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_HEAD(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        if path == "/avian/api/cutout.php":
            sci = (qs.get("sci") or [""])[0]
            pose = int((qs.get("pose") or ["1"])[0] or 1)
            slug = sci.lower().strip().replace(" ", "-")
            suffix = "-2" if pose == 2 else ""
            img_path = ASSETS_DIR / "illustrations" / f"{slug}{suffix}.png"
            if img_path.is_file():
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(img_path.stat().st_size))
                self.end_headers()
            else:
                self.send_error(404)
            return
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        # 1. Menu API
        if path == "/avian/api/menu.php":
            self.send_json({
                "ok": True,
                "unlocked": True,
                "auth": {"required": False, "lan_policy": False, "password_configured": True},
                "items": [
                    {"label": "settings", "href": "/#admin=settings", "native": True},
                    {"label": "system", "href": "/#admin=system", "native": True},
                    {"label": "logs", "href": "/#admin=logs", "native": True},
                    {"label": "tools", "href": "/#admin=tools", "native": True},
                    {"label": "classic console", "href": "/index.php", "native": False},
                    {"label": "today's calls", "href": "/todays_detections.php", "native": False},
                    {"label": "spectrogram", "href": "/spectrogram.php", "native": False},
                    {"label": "overview", "href": "/overview.php", "native": False},
                ],
            })
            return

        # 2. Cutout API -> serve bundled PNG
        if path == "/avian/api/cutout.php":
            sci = (qs.get("sci") or [""])[0]
            pose = int((qs.get("pose") or ["1"])[0] or 1)
            slug = sci.lower().strip().replace(" ", "-")
            suffix = "-2" if pose == 2 else ""
            img_path = ASSETS_DIR / "illustrations" / f"{slug}{suffix}.png"
            if not img_path.is_file():
                img_path = ASSETS_DIR / "illustrations" / f"{slug}.png"
            self.serve_file(img_path)
            return

        # 3. BirdNET API (matches api/birdnet-api.php exact schema)
        if path == "/avian/api/birdnet-api.php":
            action = (qs.get("action") or ["stats"])[0]
            hours_param = (qs.get("hours") or ["24"])[0]
            # 1H window demonstrates the Empty Lily Pad state!
            is_empty = hours_param == "1"

            if action == "stats":
                self.send_json({
                    "totals": {"detections": sum(s["allTime"] for s in DEMO_SPECIES), "species": len(DEMO_SPECIES)},
                    "today": {"detections": sum(s["n"] for s in DEMO_SPECIES), "species": len(DEMO_SPECIES)},
                    "last_hour": {"detections": 0},
                    "week": {"detections": 642, "species": len(DEMO_SPECIES)},
                    "started": "2026-03-15",
                    "date": "2026-11-10",
                    "station_date": "2026-11-10",
                    "is_today": True,
                    "anchor": "2026-11-10 21:00:00",
                    "as_of": "2026-11-10T21:00:00-05:00",
                })
                return

            if action == "lifelist":
                species = [
                    {
                        "sci": s["sci"],
                        "com": s["com"],
                        "first_seen": f"{s['firstDate']} 20:10:00",
                        "last_seen": f"{s['lastDate']} {s['lastTime']}",
                        "n": s["allTime"],
                        "best_conf": s["conf"],
                    }
                    for s in DEMO_SPECIES
                ]
                self.send_json({"species": species, "as_of": "2026-11-10T21:00:00-05:00"})
                return

            if action == "recent":
                species = [] if is_empty else [
                    {
                        "sci": s["sci"],
                        "com": s["com"],
                        "n": s["n"],
                        "best_conf": s["conf"],
                        "last_seen": f"{s['lastDate']} {s['lastTime']}",
                        "top_file": f"{s['slug']}.mp3",
                        "top_at": f"{s['lastDate']} {s['lastTime']}",
                    }
                    for s in DEMO_SPECIES
                ]
                self.send_json({
                    "hours": int(hours_param) if hours_param.isdigit() else 24,
                    "date": "2026-11-10",
                    "station_date": "2026-11-10",
                    "is_today": True,
                    "anchor": "2026-11-10 21:00:00",
                    "species": species,
                    "site_name": "FrogNet-Pi",
                    "as_of": "2026-11-10T21:00:00-05:00",
                })
                return

            if action == "species":
                sci = (qs.get("sci") or ["Dryophytes cinereus"])[0]
                match = next((s for s in DEMO_SPECIES if s["sci"] == sci), DEMO_SPECIES[0])
                self.send_json({
                    "sci": match["sci"],
                    "summary": {
                        "com": match["com"],
                        "total": match["allTime"],
                        "first_seen": f"{match['firstDate']} 20:12:00",
                        "last_seen": f"{match['lastDate']} {match['lastTime']}",
                        "best_conf": match["conf"],
                    },
                    "detections": [
                        {"d": "2026-11-10", "t": match["lastTime"], "file": f"{match['slug']}-1.mp3", "conf": match["conf"]},
                        {"d": "2026-11-10", "t": "20:14:02", "file": f"{match['slug']}-2.mp3", "conf": round(match["conf"] - 0.02, 2)},
                        {"d": "2026-11-10", "t": "19:51:44", "file": f"{match['slug']}-3.mp3", "conf": round(match["conf"] - 0.04, 2)},
                        {"d": "2026-11-09", "t": "21:33:19", "file": f"{match['slug']}-4.mp3", "conf": round(match["conf"] - 0.01, 2)},
                    ],
                    "page": {"limit": 500, "offset": 0, "returned": 4},
                })
                return

            if action == "timeseries":
                by_hour = []
                for h in range(24):
                    tot = sum(s["hours"][h] for s in DEMO_SPECIES)
                    if tot > 0:
                        by_hour.append({"hour": h, "detections": tot * 8})
                self.send_json({
                    "days": 30,
                    "daily": [
                        {"date": "2026-11-06", "detections": 94, "species": 7},
                        {"date": "2026-11-07", "detections": 118, "species": 8},
                        {"date": "2026-11-08", "detections": 142, "species": 9},
                        {"date": "2026-11-09", "detections": 129, "species": 8},
                        {"date": "2026-11-10", "detections": 157, "species": 10},
                    ],
                    "by_hour": by_hour,
                    "as_of": "2026-11-10T21:00:00-05:00",
                })
                return

            if action == "firstseen":
                self.send_json({
                    "date": "2026-11-10",
                    "station_date": "2026-11-10",
                    "is_today": True,
                    "species": [
                        {
                            "sci": s["sci"],
                            "com": s["com"],
                            "first_seen": f"{s['firstDate']} 20:15:00",
                            "total": s["allTime"],
                        }
                        for s in DEMO_SPECIES[:6]
                    ],
                    "as_of": "2026-11-10T21:00:00-05:00",
                })
                return

            if action == "calendar":
                self.send_json({
                    "station_date": "2026-11-10",
                    "first_date": "2026-03-15",
                    "last_date": "2026-11-10",
                    "days": [
                        {"date": "2026-11-07", "detections": 118, "species": 8},
                        {"date": "2026-11-08", "detections": 142, "species": 9},
                        {"date": "2026-11-09", "detections": 129, "species": 8},
                        {"date": "2026-11-10", "detections": 157, "species": 10},
                    ],
                    "as_of": "2026-11-10T21:00:00-05:00",
                })
                return

            if action == "rhythm":
                today_slots = []
                avg_slots = []
                for h in range(24):
                    tot = sum(s["hours"][h] for s in DEMO_SPECIES)
                    if tot > 0:
                        for m in (10, 25, 40, 55):
                            slot = h * 60 + m
                            today_slots.append({"slot": slot, "detections": max(1, round(tot / 3))})
                            avg_slots.append({"slot": slot, "avg": round(tot / 3.6, 2)})
                self.send_json({
                    "days": 7,
                    "hours": 24,
                    "mode": "day",
                    "date": "2026-11-10",
                    "station_date": "2026-11-10",
                    "is_today": True,
                    "slots": 1440,
                    "today": today_slots,
                    "avg": avg_slots,
                    "now_slot": 1260,
                    "now_hour": 21,
                    "range_start_slot": 0,
                    "range_end_slot": 1439,
                    "as_of": "2026-11-10T21:00:00-05:00",
                })
                return

            if action == "hourly":
                species_out = []
                for s in DEMO_SPECIES:
                    hrs = [{"hour": h, "n": s["hours"][h]} for h in range(24) if s["hours"][h] > 0]
                    species_out.append({
                        "sci": s["sci"],
                        "com": s["com"],
                        "total": s["n"],
                        "hours": hrs,
                    })
                self.send_json({
                    "date": "2026-11-10",
                    "station_date": "2026-11-10",
                    "is_today": True,
                    "anchor_hour": 21,
                    "species": species_out,
                    "as_of": "2026-11-10T21:00:00-05:00",
                })
                return

        # 3b. Wiki API for species postcard descriptions
        if path == "/avian/api/wiki.php":
            sci = (qs.get("sci") or ["Dryophytes cinereus"])[0]
            wiki_notes = {
                "Dryophytes cinereus": [
                    "The American green treefrog (Dryophytes cinereus) is a common arboreal hylid native to the southeastern United States, thriving around lily pad ponds, cypress swamps, and floating vegetation.",
                    "Bright emerald to lime-green with a sharp white or cream lateral stripe from the upper lip along the flanks, it gathers in large nocturnal choruses producing resonant 'quank-quank-quank' calls.",
                ],
                "Dryophytes gratiosus": [
                    "The barking treefrog (Dryophytes gratiosus) is the largest native treefrog in the United States, recognized by its stout body, granular skin, and rounded dark dorsal spots.",
                    "Calling males float among lily pads and emergent marsh grasses on warm rainy nights, emitting a hollow, resonant bark that carries across wetlands.",
                ],
                "Lithobates catesbeianus": [
                    "The American bullfrog (Lithobates catesbeianus) is North America's largest true frog, inhabiting permanent ponds, lakes, and slow bayous with dense lily pad cover.",
                    "Its deep, bass 'jug-o-rum' call resonates across the water at dusk and through the night.",
                ],
            }
            paras = wiki_notes.get(sci, [
                f"{sci} is an amphibious anuran native to southeastern wetlands and pond margins.",
                "Monitored acoustically by FrogNet-Pi using BirdNET V2.4 global amphibian vocalization classification.",
            ])
            self.send_json({
                "ok": True,
                "sci": sci,
                "paragraphs": paras,
                "source": {"url": f"https://en.wikipedia.org/wiki/{sci.replace(' ', '_')}"},
            })
            return

        # 3c. Admin config/system/logs/tools endpoints for Settings & System overlays
        if path == "/avian/api/config.php":
            self.send_json({
                "ok": True,
                "values": {
                    "SITE_NAME": "FrogNet-Pi",
                    "LATITUDE": "28.0000",
                    "LONGITUDE": "-82.0000",
                    "CONFIDENCE": "0.7",
                    "SENSITIVITY": "1.25",
                    "OVERLAP": "0.0",
                    "EXTRACTED": "1",
                    "RECORDING_LENGTH": "15",
                    "RETENTION_DAYS": "30",
                },
                "security": {
                    "lan_admin_auth": False,
                    "password_configured": True,
                    "policy_reconciliation_needed": False,
                },
                "birdweather": {
                    "ok": True,
                    "available": True,
                    "enabled": False,
                    "token_configured": False,
                    "upload_audio": False,
                    "privacy_threshold": 1,
                },
            })
            return

        # 4. Classic BirdNET-Pi Console routes
        if path in ("/index.php", "/views.php", "/todays_detections.php", "/overview.php", "/spectrogram.php"):
            view = (qs.get("view") or ["Todays Detections"])[0]
            if path == "/overview.php":
                view = "Overview"
            elif path == "/spectrogram.php":
                view = "Spectrogram"
            html = render_classic_console(view).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        # 5. Classic BirdNET-Pi images (/images/...)
        if path.startswith("/images/"):
            rel = path[len("/images/"):]
            self.serve_file(HOMEPAGE_IMAGES / rel)
            return

        # 6. Bundled illustrations (/avian/assets/...)
        if path.startswith("/avian/assets/"):
            rel = path[len("/avian/assets/"):]
            self.serve_file(ASSETS_DIR / rel)
            return

        # 7. Frontend files (/avian/frontend/... or root /...)
        if path.startswith("/avian/frontend/"):
            rel = path[len("/avian/frontend/"):]
            self.serve_file(FRONTEND_DIR / rel)
            return

        if path == "/" or path == "/index.html":
            self.serve_file(FRONTEND_DIR / "index.html")
            return

        candidate = FRONTEND_DIR / path.lstrip("/")
        if candidate.is_file():
            self.serve_file(candidate)
            return

        self.send_error(404, f"Not found: {path}")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    server = HTTPServer(("127.0.0.1", port), FrogNetDemoHandler)
    print(f"FrogNet-Pi demo server listening on http://127.0.0.1:{port}")
    server.serve_forever()
