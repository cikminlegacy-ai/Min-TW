#!/usr/bin/env python3
"""FL1 — Tutorial setup Lead Form untuk LIVE (TikTok screen recording, team training). Funnel 3, TQ1 house style:
top step chip, serif cards with gold italic, glass pills, one-line B/W captions — plus a tutorial camera:
every function that is named gets a zoom (centred, clamped) + gold ring + label. Fast-forward stretches get a badge.
Overlay times are written in SOURCE seconds and mapped to output time through cuts.json.
Run: python3 build_index.py   (needs cuts.json, words.json, assets/video/talk.mp4)"""
import json, html, re, subprocess

cuts = json.load(open("cuts.json")); SEGS = cuts["segments"]; TAIL = 1.6; END = round(cuts["total"] + TAIL, 3)
HOOKN = 3                                        # first 3 segments are the cold-open copy
BODY = SEGS[HOOKN:]
def M(t):                                        # source second -> output second (body)
    for s in BODY:
        if s["a_in"] - 1e-6 <= t <= s["a_out"] + 1e-6: return round(s["t"] + (t - s["a_in"]) / s["speed"], 3)
    nxt = min((s for s in BODY if s["a_in"] > t), key=lambda s: s["a_in"], default=None)
    return round(nxt["t"], 3) if nxt else cuts["total"]
SX, SY, OX = 886 / 288, 1920 / 624, 97          # source px -> canvas px (talk.mp4 = screen 886x1920 at x=97)
CX, CY = 540, 800                                # where a zoom target is brought to

# ---------------- camera keyframes: (out_t, src_x, src_y, scale, label)  label "" = no ring
H = [s["t"] for s in SEGS[:HOOKN]]
CAMK = [(H[0], 272, 55, 1.6, "Tekan ☰"), (H[1], 118, 258, 1.55, "Business Suite"), (H[2], 50, 370, 1.6, "Get leads")]
BK = [(1.1, 144, 312, 1.0, ""), (8.3, 272, 55, 1.6, "Tekan ☰ (kanan atas)"), (9.05, 144, 312, 1.0, ""), (9.6, 118, 258, 1.55, "Business Suite"), (10.45, 144, 312, 1.0, ""),
      (12.6, 50, 370, 1.6, "Get leads"), (14.2, 144, 312, 1.0, ""), (17.9, 265, 50, 1.6, "Tekan +"), (23.0, 144, 312, 1.0, ""),
      (24.4, 143, 154, 1.5, "Form name"), (36.7, 143, 245, 1.45, "Language"), (37.3, 145, 321, 1.45, "Language"), (38.9, 146, 486, 1.45, "Malay (Malaysia)"), (40.0, 145, 321, 1.45, "Melayu ✓"),
      (41.0, 145, 573, 1.55, "Next"), (43.8, 135, 196, 1.5, "Purpose statement"), (63.3, 144, 300, 1.2, ""),
      (66.0, 260, 393, 1.5, "Tick Name je"), (71.0, 260, 244, 1.5, "Tick Name je"), (73.0, 260, 381, 1.5, "Tick Name je"), (74.9, 213, 560, 1.6, "Done"),
      (75.7, 144, 312, 1.0, ""), (79.9, 145, 193, 1.5, "Registered address"), (84.9, 145, 240, 1.3, ""),
      (115.4, 144, 330, 1.3, ""), (116.3, 144, 346, 1.45, "Uploaded by"), (118.3, 150, 563, 1.55, "Pilih URL"),
      (120.2, 144, 312, 1.0, ""), (123.5, 143, 194, 1.5, "Link text"), (156.0, 145, 122, 1.4, ""),
      (158.3, 143, 216, 1.55, "URL"), (159.8, 144, 312, 1.0, ""), (193.6, 100, 285, 1.6, "Link webinar kau"),
      (213.0, 144, 312, 1.0, ""), (216.0, 145, 216, 1.5, "Paste dalam URL"), (218.2, 144, 312, 1.0, ""),
      (230.0, 142, 152, 1.5, "Headline"), (237.3, 144, 312, 1.0, ""), (249.0, 136, 193, 1.5, "Description"),
      (254.6, 40, 228, 1.6, "+ Add"), (256.3, 141, 281, 1.5, "View website"), (259.0, 143, 212, 1.5, "Website URL"),
      (264.7, 143, 231, 1.5, "Website URL"), (268.3, 140, 193, 1.5, "Button text"), (276.4, 144, 312, 1.0, ""),
      (304.4, 185, 389, 1.6, "Confirm"), (306.7, 144, 312, 1.0, ""), (309.3, 50, 244, 1.6, "In review"),
      (314.5, 144, 312, 1.0, ""), (321.2, 144, 300, 1.1, "")]
CAMK += [(M(t), x, y, s, lab) for t, x, y, s, lab in BK]
CAMK.sort(key=lambda k: k[0])
def place(x, y, s):                              # translate so the target sits at (CX,CY), clamped to the frame
    X, Y = OX + x * SX, y * SY
    tx = min(0, max(1080 - 1080 * s, CX - X * s)); ty = min(0, max(1920 - 1920 * s, CY - Y * s))
    return round(tx, 1), round(ty, 1), round(X * s + tx), round(Y * s + ty)

# ---------------- chips / cards / example pills (source seconds unless noted)
CHIPS = [(0.0, "Lead Form · 3 tekan je"), (M(1.1), "01 · Buka Get leads"), (M(24.15), "02 · Nama form & bahasa"),
         (M(42.58), "03 · Purpose statement"), (M(63.3), "04 · Personal info: Name je"), (M(79.78), "05 · Address & email"),
         (M(115.36), "06 · Link text & URL"), (M(221.6), "07 · Final page & butang"), (M(304.4), "08 · Submit & tunggu approve")]
CARDS = [(0.05, H[2] + 0.75, "TUTORIAL LIVE", '3 tekan je → <i>Get leads</i>', ""),
         (M(69.0), M(74.9), "TIP", 'Tick <i>Name</i> je', ""),
         (M(95.0), M(113.0), "BUSINESS EMAIL", 'Isi <i>email</i> yang sama', ""),
         (M(195.94), M(207.52), "FORMAT LINK", 'https://bijakbuatduit.com/<i>TWE-ID kau</i>', "sm"),
         (M(314.76), M(320.0), "LEPAS APPROVE", 'Set di <i>TikTok Studio</i>', ""),
         (M(321.2), END, "HASILNYA", 'Form muncul <i>setiap kali LIVE</i>', "md")]
EX = [(27.6, 36.5, "Contoh: AFFILIATE TELCO"), (49.4, 63.2, "Contoh: SHARING PERCUMA AFFILIATE TELCO"),
      (126.8, 158.2, "Contoh: PILIH SPECIAL SESI TERDEKAT & TEMBUS RUMAH HIJAU"),
      (230.0, 248.9, "Contoh: PILIH SESI SPECIAL ANDA DISINI"), (249.0, 254.5, "Contoh: PASTIKAN PILIH SESI TERDEKAT"),
      (268.3, 304.3, "Contoh: PILIH SPECIAL SESI TERDEKAT")]
EX = [(M(a), M(b), t) for a, b, t in EX]

# ---------------- captions: 3-5 words, one line, B/W (rules.md §12)
words = json.load(open("words.json")); MAXC = 30
def L(ws): return len(" ".join(x["text"] for x in ws))
phr, cur = [], []
for w in words:
    if cur and (w["start"] - cur[-1]["end"] > 0.45 or w["seg"] != cur[-1]["seg"] and w["start"] - cur[-1]["end"] > 0.05): phr.append(cur); cur = []
    cur.append(w)
    if re.search(r"[.?!,]$", w["raw"]) or w.get("segend"): phr.append(cur); cur = []
if cur: phr.append(cur)
g = []
for p in phr:
    if g and (len(p) < 3 or len(g[-1]) < 3) and len(g[-1]) + len(p) <= 5 and L(g[-1] + p) <= MAXC and p[0]["start"] - g[-1][-1]["end"] < 0.4: g[-1] = g[-1] + p
    else: g.append(p)
chunks = []
for p in g:
    k = 1
    while True:
        n = len(p); size = [n // k + (1 if i < n % k else 0) for i in range(k)]; parts, i0 = [], 0
        for sz in size: parts.append(p[i0:i0 + sz]); i0 += sz
        if all(len(x) <= 5 and L(x) <= MAXC for x in parts) or k >= n: break
        k += 1
    chunks += parts
CAP = []
for i, c in enumerate(chunks):
    a = c[0]["start"]; nxt = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else END
    t_ = " ".join(x["text"] for x in c); t_ = t_[:1].upper() + t_[1:]
    CAP.append((round(a, 3), round(max(min(nxt, c[-1]["end"] + 0.5), a + 0.4), 3), t_))

# ---------------- emit
body, js, cam = [], [], []
def ring_at(t):                                  # active ring (screen y) at output time t
    cur = None
    for k in CAMK:
        if k[0] <= t + 0.01: cur = k
    if not cur or not cur[4]: return None
    return place(cur[1], cur[2], cur[3])[3]
prev = None; rings = []
for n, (t, x, y, s, lab) in enumerate(CAMK):
    tx, ty, rx, ry = place(x, y, s)
    if prev is None: cam.append(f'tl.set("#zoom", {{x:{tx}, y:{ty}, scale:{s}}}, 0);')
    elif (tx, ty, s) != prev: cam.append(f'tl.to("#zoom", {{x:{tx}, y:{ty}, scale:{s}, duration:0.5, ease:"power2.inOut"}}, {round(t, 3)});')
    prev = (tx, ty, s)
    if lab:
        b = CAMK[n + 1][0] if n + 1 < len(CAMK) else END
        if b - t < 0.5: continue
        r = 70
        rid = f"ring{n}"; rings.append((rid, t))
        lt = ry + r + 22 if ry < 1150 else ry - r - 92
        body.append(f'<div class="ring clip" id="{rid}" data-start="{round(t + 0.35, 3)}" data-duration="{round(b - t - 0.35, 3)}" data-track-index="7" style="left:{rx - r}px; top:{ry - r}px; width:{2 * r}px; height:{2 * r}px"></div>')
        body.append(f'<div class="tag clip" id="{rid}t" data-start="{round(t + 0.4, 3)}" data-duration="{round(b - t - 0.4, 3)}" data-track-index="7" style="top:{lt}px; left:{min(max(rx, 210), 870)}px">{html.escape(lab)}</div>')
        js.append(f'tl.fromTo("#{rid}", {{opacity:0, scale:1.6}}, {{opacity:1, scale:1, duration:0.35, ease:"back.out(2)"}}, {round(t + 0.35, 3)});')
        js.append(f'tl.fromTo("#{rid}", {{boxShadow:"0 0 0 0 rgba(215,180,106,.55)"}}, {{boxShadow:"0 0 0 26px rgba(215,180,106,0)", duration:1.1, repeat:{max(0, int((b - t - 0.8) / 1.1))}, ease:"sine.out"}}, {round(t + 0.7, 3)});')
        js.append(f'tl.fromTo("#{rid}t", {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.3, ease:"power3.out"}}, {round(t + 0.4, 3)});')
for n, (a, lab) in enumerate(CHIPS):
    b = CHIPS[n + 1][0] if n + 1 < len(CHIPS) else END
    body.append(f'<div class="chip clip" id="chip{n}" data-start="{round(a, 3)}" data-duration="{round(b - a, 3)}" data-track-index="8"><span class="ic"></span>{html.escape(lab)}</div>')
    js.append(f'tl.fromTo("#chip{n}", {{opacity:0, y:-14}}, {{opacity:1, y:0, duration:0.35, ease:"power3.out"}}, {round(a, 3)});')
for n, (a, b, lab, ttl, cls) in enumerate(CARDS):
    a, b = round(a, 3), round(b, 3)
    body.append(f'<div class="card clip {cls}" id="card{n}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="9"><div class="lab">{lab}</div><div class="ttl">{ttl}</div></div>')
    js.append(f'tl.fromTo("#card{n}", {{opacity:0, y:30, scale:0.97}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"power3.out"}}, {a});')
    js.append(f'tl.fromTo("#card{n} i", {{opacity:0, x:-10}}, {{opacity:1, x:0, duration:0.4, ease:"power2.out"}}, {round(a + 0.25, 3)});')
    if b < END: js.append(f'tl.to("#card{n}", {{opacity:0, y:-10, duration:0.25, ease:"power2.in"}}, {round(b - 0.25, 3)});')
for n, (a, b, txt) in enumerate(EX):
    body.append(f'<div class="ex clip" id="ex{n}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="10">{html.escape(txt)}</div>')
    js.append(f'tl.fromTo("#ex{n}", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.3, ease:"power3.out"}}, {a});')
    js.append(f'tl.to("#ex{n}", {{opacity:0, duration:0.2}}, {round(b - 0.2, 3)});')
for n, s in enumerate(SEGS):                     # fast-forward badge
    if s["speed"] >= 2.5 and s["dur"] >= 0.9:
        body.append(f'<div class="ff clip" id="ff{n}" data-start="{s["t"]}" data-duration="{s["dur"]}" data-track-index="6">⏩ {s["speed"]:g}×</div>')
        js.append(f'tl.fromTo("#ff{n}", {{opacity:0}}, {{opacity:1, duration:0.2}}, {s["t"]});')
for n, (a, b, txt) in enumerate(CAP):
    low = [ring_at(a)] + [place(k[1], k[2], k[3])[3] for k in CAMK if a <= k[0] + 0.4 <= b and k[4]]
    top = 1190 if any(r_ and r_ > 1250 for r_ in low) else 1470
    if any(e[0] - 0.1 <= a <= e[1] for e in EX) and top == 1470: top = 1490
    body.append(f'<div class="cap clip" id="cap{n}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="11" style="top:{top}px"><span>{html.escape(txt)}</span></div>')
    js.append(f'tl.fromTo("#cap{n}", {{opacity:0, y:6}}, {{opacity:1, y:0, duration:0.12, ease:"power1.out"}}, {a});')
fx = [f'tl.fromTo("#flash", {{opacity:0}}, {{opacity:0.55, duration:0.06, immediateRender:false}}, {round(H[0] + 0.02, 3)}).to("#flash", {{opacity:0, duration:0.25}}, {round(H[0] + 0.08, 3)});',
      f'tl.fromTo("#flash", {{opacity:0}}, {{opacity:0.5, duration:0.06, immediateRender:false}}, {round(SEGS[HOOKN]["t"], 3)}).to("#flash", {{opacity:0, duration:0.3}}, {round(SEGS[HOOKN]["t"] + 0.06, 3)});']

# ---------------- audio (mood: yakin — acoustic, clicks, soft whoosh)
AUD = []
def sfx(i, t, f, d, v): AUD.append(f'<audio id="sfx-{i}" class="clip" data-start="{round(t, 3)}" data-duration="{d}" data-track-index="{20 + len(AUD)}" src="assets/sfx/{f}.mp3" data-volume="{v}"></audio>')
sfx("hook", 0.0, "whoosh-cinematic", 1.2, 0.13)
sfx("hook-ping", H[2] + 0.3, "chime", 2.5, 0.12)
sfx("intro", SEGS[HOOKN]["t"], "whoosh", 0.57, 0.15)
for n, (a, lab) in enumerate(CHIPS[2:], 2): sfx(f"chip{n}", a, "whoosh-short", 0.57, 0.14)
for n, (a, b, lab, ttl, cls) in enumerate(CARDS[1:], 1): sfx(f"card{n}", a, "pop", 0.72, 0.13)
last = -9
for rid, t in rings:
    if t - last > 0.6: sfx(rid, t + 0.35, "click-soft", 0.37, 0.3); last = t
sfx("end", M(321.2), "sparkle", 1.5, 0.12)
FFS = [(s["t"], s["t"] + s["dur"]) for s in SEGS if s["mute"]]
pts = [(0, 0.0), (0.3, 0.07)]
for a, b in FFS:
    if b - a > 1.5: pts += [(a + 0.05, 0.07), (a + 0.4, 0.16), (b - 0.35, 0.16), (b, 0.07)]
pts += [(END - 1.2, 0.09), (END, 0.0)]
pts = sorted(dict(pts).items())
lane = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": round(t, 3), "v": v} for t, v in pts]}]}).replace('"', "&quot;")
MUS = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "assets/music/lucky-acoustic.mp3"], capture_output=True, text=True).stdout)
VOICE = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "assets/video/voice.m4a"], capture_output=True, text=True).stdout), 3)
music = []; t0 = 0.0; k = 0
while t0 < END:                                  # loop the track to cover the whole tutorial
    d = round(min(MUS - 0.5, END - t0), 3)
    music.append(f'<audio id="music{k}" class="clip" data-start="{round(t0, 3)}" data-duration="{d}" data-track-index="{2 + k}" src="assets/music/lucky-acoustic.mp3" data-volume="1" data-fade-in="{0.6 if k else 0}" data-fade-out="{1.2}" data-automation="{lane}"></audio>')
    if t0 + d >= END - 0.01: break
    t0 += d - 1.0; k += 1
NL = "\n      "
out = f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>FL1 - Tutorial Lead Form untuk LIVE</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family:"Inter"; src:url("assets/fonts/inter.woff2") format("woff2"); font-weight:100 900; }}
      @font-face {{ font-family:"Playfair Display"; src:url("assets/fonts/playfair.woff2") format("woff2"); font-weight:400 900; }}
      @font-face {{ font-family:"Playfair Display"; src:url("assets/fonts/playfair-italic.woff2") format("woff2"); font-weight:400 900; font-style:italic; }}
      :root {{ --glass: rgba(18,18,20,.74); --line: rgba(255,255,255,.14); --gold: #D7B46A; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#101012; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter", sans-serif; }}
      #cam {{ position:absolute; inset:0; z-index:1; overflow:hidden; }}
      #zoom {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:0 0; }}
      #zoom video {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
      #flash {{ position:absolute; inset:0; z-index:5; background:#fff; opacity:0; pointer-events:none; }}
      #topshade {{ position:absolute; left:0; right:0; top:0; height:330px; z-index:3; pointer-events:none;
        background:linear-gradient(180deg, rgba(0,0,0,.45) 0%, rgba(0,0,0,.18) 60%, rgba(0,0,0,0) 100%); }}
      .ring {{ position:absolute; z-index:6; border-radius:50%; border:6px solid var(--gold); background:rgba(215,180,106,.10); }}
      .tag {{ position:absolute; z-index:7; transform:translateX(-50%); white-space:nowrap; padding:12px 22px; border-radius:14px;
        background:var(--gold); color:#101012; font-weight:800; font-size:34px; box-shadow:0 10px 30px rgba(0,0,0,.35); }}
      .chip {{ position:absolute; left:50%; top:200px; transform:translateX(-50%); z-index:12; white-space:nowrap;
        display:flex; align-items:center; gap:12px; padding:13px 26px 13px 18px; border-radius:999px;
        background:var(--glass); border:1px solid var(--line); color:#fff; font-weight:600; font-size:30px; letter-spacing:.2px;
        backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px); box-shadow:0 10px 30px rgba(0,0,0,.25); }}
      .chip .ic {{ width:14px; height:14px; border-radius:50%; background:var(--gold); box-shadow:0 0 0 4px rgba(215,180,106,.22); }}
      .ff {{ position:absolute; right:48px; top:290px; z-index:12; padding:8px 18px; border-radius:12px; background:rgba(10,10,12,.7);
        border:1px solid var(--line); color:#fff; font-weight:700; font-size:28px; }}
      .card {{ position:absolute; left:50%; top:1130px; transform:translateX(-50%); z-index:13; text-align:center; white-space:nowrap;
        padding:26px 52px 30px; border-radius:26px; background:var(--glass); border:1px solid var(--line);
        backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px); box-shadow:0 24px 60px rgba(0,0,0,.35); }}
      .card .lab {{ color:var(--gold); font-weight:700; font-size:28px; letter-spacing:7px; margin-bottom:6px; }}
      .card .ttl {{ color:#fff; font-family:"Playfair Display", serif; font-weight:700; font-size:74px; line-height:1.05; }}
      .card.md .ttl {{ font-size:62px; }}
      .card.sm {{ top:1150px; }}
      .card.sm .ttl {{ font-family:"Inter", sans-serif; font-weight:700; font-size:40px; }}
      .card .ttl i {{ display:inline-block; color:var(--gold); font-style:italic; font-weight:600; }}
      .card.sm .ttl i {{ font-style:normal; font-weight:800; }}
      .ex {{ position:absolute; left:50%; top:1390px; transform:translateX(-50%); z-index:13; white-space:nowrap; padding:12px 22px;
        border-radius:14px; background:var(--glass); border:1px solid rgba(215,180,106,.6); color:#fff; font-weight:700; font-size:30px; }}
      .cap {{ position:absolute; left:0; right:0; z-index:15; text-align:center; white-space:nowrap; }}
      .cap span {{ display:inline-block; padding:10px 24px 12px; border-radius:14px; background:rgba(10,10,12,.66);
        color:#fff; font-weight:800; font-size:46px; letter-spacing:.2px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
      <div id="cam"><div id="zoom">
        <video id="talk" class="clip" data-start="0" data-duration="{END}" data-track-index="0" src="assets/video/talk.mp4" muted playsinline></video>
      </div></div>
      <div id="topshade" data-layout-ignore></div>
      <div id="flash" data-layout-ignore></div>
      {NL.join(body)}
      <audio id="voice" class="clip" data-start="0" data-duration="{VOICE}" data-track-index="1" src="assets/video/voice.m4a" data-volume="1"></audio>
      {NL.join(music)}
      {NL.join(AUD)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {NL.join(cam)}
      {NL.join(fx)}
      {NL.join(js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open("index.html", "w").write(out)
print("end", END, "| captions", len(CAP), "| rings", len(rings), "| sfx", len(AUD), "| music parts", len(music))
print("max caption chars", max(len(c[2]) for c in CAP))
