#!/usr/bin/env python3
"""TW1 — Cara top up & subscribe OG35 (tone wow). Screen-recording tutorial in the TQ1 house style
(top chip, serif title cards with gold italic, glass pills, one-line B/W captions). Builds index.html.
Run: python3 build_index.py   (needs cuts.json, words.json; assets/video/talk.mp4 is privacy-blurred)"""
import json, html, re

cuts = json.load(open("cuts.json"))
SEGS = cuts["segments"]; SP = cuts["speed"]; TAIL = 1.4; END = round(cuts["total"] + TAIL, 3)   # outro hold (last frame frozen)
TOP = -213                      # talk.mp4 is 1080x2346; centre crop into 1920

# ---------------- overlays (OUTPUT seconds)
CHIPS = [(0.0, "Tip penting"), (2.3, "Cara subscribe OG35 · tone wow"), (12.45, "01 · Top up RM35"),
         (15.88, "02 · Bayar guna FPX"), (20.95, "03 · Pilih bank"), (24.93, "04 · Tunggu mesej berjaya"),
         (30.48, "05 · Baru subscribe"), (36.9, "Ada soalan? Tanya saya")]
CARDS = [(0.05, 2.25, "TIP PENTING", 'Top up dulu, <i>baru</i> subscribe'),
         (6.7, 8.45, "PALING RAMAI GUNA", 'OG35 <span class="dot">·</span> <i>250GB</i>'),
         (11.6, 12.45, "CARANYA", '<i>Mudah</i> je'),
         (36.95, END, "ADA SOALAN?", 'Tanya di <i>komen</i>')]
# pill groups: ((start, end), [(t, text, mark)])
PILLS = [((9.15, 11.6), [(9.2, "Top up RM35", ""), (10.65, "Subscribe OG35", "")]),
         ((17.7, 19.35), [(17.75, "FPX · online banking", "v"), (18.2, "Terus ke bank", "")]),
         ((25.0, 30.45), [(27.2, "Mesej berjaya", "v"), (28.5, "Mesej telefon", "v"), (29.4, "Email", "v")]),
         ((30.5, 32.75), [(30.55, "1 · Top up dulu", "v"), (31.35, "2 · Baru subscribe", "v")])]
# camera: (t_in, t_out, origin_x, origin_y (screen px), scale)
ZOOM = [(0.0, 0.72, 540, 1060, 1.16), (4.55, 8.4, 540, 1180, 1.26), (12.55, 13.4, 840, 490, 1.2),
        (13.9, 15.8, 880, 880, 1.24), (16.25, 17.65, 540, 1470, 1.18), (35.05, 36.3, 300, 1000, 1.3)]

# ---------------- captions (rules.md §12): 3-5 words, ONE line, B/W, fixed at chest height
words = json.load(open("words.json"))
MAXC = 30
def L(ws): return len(" ".join(x["text"] for x in ws))
phr, cur = [], []
for w in words:
    seg_end = cur and w["seg"] != cur[-1]["seg"] and re.search(r"[.?!]\s*(\(.*\))?$", SEGS[cur[-1]["seg"]]["label"].split(":")[-1].strip())
    if cur and (w["start"] - cur[-1]["end"] > 0.45 or seg_end):
        phr.append(cur); cur = []
        if seg_end: w["brk"] = True
    cur.append(w)
    if re.search(r"[.?!,]$", w["raw"]): phr.append(cur); cur = []
if cur: phr.append(cur)
g = []
for p in phr:
    if g and not p[0].get("brk") and not (p[0]["seg"] != g[-1][-1]["seg"] and re.search(r"[.?!]$", g[-1][-1]["raw"])) and (len(p) < 3 or len(g[-1]) < 3) and len(g[-1]) + len(p) <= 5 and L(g[-1] + p) <= MAXC and p[0]["start"] - g[-1][-1]["end"] < 0.6:
        g[-1] = g[-1] + p
    else:
        g.append(p)
chunks = []
for p in g:
    k = 1
    while True:
        n = len(p); size = [n // k + (1 if i < n % k else 0) for i in range(k)]
        parts, i0 = [], 0
        for sz in size: parts.append(p[i0:i0 + sz]); i0 += sz
        if all(len(x) <= 5 and L(x) <= MAXC for x in parts) or k >= n: break
        k += 1
    chunks += parts
CAP = []
for i, c in enumerate(chunks):
    a = c[0]["start"]; nxt = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else END
    b = min(nxt, c[-1]["end"] + 0.5)
    CAP.append((round(a, 3), round(max(b, a + 0.4), 3), " ".join(x["text"] for x in c)))

# ---------------- emit
body, js = [], []
chips = []
for n, (a, lab) in enumerate(CHIPS):
    b = CHIPS[n + 1][0] if n + 1 < len(CHIPS) else END
    chips.append((n, a, b, lab))
    body.append(f'<div class="chip clip" id="chip{n}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="8"><span class="ic"></span>{html.escape(lab)}</div>')
    js.append(f'tl.fromTo("#chip{n}", {{opacity:0, y:-14}}, {{opacity:1, y:0, duration:0.35, ease:"power3.out"}}, {a});')
for n, (a, b, lab, ttl) in enumerate(CARDS):
    a, b = round(a, 3), round(b, 3)
    body.append(f'<div class="card clip" id="card{n}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="9"><div class="lab">{lab}</div><div class="ttl">{ttl}</div></div>')
    js.append(f'tl.fromTo("#card{n}", {{opacity:0, y:30, scale:0.97}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"power3.out"}}, {a});')
    if "<i>" in ttl: js.append(f'tl.fromTo("#card{n} i", {{opacity:0, x:-10}}, {{opacity:1, x:0, duration:0.4, ease:"power2.out"}}, {round(a + 0.25, 3)});')
    if b < END: js.append(f'tl.to("#card{n}", {{opacity:0, y:-10, duration:0.25, ease:"power2.in"}}, {round(b - 0.25, 3)});')
pills = []
for gi, ((ga, gb), items) in enumerate(PILLS):
    for j, (t, txt, mk) in enumerate(items):
        mark = {"x": '<span class="mk x">✕</span>', "v": '<span class="mk v">✓</span>', "": ""}[mk]
        pid = f"pill{gi}_{j}"; pills.append((pid, t))
        body.append(f'<div class="pill clip" id="{pid}" data-start="{t}" data-duration="{round(gb - t, 3)}" data-track-index="10" style="top:{960 + j * 76}px">{html.escape(txt)}{mark}</div>')
        js.append(f'tl.fromTo("#{pid}", {{opacity:0, x:-24}}, {{opacity:1, x:0, duration:0.3, ease:"power3.out"}}, {t});')
        js.append(f'tl.to("#{pid}", {{opacity:0, duration:0.2}}, {round(gb - 0.2, 3)});')
for n, (a, b, txt) in enumerate(CAP):
    body.append(f'<div class="cap clip" id="cap{n}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="11"><span>{html.escape(txt)}</span></div>')
    js.append(f'tl.fromTo("#cap{n}", {{opacity:0, y:6}}, {{opacity:1, y:0, duration:0.12, ease:"power1.out"}}, {a});')

cam = []
for a, b, ox, oy, s in ZOOM:
    cam.append(f'tl.set("#zoom", {{transformOrigin:"{ox}px {oy - TOP}px"}}, {a});')
    if a == 0.0:
        cam.append(f'tl.fromTo("#zoom", {{scale:{s + 0.12}}}, {{scale:{s}, duration:0.35, ease:"power3.out"}}, 0);')
    else:
        cam.append(f'tl.fromTo("#zoom", {{scale:1}}, {{scale:{s}, duration:0.45, ease:"power2.inOut", immediateRender:false}}, {a});')
    cam.append(f'tl.to("#zoom", {{scale:1, duration:{0.15 if a == 0.0 else 0.35}, ease:"power2.inOut"}}, {round(b - (0.15 if a == 0.0 else 0.35), 3)});')
cam.append('tl.set("#zoom", {transformOrigin:"540px 1173px"}, 0.73);')
cam.append('tl.fromTo("#zoom", {scale:1}, {scale:1.05, duration:1.5, ease:"none", immediateRender:false}, 0.74);')
cam.append('tl.to("#zoom", {scale:1, duration:0.01}, 2.29);')
# hook flash (terkejut: white flash 2 frames) + end soft glow
fx = ['tl.fromTo("#flash", {opacity:0.85}, {opacity:0, duration:0.12, ease:"none", immediateRender:false}, 0.72);',
      'tl.fromTo("#fx-glow", {opacity:0}, {opacity:0.8, duration:0.4, ease:"sine.out", immediateRender:false}, 30.5).to("#fx-glow", {opacity:0, duration:1.2, ease:"sine.in"}, 31.6);']

# ---------------- audio
AUD = []
def sfx(i, t, f, d, v):
    AUD.append(f'<audio id="sfx-{i}" class="clip" data-start="{round(t, 3)}" data-duration="{d}" data-track-index="{20 + len(AUD)}" src="assets/sfx/{f}.mp3" data-volume="{v}"></audio>')
sfx("hook-whoosh", 0.0, "whoosh-short", 0.57, 0.18)
sfx("hook-hit", 0.04, "impact-bass-1", 2.1, 0.24)
sfx("hook-cut", 0.70, "whoosh", 0.57, 0.16)
for n, a, b, lab in chips[1:]:
    if n != 1: sfx(f"chip{n}", a, "whoosh-short", 0.57, 0.15)
for n, (a, b, lab, ttl) in enumerate(CARDS[1:], 1): sfx(f"card{n}", a, "pop", 0.72, 0.14)
for pid, t in pills: sfx(pid, t, "click-soft", 0.37, 0.3)
for a, b, ox, oy, s in ZOOM[2:5]: sfx(f"tap{a}", a + 0.35, "click", 0.3, 0.18)
sfx("notif", 27.15, "notification", 1.0, 0.22)
sfx("lega", 30.5, "chime", 2.5, 0.16)
sfx("end", 36.95, "sparkle", 1.5, 0.12)
pts = [(0, 0.0), (0.72, 0.0), (1.4, 0.11), (END - 1.2, 0.11), (END, 0.0)]
lane = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": round(t, 3), "v": v} for t, v in pts]}]}).replace('"', "&quot;")

import subprocess
VOICE = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "assets/video/voice.m4a"], capture_output=True, text=True).stdout), 3)
NL = "\n      "
out = f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>TW1 - Cara top up &amp; subscribe OG35</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family:"Inter"; src:url("assets/fonts/inter.woff2") format("woff2"); font-weight:100 900; }}
      @font-face {{ font-family:"Playfair Display"; src:url("assets/fonts/playfair.woff2") format("woff2"); font-weight:400 900; }}
      @font-face {{ font-family:"Playfair Display"; src:url("assets/fonts/playfair-italic.woff2") format("woff2"); font-weight:400 900; font-style:italic; }}
      :root {{ --glass: rgba(18,18,20,.72); --line: rgba(255,255,255,.14); --gold: #D7B46A; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#101012; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter", sans-serif; }}
      #cam {{ position:absolute; left:0; top:{TOP}px; width:1080px; height:2346px; z-index:1; }}
      #zoom {{ position:absolute; inset:0; }}
      #cam video {{ position:absolute; left:0; top:0; width:1080px; height:2346px; }}
      #flash {{ position:absolute; inset:0; z-index:5; background:#fff; opacity:0; pointer-events:none; }}
      #fx-glow {{ position:absolute; inset:0; z-index:2; pointer-events:none; opacity:0; mix-blend-mode:soft-light;
        background:radial-gradient(ellipse at 50% 45%, rgba(255,214,150,.75) 0%, rgba(215,180,106,.25) 45%, rgba(215,180,106,0) 75%); }}
      #topshade {{ position:absolute; left:0; right:0; top:0; height:330px; z-index:3; pointer-events:none;
        background:linear-gradient(180deg, rgba(0,0,0,.42) 0%, rgba(0,0,0,.18) 60%, rgba(0,0,0,0) 100%); }}
      .chip {{ position:absolute; left:50%; top:200px; transform:translateX(-50%); z-index:12; white-space:nowrap;
        display:flex; align-items:center; gap:12px; padding:13px 26px 13px 18px; border-radius:999px;
        background:var(--glass); border:1px solid var(--line); color:#fff; font-weight:600; font-size:28px; letter-spacing:.2px;
        backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px); box-shadow:0 10px 30px rgba(0,0,0,.25); }}
      .chip .ic {{ width:14px; height:14px; border-radius:50%; background:var(--gold); box-shadow:0 0 0 4px rgba(215,180,106,.22); }}
      .card {{ position:absolute; left:50%; top:700px; transform:translateX(-50%); z-index:13; text-align:center; white-space:nowrap;
        padding:26px 56px 30px; border-radius:26px; background:var(--glass); border:1px solid var(--line);
        backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px); box-shadow:0 24px 60px rgba(0,0,0,.35); }}
      .card .lab {{ color:var(--gold); font-weight:700; font-size:28px; letter-spacing:7px; margin-bottom:6px; }}
      .card .ttl {{ color:#fff; font-family:"Playfair Display", serif; font-weight:700; font-size:76px; line-height:1.05; }}
      .card .ttl i {{ display:inline-block; color:var(--gold); font-style:italic; font-weight:600; }}
      .card .dot {{ color:rgba(255,255,255,.55); }}
      .pill {{ position:absolute; left:64px; z-index:13; white-space:nowrap; display:flex; align-items:center; gap:14px;
        padding:14px 24px; border-radius:16px; background:var(--glass); border:1px solid var(--line); color:#fff;
        font-weight:600; font-size:30px; backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px); box-shadow:0 10px 30px rgba(0,0,0,.25); }}
      .pill .mk {{ font-size:24px; font-weight:800; width:34px; height:34px; border-radius:50%; display:flex; align-items:center; justify-content:center; }}
      .pill .mk.v {{ color:#101012; background:var(--gold); }}
      .pill .mk.x {{ color:#fff; background:rgba(255,255,255,.18); }}
      .cap {{ position:absolute; left:0; right:0; top:1300px; z-index:15; text-align:center; white-space:nowrap; }}
      .cap span {{ display:inline-block; padding:10px 24px 12px; border-radius:14px; background:rgba(10,10,12,.62);
        color:#fff; font-weight:800; font-size:46px; letter-spacing:.2px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
      <div id="cam"><div id="zoom">
        <video id="talk" class="clip" data-start="0" data-duration="{END}" data-track-index="0" src="assets/video/talk.mp4" muted playsinline></video>
      </div></div>
      <div id="fx-glow" data-layout-ignore></div>
      <div id="topshade" data-layout-ignore></div>
      <div id="flash" data-layout-ignore></div>
      {NL.join(body)}
      <audio id="voice" class="clip" data-start="0" data-duration="{VOICE}" data-track-index="1" src="assets/video/voice.m4a" data-volume="1"></audio>
      <audio id="music" class="clip" data-start="0" data-duration="{END}" data-media-start="15" data-track-index="2" src="assets/music/lucky-acoustic.mp3" data-volume="1" data-fade-out="1.2" data-automation="{lane}"></audio>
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
print("end", END, "| captions", len(CAP), "| sfx", len(AUD))
print("caption word counts:", {n: sum(1 for c in CAP if len(c[2].split()) == n) for n in range(1, 8)}, "max chars", max(len(c[2]) for c in CAP))
for c in CAP: print(c)
