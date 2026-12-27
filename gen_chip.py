import json, os, urllib.request

TOKEN = os.environ["GH_TOKEN"]
USER = os.environ.get("GH_USER", "Syntax-Larp")

q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""
body = json.dumps({"query": q, "variables": {"u": USER}}).encode()
req = urllib.request.Request("https://api.github.com/graphql", body,
    {"Authorization": "bearer " + TOKEN, "Content-Type": "application/json"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"]
total = cal["totalContributions"]
active_days = sum(1 for w in weeks for d in w["contributionDays"] if d["contributionCount"] > 0)

W, H = 860, 430
o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Consolas,Menlo,monospace">')
a('<defs>')
a('<linearGradient id="board" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#0a0f16"/></linearGradient>')
a('<linearGradient id="chip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#18241d"/><stop offset="1" stop-color="#101914"/></linearGradient>')
a('<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
a('<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#172026" stroke-width="0.6"/></pattern>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" rx="14" fill="url(#board)" stroke="#30363d"/>')
a(f'<rect width="{W}" height="{H}" rx="14" fill="url(#grid)" opacity="0.75"/>')

for mx, my in ((24, 24), (W-24, 24), (24, H-24), (W-24, H-24)):
    a(f'<circle cx="{mx}" cy="{my}" r="6" fill="#0d1117" stroke="#30363d"/><circle cx="{mx}" cy="{my}" r="2.2" fill="#3fb950" opacity="0.35"/>')

a('<text x="44" y="34" fill="#3fb950" font-size="14" filter="url(#glow)">$ ./kepin --board-chip</text>')
a(f'<text x="{W-44}" y="34" fill="#8b949e" font-size="11" text-anchor="end">{USER.upper()} // REV 2.0</text>')

# activity banks: kiri W01-W26, kanan W27-W53
mid = len(weeks) // 2
banks = [(36, weeks[:mid], "BANK A // W01-W%02d" % mid),
         (576, weeks[mid:], "BANK B // W%02d-W%02d" % (mid+1, len(weeks)))]
ROW_PITCH = 27
ROW_Y0 = 132
CELL_H = 19

for bx, bweeks, label in banks:
    a(f'<rect x="{bx}" y="72" width="248" height="300" rx="10" fill="#10171b" stroke="#1f6f35" stroke-opacity="0.55"/>')
    a(f'<text x="{bx+14}" y="94" fill="#8b949e" font-size="10">{label}</text>')
    a(f'<circle cx="{bx+232}" cy="90" r="3" fill="#3fb950" opacity="0.7"/>')
    pitch = 216 / len(bweeks)
    cw = max(pitch - 1.4, 3.5)
    for wi, week in enumerate(bweeks):
        x = bx + 16 + wi * pitch
        for day in week["contributionDays"]:
            n = day["contributionCount"]
            y = ROW_Y0 + day["weekday"] * ROW_PITCH
            fill = "#1b2420" if n == 0 else ("#3fb950" if n < 5 else "#56d364")
            op = 0.85 if n == 0 else min(0.45 + 0.11 * n, 1.0)
            a(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{CELL_H}" rx="1.2" fill="{fill}" fill-opacity="{op:.2f}" stroke="#7ee787" stroke-opacity="{0.12 if n==0 else 0.6:.2f}" stroke-width="0.5"/>')
    for i, lab in enumerate("SMTWTFS"):
        a(f'<text x="{bx+8}" y="{ROW_Y0 + i*ROW_PITCH + CELL_H/2 + 3:.1f}" fill="#6e7681" font-size="8" text-anchor="middle">{lab}</text>')

# kabel dari pin chip ke tiap baris activity di bank kiri & kanan
CX, CY, CW, CH = 316, 96, 228, 240
row_totals = [sum(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["weekday"] == r) for r in range(7)]
for r in range(7):
    y = ROW_Y0 + r * ROW_PITCH + CELL_H / 2
    lit = row_totals[r] > 0
    col = "#3fb950" if lit else "#24342b"
    left_path = f"M{CX} {y:.1f} C{CX-24} {y:.1f} {CX-40} {y:.1f} 284 {y:.1f}"
    rx = CX + CW
    right_path = f"M{rx} {y:.1f} H{rx+40} C{rx+56} {y:.1f} 560 {y:.1f} 576 {y:.1f}"
    # kabel kiri & kanan: pin chip -> bank activity
    a(f'<path d="{left_path}" fill="none" stroke="{col}" stroke-width="{2.0 if lit else 1.2}" stroke-opacity="{0.85 if lit else 0.55}"/>')
    a(f'<path d="{left_path}" transform="translate(0 -3)" fill="none" stroke="{col}" stroke-width="0.6" stroke-opacity="0.3"/>')
    a(f'<path d="{right_path}" fill="none" stroke="{col}" stroke-width="{2.0 if lit else 1.2}" stroke-opacity="{0.85 if lit else 0.55}"/>')
    a(f'<path d="{right_path}" transform="translate(0 -3)" fill="none" stroke="{col}" stroke-width="0.6" stroke-opacity="0.3"/>')
    # pin logam di sisi chip + solder pad di sisi bank
    a(f'<rect x="{CX-10}" y="{y-4:.1f}" width="11" height="8" rx="1.5" fill="{col}" opacity="0.95"/>')
    a(f'<rect x="{rx-1}" y="{y-4:.1f}" width="11" height="8" rx="1.5" fill="{col}" opacity="0.95"/>')
    a(f'<circle cx="284" cy="{y:.1f}" r="2.6" fill="{col}" opacity="0.85"/>')
    a(f'<circle cx="576" cy="{y:.1f}" r="2.6" fill="{col}" opacity="0.85"/>')
    if lit:
        a(f'<circle r="2.8" fill="#7ee787" filter="url(#glow)"><animateMotion dur="{2.6+r*0.23:.2f}s" repeatCount="indefinite" path="{left_path}"/></circle>')
        a(f'<circle r="2.8" fill="#7ee787" filter="url(#glow)"><animateMotion dur="{2.9+r*0.19:.2f}s" repeatCount="indefinite" path="{right_path}"/></circle>')

# kabel atas/bawah chip ke header & footer
for i, lab in enumerate(("CLK", "DAT", "PWR", "GND")):
    px = CX + 40 + i * 50
    a(f'<path d="M{px} {CY}V52" stroke="#d29922" stroke-width="1" stroke-opacity="0.45"/>')
    a(f'<rect x="{px-4}" y="{CY-10}" width="8" height="10" rx="1.5" fill="#d29922" opacity="0.8"/>')
    a(f'<text x="{px}" y="62" fill="#8b949e" font-size="8" text-anchor="middle">{lab}</text>')
    by = CY + CH
    a(f'<path d="M{px} {by}V{H-54}" stroke="#3fb950" stroke-width="1" stroke-opacity="0.45"/>')
    a(f'<rect x="{px-4}" y="{by}" width="8" height="10" rx="1.5" fill="#3fb950" opacity="0.7"/>')

# chip utama di tengah + text
a(f'<rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="14" fill="url(#chip)" stroke="#3fb950" stroke-opacity="0.7" stroke-width="1.8"/>')
a(f'<rect x="{CX+10}" y="{CY+10}" width="{CW-20}" height="{CH-20}" rx="9" fill="none" stroke="#1f6f35" stroke-dasharray="4 4"/>')
a(f'<circle cx="{CX+24}" cy="{CY+24}" r="4" fill="#3fb950"/>')
a(f'<text x="{CX+CW/2:.0f}" y="{CY+62}" fill="#3fb950" font-size="30" font-weight="bold" text-anchor="middle" filter="url(#glow)">KEPIN</text>')
a(f'<text x="{CX+CW/2:.0f}" y="{CY+84}" fill="#8b949e" font-size="11" text-anchor="middle">BOARD CHIP // QFN-28</text>')
a(f'<line x1="{CX+30}" y1="{CY+102}" x2="{CX+CW-30}" y2="{CY+102}" stroke="#1f6f35"/>')
a(f'<text x="{CX+CW/2:.0f}" y="{CY+128}" fill="#c9d1d9" font-size="12" text-anchor="middle">{USER}</text>')
a(f'<text x="{CX+CW/2:.0f}" y="{CY+150}" fill="#3fb950" font-size="12" text-anchor="middle">{total} COMMITS</text>')
a(f'<text x="{CX+CW/2:.0f}" y="{CY+172}" fill="#8b949e" font-size="10" text-anchor="middle">{active_days} ACTIVE DIES</text>')
a(f'<text x="{CX+CW/2:.0f}" y="{CY+200}" fill="#6e7681" font-size="9" text-anchor="middle">ACTIVITY BUS // LINK OK</text>')

a(f'<text x="44" y="{H-26}" fill="#3fb950" font-size="12">signal: {total} commits</text>')
a(f'<text x="{W/2:.0f}" y="{H-26}" fill="#8b949e" font-size="11" text-anchor="middle">cables: 14 activity lanes</text>')
a(f'<circle cx="{W-52}" cy="{H-30}" r="4" fill="#3fb950" filter="url(#glow)"><animate attributeName="opacity" values="1;0.25;1" dur="2s" repeatCount="indefinite"/></circle>')
a(f'<text x="{W-64}" y="{H-26}" fill="#8b949e" font-size="11" text-anchor="end">CLK OK</text>')
a('</svg>')

out = os.environ.get("OUT", "kepin-board-chip.svg")
open(out, "w").write("".join(o))
print(f"wrote {out}: total={total} active_days={active_days} weeks={len(weeks)}")
