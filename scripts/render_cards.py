"""Render the animated SVG cards for the GitHub profile README.

Usage:  python scripts/render_cards.py           # animated cards
        STATIC=1 python scripts/render_cards.py  # final frame only, for checking layout
Cards are written to assets/. Fonts in fonts/ are embedded as base64 WOFF2 so the
cards look the same everywhere (an SVG shown through <img> cannot load web fonts).
Contribution data is read from data/contributions.json (see fetch_contributions.py).
"""
import os, html, base64, json, re, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
STATIC = os.environ.get("STATIC") == "1"
os.makedirs(OUT, exist_ok=True)
E = html.escape
BG, SURF, SURF2, ACC, TXT, MUT, DIM = "#070d1c", "#0f1b34", "#13223f", "#3d8bff", "#e6ecf8", "#8e9bb8", "#5d6a88"
SANS = "Inter, 'Segoe UI', Ubuntu, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

def _font(fname):
    with open(os.path.join(ROOT, "fonts", fname), "rb") as f:
        return base64.b64encode(f.read()).decode()
FACES = {("Inter", w): f"inter-latin-{w}-normal.woff2" for w in (400, 600, 700, 800)}
FACES[("JetBrains Mono", 400)] = "jetbrains-mono-latin-400-normal.woff2"

def font_css(body):
    """Embed only the faces this card actually uses."""
    used = set()
    if 'class="mono' in body: used.add(("JetBrains Mono", 400))
    if 'class="sans' in body:
        used.add(("Inter", 400))
        for w in re.findall(r'font-weight="(\d+)"', body):
            used.add(("Inter", min((400, 600, 700, 800), key=lambda x: abs(x - int(w)))))
    return "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{_font(FACES[(fam, w)])}) format('woff2')}}"
                   for fam, w in sorted(used))

BASE_CSS = f"""
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO};white-space:pre}}
.fade{{animation:fade .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes fade{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
.pop{{animation:pop .5s cubic-bezier(.2,.8,.2,1.3) both;transform-box:fill-box;transform-origin:center}}
@keyframes pop{{from{{opacity:0;transform:scale(.6)}}to{{opacity:1;transform:none}}}}
.orbit{{stroke-dasharray:10 90;animation:orbit 6s linear infinite}}
@keyframes orbit{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}
.blink{{animation:blink 1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}
.pulse{{animation:pulse 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes pulse{{0%{{opacity:.7;transform:scale(1)}}100%{{opacity:0;transform:scale(2.8)}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
"""

def svg(w, h, body, css="", title=""):
    motion = "*{animation:none!important}" if STATIC else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img">'
            f'<title>{E(title)}</title><style>{font_css(body)}{BASE_CSS}{css}{motion}</style>{body}</svg>')

def card_bg(w, h, rx=16, orbit=True, fill=SURF):
    s = (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}" fill="{fill}" stroke="{ACC}" stroke-opacity=".18"/>')
    if orbit:
        s += (f'<rect class="orbit" x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}" pathLength="100" '
              f'stroke="{ACC}" stroke-width="1.5" stroke-linecap="round" opacity=".9"/>')
    return s

def save(name, s):
    open(os.path.join(OUT, name), "w").write(s)

ICONS = {
 "robot": '<rect x="4" y="7" width="16" height="13" rx="3"/><path d="M12 7V3"/><circle cx="12" cy="3" r="1"/><circle cx="9" cy="13" r="1.2"/><circle cx="15" cy="13" r="1.2"/><path d="M9.5 17h5"/>',
 "agents": '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M10.8 7.2 6.2 15.8M13.2 7.2l4.6 8.6M7.5 18h9"/>',
 "server": '<rect x="2" y="3" width="20" height="7" rx="2"/><rect x="2" y="14" width="20" height="7" rx="2"/><path d="M6 6.5h.01M6 17.5h.01"/>',
 "chip": '<rect x="6" y="6" width="12" height="12" rx="1.5"/><rect x="9.5" y="9.5" width="5" height="5"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
 "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
 "dish": '<path d="M4 10a8 8 0 0 1 8 8"/><path d="M4 4a14 14 0 0 1 14 14"/><circle cx="5" cy="17" r="1.5"/><path d="M14 3l3 3-4 4-3-3z"/>',
 "music": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
 "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
 "tool": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
}
def icon(name, x, y, size=22, color=ACC):
    k = size / 24
    return (f'<g transform="translate({x} {y}) scale({k})" stroke="{color}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none">{ICONS[name]}</g>')

def icon_box(name, x, y):
    return (f'<rect x="{x}" y="{y}" width="46" height="46" rx="12" fill="{ACC}" fill-opacity=".12" stroke="{ACC}" stroke-opacity=".3"/>'
            + icon(name, x + 12, y + 12))

def tags(items, x, y, delay=0.6, size=12):
    out, cx = [], x
    for i, t in enumerate(items):
        w = len(t) * size * 0.62 + 20
        out.append(f'<g class="pop" style="animation-delay:{delay + i*0.08:.2f}s">'
                   f'<rect x="{cx:.0f}" y="{y}" width="{w:.0f}" height="24" rx="6" fill="#ffffff" fill-opacity=".03" stroke="{ACC}" stroke-opacity=".18"/>'
                   f'<text class="mono" x="{cx + w/2:.0f}" y="{y+16}" text-anchor="middle" font-size="{size}" fill="{MUT}">{E(t)}</text></g>')
        cx += w + 8
    return "".join(out)

# ---------------- HEADER ----------------
def header():
    W, H = 1200, 320
    tagline = "I build systems that bridge hardware and software."
    n = len(tagline); cw = 17 * 0.6; tw = n * cw
    traces = [
        "M760 40 H880 L920 80 H1010",
        "M760 280 H860 L900 240 H1010",
        "M1190 100 H1110 L1090 120",
        "M1190 220 H1110 L1090 200",
        "M1050 10 V60", "M1050 310 V260",
        "M700 160 H990",
    ]
    tr = "".join(f'<path d="{d}" stroke="{ACC}" stroke-opacity=".22" stroke-width="2"/>'
                 f'<path class="flow" d="{d}" pathLength="100" stroke="{ACC}" stroke-width="2.5" stroke-linecap="round" style="animation-delay:{i*0.55:.2f}s"/>'
                 for i, d in enumerate(traces))
    pins = "".join(f'<rect x="{990+6+i*24}" y="{v}" width="10" height="12" rx="2" fill="{ACC}" fill-opacity=".5"/>'
                   for i in range(5) for v in (64, 244)) + \
           "".join(f'<rect x="{v}" y="{106+i*24}" width="12" height="10" rx="2" fill="{ACC}" fill-opacity=".5"/>'
                   for i in range(5) for v in (978, 1110))
    css = f"""
.flow{{stroke-dasharray:14 86;animation:flow 3.2s linear infinite}}
@keyframes flow{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}
.type{{animation:type 2.6s steps({n}) .9s both}}
@keyframes type{{from{{transform:translateX(-{tw:.0f}px)}}to{{transform:none}}}}
.caret{{animation:caret 2.6s steps({n}) .9s both, blink 1s steps(1) 3.5s infinite}}
@keyframes caret{{from{{transform:translateX(-{tw:.0f}px)}}to{{transform:none}}}}
.core{{animation:core 2.4s ease-in-out infinite}} @keyframes core{{50%{{fill-opacity:.55}}}}
"""
    body = f"""
<defs>
 <pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" stroke="#78a0ff" stroke-opacity=".06"/></pattern>
 <radialGradient id="glow" cx="85%" cy="40%" r="60%"><stop offset="0" stop-color="{ACC}" stop-opacity=".22"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>
 <linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".55" stop-color="{BG}" stop-opacity=".2"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
 <clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
 <mask id="m"><rect class="type" x="64" y="196" width="{tw+1:.0f}" height="30" fill="#fff"/></mask>
</defs>
<g clip-path="url(#c)">
 <rect width="{W}" height="{H}" fill="{BG}"/>
 <rect width="{W}" height="{H}" fill="url(#g)"/>
 <rect width="{W}" height="{H}" fill="url(#glow)"/>
 {tr}
 <rect x="990" y="76" width="120" height="168" rx="14" fill="{SURF}" stroke="{ACC}" stroke-opacity=".55" stroke-width="1.5"/>
 {pins}
 <rect class="core" x="1020" y="130" width="60" height="60" rx="8" fill="{ACC}" fill-opacity=".2" stroke="{ACC}"/>
 <text class="mono" x="1050" y="166" text-anchor="middle" font-size="13" fill="{TXT}">HW/SW</text>
 <rect width="760" height="{H}" fill="url(#fadeL)"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" stroke="{ACC}" stroke-opacity=".25"/>
<g class="fade" style="animation-delay:.05s">
 <rect x="64" y="46" width="300" height="28" rx="14" fill="{ACC}" fill-opacity=".12" stroke="{ACC}" stroke-opacity=".35"/>
 <circle cx="82" cy="60" r="4" fill="{ACC}"/><circle class="pulse" cx="82" cy="60" r="4" fill="{ACC}"/>
 <text class="mono" x="96" y="65" font-size="13" fill="{ACC}">Computer Engineering @ UCSC</text>
</g>
<text class="sans fade" style="animation-delay:.2s" x="62" y="140" font-size="58" font-weight="800" letter-spacing="-1.5" fill="{TXT}">Zemen <tspan fill="{ACC}">Bariagabr</tspan></text>
<text class="sans fade" style="animation-delay:.35s" x="64" y="176" font-size="17" fill="{MUT}">Computer Engineering student at UC Santa Cruz · Expected graduation June 2028 · GPA 3.7</text>
<g mask="url(#m)"><text class="mono" x="64" y="218" font-size="17" fill="{TXT}">{E(tagline)}</text></g>
<rect class="caret" x="{64+tw+3:.0f}" y="203" width="9" height="20" fill="{ACC}"/>
<g class="fade" style="animation-delay:.5s">
 {icon("dish", 64, 252, 16, MUT).replace(ICONS["dish"], '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>')}
 <text class="sans" x="88" y="265" font-size="14" fill="{MUT}">Santa Cruz, CA</text>
 <text class="mono" x="210" y="265" font-size="13" fill="{DIM}">C · Verilog · Python · Embedded · FPGA</text>
</g>
"""
    save("header.svg", svg(W, H, body, css, "Zemen Bariagabr — I build systems that bridge hardware and software."))

# ---------------- ABOUT ----------------
def about():
    W, H = 1200, 400
    lines = [
        ("p", "$ ", "whoami"), ("k", "", "zemen_bariagabr"),
        ("p", "$ ", "cat profile.json"), ("k", "", "{"),
        ("kv", '  "school": ', '"UC Santa Cruz",'), ("kv", '  "major":  ', '"Computer Engineering",'),
        ("kv", '  "grad":   ', '"June 2028",'), ("kv", '  "gpa":    ', '3.7,'),
        ("kv", '  "based":  ', '"Santa Cruz, CA"'), ("k", "", "}"),
        ("p", "$ ", "./bridge --hw --sw"), ("c", "", "// hardware <-> software link established"),
    ]
    t = []
    for i, (kind, a, b) in enumerate(lines):
        y = 82 + i * 25; d = 0.3 + i * 0.16
        if kind == "p":   inner = f'<tspan fill="{ACC}">{E(a)}</tspan><tspan fill="{TXT}">{E(b)}</tspan>'
        elif kind == "kv": inner = f'<tspan fill="{MUT}">{E(a)}</tspan><tspan fill="{TXT}">{E(b)}</tspan>'
        elif kind == "c":  inner = f'<tspan fill="{DIM}">{E(b)}</tspan>'
        else:              inner = f'<tspan fill="{MUT}">{E(b)}</tspan>'
        t.append(f'<text class="mono fade" style="animation-delay:{d:.2f}s" x="28" y="{y}" font-size="14.5">{inner}</text>')
    last_y = 82 + (len(lines)-1) * 25
    caret_x = 28 + len(lines[-1][2]) * 14.5 * 0.6 + 6
    term = (card_bg(640, H, orbit=True) +
            f'<path d="M1 46 H639" stroke="{ACC}" stroke-opacity=".15"/>'
            f'<circle cx="26" cy="24" r="6" fill="{ACC}"/><circle cx="46" cy="24" r="6" fill="{SURF2}" stroke="{ACC}" stroke-opacity=".3"/>'
            f'<circle cx="66" cy="24" r="6" fill="{SURF2}" stroke="{ACC}" stroke-opacity=".3"/>'
            f'<text class="mono" x="612" y="29" text-anchor="end" font-size="12" fill="{DIM}">~/zemen — bash</text>'
            + "".join(t) +
            f'<rect class="blink" x="{caret_x:.0f}" y="{last_y-13}" width="8" height="17" fill="{ACC}"/>')
    stats = [("3.7", "", "GPA"), ("2028", "", "Expected graduation"),
             ("Top ", "20", "of 330+ at Agent Forge 2026"), ("8", "+", "Workshops organized")]
    s = []
    for i, (a, b, lbl) in enumerate(stats):
        x = 670 + (i % 2) * 275; y = (i // 2) * 140
        s.append(f'<g class="fade" style="animation-delay:{0.4+i*0.15:.2f}s" transform="translate({x} {y})">'
                 f'{card_bg(255, 120, 14, orbit=False)}'
                 f'<text class="sans" x="24" y="62" font-size="38" font-weight="800" letter-spacing="-1" fill="{TXT}">{E(a)}<tspan fill="{ACC}">{E(b)}</tspan></text>'
                 f'<text class="sans" x="24" y="92" font-size="14" fill="{MUT}">{E(lbl)}</text></g>')
    langs = ["Tigrinya", "English", "Arabic", "Amharic"]
    chips, cx = [], 24
    for i, l in enumerate(langs):
        w = len(l) * 8 + 30
        chips.append(f'<g class="pop" style="animation-delay:{1.1+i*0.1:.2f}s"><rect x="{cx}" y="62" width="{w}" height="30" rx="15" stroke="{ACC}" stroke-opacity=".4"/>'
                     f'<text class="sans" x="{cx+w/2:.0f}" y="82" text-anchor="middle" font-size="14" fill="{TXT}">{l}</text></g>')
        cx += w + 10
    s.append(f'<g class="fade" style="animation-delay:1s" transform="translate(670 280)">{card_bg(530, 120, 14, orbit=False)}'
             f'<text class="sans" x="24" y="40" font-size="14" fill="{MUT}">Languages I speak</text>{"".join(chips)}</g>')
    save("about.svg", svg(W, H, term + "".join(s), "", "About Zemen: UC Santa Cruz Computer Engineering, June 2028, GPA 3.7. Speaks Tigrinya, English, Arabic, Amharic."))

# ---------------- PROJECT CARDS ----------------
def project(fname, W, ic, title, sub, desc, tg, badge=None, live=False):
    H = 230
    b = ""
    if badge:
        bw = len(badge) * 7.4 + (34 if live else 20)
        bx = W - 28 - bw
        dot = (f'<circle cx="{bx+14:.0f}" cy="51" r="4" fill="{ACC}"/><circle class="pulse" cx="{bx+14:.0f}" cy="51" r="4" fill="{ACC}"/>') if live else ""
        b = (f'<g class="fade" style="animation-delay:.25s"><rect x="{bx:.0f}" y="38" width="{bw:.0f}" height="26" rx="6" fill="{ACC}" fill-opacity=".14"/>{dot}'
             f'<text class="mono" x="{bx + bw/2 + (7 if live else 0):.0f}" y="56" text-anchor="middle" font-size="12" fill="{ACC}">{E(badge)}</text></g>')
    d = "".join(f'<text class="sans fade" style="animation-delay:{0.35+i*0.1:.2f}s" x="28" y="{150+i*22}" font-size="14.5" fill="{MUT}">{E(l)}</text>'
                for i, l in enumerate(desc))
    body = (card_bg(W, H) + f'<g class="fade">{icon_box(ic, 28, 28)}</g>' + b +
            f'<text class="sans fade" style="animation-delay:.15s" x="28" y="108" font-size="21" font-weight="700" fill="{TXT}">{E(title)}</text>'
            f'<text class="mono fade" style="animation-delay:.2s" x="28" y="128" font-size="12.5" fill="{DIM}">{E(sub)}</text>'
            + d + tags(tg, 28, 186))
    save(fname, svg(W, H, body, "", f"{title}: {' '.join(desc)}"))

def projects():
    project("proj-nouri-care.svg", 1200, "robot", "Nouri Care", "Cal Hacks 13.0 · AI companion robot + care coordination platform",
        ["An AI companion robot and care coordination platform for older adults with diabetes. I built the hardware side:",
         "a Waveshare ESP32-S3 touch display linked to voice AI, the robot's voice and personality, and the hardware and AI integration."],
        ["ESP32-S3", "Embedded", "Voice AI", "Hardware Integration"], "CAL HACKS 13.0")
    project("proj-agentcheck.svg", 600, "agents", "AgentCheck", "Agent Forge 2026 · Sunnyvale",
        ["A multi-agent hiring pipeline built in Python and FastAPI.", "Placed Top 20 of 330+ participants."],
        ["Python", "FastAPI", "Multi-Agent"], "TOP 20 / 330+")
    project("proj-http-server.svg", 600, "server", "Concurrent HTTP/1.1 Server", "Systems · C",
        ["Handles concurrent GET and PUT requests with locking,", "timeouts, and careful memory management."],
        ["C", "Concurrency", "Networking", "Linux"])
    project("proj-fpga-vga-game.svg", 600, "chip", "FPGA VGA Game", "Digital Design · Verilog",
        ["A Newton-themed physics game written in Verilog", "on an FPGA, rendered to a VGA display."],
        ["Verilog", "FPGA", "Vivado", "VGA"])
    project("proj-space-weather.svg", 600, "sun", "Space Weather Monitor", "Live dashboard · NOAA data",
        ["A live dashboard that pulls real NOAA space", "weather data. Live on my GitHub."],
        ["Dashboard", "NOAA Data", "Live Data"], "LIVE", live=True)
    project("proj-ground-station.svg", 600, "dish", "Ground Station Telemetry Monitor", "Systems · C",
        ["Written in C, it detects anomalies in satellite", "telemetry streams."],
        ["C", "Telemetry", "Anomaly Detection"])
    project("proj-playlist-recommender.svg", 600, "music", "Audio Feature Playlist Recommender", "Data · Recommendation",
        ["Uses audio features and cosine similarity", "to recommend songs."],
        ["Audio Features", "Cosine Similarity"])

# ---------------- SKILLS ----------------
def skills():
    W, H = 1200, 200
    groups = [("code", "Languages", ["C", "C++", "Python", "Java", "HTML/CSS/JavaScript"]),
              ("chip", "Hardware & Embedded", ["Verilog", "FPGA Design (Vivado)", "Arduino", "Embedded Systems"]),
              ("tool", "Tools & Platforms", ["Git", "Linux", "SolidWorks"])]
    out = []
    k = 0
    for gi, (ic, name, items) in enumerate(groups):
        gx = gi * 410
        out.append(f'<g transform="translate({gx} 0)" class="fade" style="animation-delay:{gi*0.15:.2f}s">{card_bg(380, H, 14, orbit=True)}'
                   f'{icon(ic, 26, 26, 20)}<text class="sans" x="56" y="42" font-size="16" font-weight="600" fill="{TXT}">{E(name)}</text></g>')
        x, y = 26, 72
        for it in items:
            w = len(it) * 13 * 0.62 + 28
            if x + w > 354: x, y = 26, y + 48
            out.append(f'<g class="pop" style="animation-delay:{0.4 + k*0.07:.2f}s">'
                       f'<rect x="{gx+x:.0f}" y="{y}" width="{w:.0f}" height="36" rx="8" fill="{BG}" stroke="{ACC}" stroke-opacity=".35"/>'
                       f'<text class="mono" x="{gx+x+w/2:.0f}" y="{y+23}" text-anchor="middle" font-size="13" fill="{TXT}">{E(it)}</text></g>')
            x += w + 10; k += 1
    save("skills.svg", svg(W, H, "".join(out), "", "Skills: C, C++, Python, Java, HTML/CSS/JavaScript, Verilog, FPGA design (Vivado), Arduino, embedded systems, Git, Linux, SolidWorks"))

# ---------------- TIMELINE ----------------
def timeline():
    items = [
        ("EXPERIENCE", "Combat Robotics & Humanoid Teams", "Dec 2023 – Aug 2024", "Slugworks", " · UC Santa Cruz maker and robotics community",
         "In-house mechanical design, firmware development, and electronics.", ["Mechanical Design", "Firmware", "Electronics"]),
        ("FELLOWSHIP", "Career Prep Fellow", "CP 2027 · SWE/Tech", "Management Leadership for Tomorrow", "",
         "Selected among the top 5% of applicants for the CP 2027 SWE/Tech cohort.", []),
        ("LEADERSHIP", "Member", "", "National Society of Black Engineers", "",
         "Organized 8+ workshops and tech sessions.", []),
    ]
    W = 1200; y = 0; out = []; dots = []
    for i, (typ, title, date, org, orgsub, desc, tg) in enumerate(items):
        h = 170 if tg else 136
        d = 0.3 + i * 0.35
        dots.append(f'<circle cx="20" cy="{y+28}" r="8" fill="{BG}" stroke="{ACC}" stroke-width="2.5"/>'
                    f'<circle class="pulse" style="animation-delay:{d:.2f}s" cx="20" cy="{y+28}" r="8" fill="{ACC}" fill-opacity=".5"/>')
        g = (f'<g class="fade" style="animation-delay:{d:.2f}s" transform="translate(60 {y})">{card_bg(W-60, h, 14, orbit=False)}'
             f'<text class="mono" x="26" y="32" font-size="11" letter-spacing="1.5" fill="{DIM}">{typ}</text>'
             f'<text class="sans" x="26" y="60" font-size="20" font-weight="700" fill="{TXT}">{E(title)}</text>'
             + (f'<text class="mono" x="{W-60-26}" y="58" text-anchor="end" font-size="13" fill="{ACC}">{E(date)}</text>' if date else "") +
             f'<text class="sans" x="26" y="86" font-size="15" font-weight="600" fill="{TXT}">{E(org)}<tspan font-weight="400" fill="{DIM}">{E(orgsub)}</tspan></text>'
             f'<text class="sans" x="26" y="112" font-size="15" fill="{MUT}">{E(desc)}</text>'
             + tags(tg, 26, 130, d + 0.3) + '</g>')
        out.append(g); y += h + 24
    H = y - 24
    css = f".draw{{stroke-dasharray:{H};animation:draw 1.6s ease-out both}} @keyframes draw{{from{{stroke-dashoffset:{H}}}to{{stroke-dashoffset:0}}}}"
    body = (f'<defs><linearGradient id="lg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC}" stop-opacity=".1"/></linearGradient></defs>'
            f'<path class="draw" d="M20 20 V{H-10}" stroke="url(#lg)" stroke-width="2"/>' + "".join(dots) + "".join(out))
    save("timeline.svg", svg(W, H, body, css, "Experience: Slugworks Combat Robotics & Humanoid Teams (Dec 2023 – Aug 2024); MLT Career Prep Fellow; NSBE member"))

# ---------------- CONTACT + BUTTONS ----------------
def contact():
    W, H = 1200, 190
    body = (f'<defs><radialGradient id="cg" cx="50%" cy="0%" r="60%"><stop offset="0" stop-color="{ACC}" stop-opacity=".25"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient></defs>'
            + card_bg(W, H, 20, orbit=True, fill=SURF2) + f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="url(#cg)"/>'
            f'<text class="sans fade" x="600" y="92" text-anchor="middle" font-size="44" font-weight="800" letter-spacing="-1" fill="{TXT}">Let\'s build something.</text>'
            f'<text class="sans fade" style="animation-delay:.2s" x="600" y="134" text-anchor="middle" font-size="17" fill="{MUT}">Whether it\'s hardware, software, or the space between them, my inbox is open.</text>')
    save("contact.svg", svg(W, H, body, "", "Let's build something. Reach me at zemenbariagabr@gmail.com"))

def button(fname, label, icon_svg, primary=False):
    w = int(len(label) * 8.4 + 70); h = 48
    fill = ACC if primary else SURF
    col = "#ffffff" if primary else TXT
    body = (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{fill}" stroke="{ACC}" stroke-opacity="{1 if primary else .4}"/>'
            + (f'<rect class="orbit" x="1" y="1" width="{w-2}" height="{h-2}" rx="12" pathLength="100" stroke="{ACC}" stroke-width="1.5"/>' if not primary else "")
            + f'<g transform="translate(20 14)">{icon_svg.replace("CURRENT", col)}</g>'
            f'<text class="sans" x="50" y="30" font-size="15" font-weight="600" fill="{col}">{E(label)}</text>')
    save(fname, svg(w, h, body, "", label))

GH = '<path transform="scale(.83)" fill="CURRENT" d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.1.79-.25.79-.56v-1.96c-3.2.7-3.87-1.54-3.87-1.54-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.74.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.18-3.09-.12-.29-.51-1.46.11-3.04 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.58.23 2.75.11 3.04.74.81 1.18 1.83 1.18 3.09 0 4.41-2.69 5.38-5.25 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/>'
LI = '<path transform="scale(.83)" fill="CURRENT" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/>'
MAIL = '<g transform="scale(.83)" stroke="CURRENT" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></g>'


# ---------------- ACTIVITY (real contribution data) ----------------
def activity():
    path = os.path.join(ROOT, "data", "contributions.json")
    W = 1200
    if not os.path.exists(path):
        H = 150
        body = (card_bg(W, H) + icon("code", 28, 30, 20) +
                f'<text class="sans" x="58" y="46" font-size="17" font-weight="600" fill="{TXT}">GitHub activity</text>'
                f'<text class="sans" x="28" y="96" font-size="15" fill="{MUT}">My contribution graph appears here after the first daily refresh.</text>')
        save("activity.svg", svg(W, H, body, "", "GitHub activity"))
        return
    data = json.load(open(path))
    days = sorted(data["days"], key=lambda d: d["date"])
    counts = [d["count"] for d in days]
    total = data.get("total", sum(counts))
    active = sum(1 for c in counts if c)
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur = 0
    seq = counts[::-1]
    if seq and seq[0] == 0: seq = seq[1:]          # today not counted yet
    for c in seq:
        if not c: break
        cur += 1
    best = max(days, key=lambda d: d["count"]) if days else None
    fmt = lambda iso: datetime.date.fromisoformat(iso).strftime("%b %-d, %Y")

    stats = [(f"{total:,}", "contributions in the last year"), (f"{cur}", "day current streak"),
             (f"{longest}", "day longest streak"), (f"{active}", "active days")]
    out = [card_bg(W, 0)]  # placeholder, replaced below
    out.append(icon("code", 28, 30, 20) +
               f'<text class="sans" x="58" y="46" font-size="17" font-weight="600" fill="{TXT}">GitHub activity</text>'
               f'<text class="mono" x="{W-28}" y="46" text-anchor="end" font-size="12" fill="{DIM}">refreshed daily · @{E(data.get("user", "Zemen07"))}</text>')
    for i, (n, lbl) in enumerate(stats):
        x = 28 + i * 290
        out.append(f'<g class="fade" style="animation-delay:{0.1 + i*0.1:.2f}s"><text class="sans" x="{x}" y="104" font-size="34" font-weight="800" letter-spacing="-1" fill="{TXT}">{E(n)}</text>'
                   f'<text class="sans" x="{x}" y="128" font-size="14" fill="{MUT}">{E(lbl)}</text></g>')

    # contribution graph: weeks as columns, Sunday on top
    nz = sorted(c for c in counts if c)
    q = [nz[int(len(nz) * f)] for f in (.25, .5, .75)] if nz else [1, 2, 3]
    def level(c):
        if c == 0: return 0
        return 1 + sum(c > t for t in q)
    shades = [(SURF2, 1), (ACC, .3), (ACC, .5), (ACC, .75), (ACC, 1)]
    cell, gap, gx, gy = 15, 4, 70, 170
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7
    seen_month = None
    for i, d in enumerate(days):
        idx = i + lead; col, row = idx // 7, idx % 7
        x, y = gx + col * (cell + gap), gy + row * (cell + gap)
        f, o = shades[level(d["count"])]
        out.append(f'<rect class="pop" style="animation-delay:{0.4 + col*0.022:.3f}s" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{f}" fill-opacity="{o}"><title>{d["count"]} on {d["date"]}</title></rect>')
        m = d["date"][:7]
        if row == 0 and m != seen_month:
            out.append(f'<text class="mono" x="{x}" y="{gy-10}" font-size="11" fill="{DIM}">{datetime.date.fromisoformat(d["date"]).strftime("%b")}</text>')
            seen_month = m
    for r, lbl in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text class="mono" x="28" y="{gy + r*(cell+gap) + 12}" font-size="11" fill="{DIM}">{lbl}</text>')
    gb = gy + 7 * (cell + gap)
    lx = W - 28 - 5 * 19 - 70
    out.append(f'<text class="mono" x="{lx-8}" y="{gb+20}" text-anchor="end" font-size="11" fill="{DIM}">less</text>' +
               "".join(f'<rect x="{lx + k*19}" y="{gb+8}" width="15" height="15" rx="3" fill="{f}" fill-opacity="{o}"/>' for k, (f, o) in enumerate(shades)) +
               f'<text class="mono" x="{lx + 5*19 + 4}" y="{gb+20}" font-size="11" fill="{DIM}">more</text>')
    if best and best["count"]:
        out.append(f'<text class="sans" x="28" y="{gb+20}" font-size="13" fill="{MUT}">Busiest day: <tspan fill="{TXT}" font-weight="600">{best["count"]} on {fmt(best["date"])}</tspan></text>')

    # monthly bars
    months = {}
    for d in days: months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["count"]
    keys = sorted(months)[-12:]
    top = max([months[k] for k in keys] + [1])
    by = gb + 60; bh = 130; slot = (W - 56) / len(keys)
    out.append(f'<path d="M28 {by-14} H{W-28}" stroke="{ACC}" stroke-opacity=".12"/>'
               f'<text class="sans" x="28" y="{by+6}" font-size="15" font-weight="600" fill="{TXT}">Contributions per month</text>')
    base = by + 30 + bh
    bestk = max(keys, key=lambda k: months[k])
    for i, k in enumerate(keys):
        v = months[k]; h = max(3, v / top * bh)
        x = 28 + i * slot + slot * 0.2; w = slot * 0.6
        hot = k == bestk and v > 0
        out.append(f'<rect class="grow" style="animation-delay:{1.2 + i*0.06:.2f}s" x="{x:.1f}" y="{base-h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{ACC}" fill-opacity="{1 if hot else .35}"/>'
                   f'<text class="mono" x="{x+w/2:.1f}" y="{base+20}" text-anchor="middle" font-size="11" fill="{TXT if hot else DIM}">{datetime.date.fromisoformat(k+"-01").strftime("%b")}</text>')
        if hot:
            out.append(f'<text class="sans pop" style="animation-delay:{2.2:.2f}s" x="{x+w/2:.1f}" y="{base-h-10:.1f}" text-anchor="middle" font-size="14" font-weight="700" fill="{ACC}">{v}</text>')
    H = base + 44
    out[0] = card_bg(W, H)
    css = (".grow{animation:grow .8s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:bottom}"
           "@keyframes grow{from{transform:scaleY(0)}to{transform:none}}")
    save("activity.svg", svg(W, H, "".join(out), css, f"GitHub activity: {total} contributions in the last year"))

header(); about(); projects(); skills(); timeline(); contact(); activity()
button("btn-email.svg", "zemenbariagabr@gmail.com", MAIL, primary=True)
button("btn-linkedin.svg", "LinkedIn", LI)
button("btn-github.svg", "GitHub", GH)
print(sorted(os.listdir(OUT)))
