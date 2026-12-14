#!/usr/bin/env python3
"""SA1 — Sistem auto (dashboard walkthrough, phone filming a monitor). Funnel 2 in the TQ1 house style
(top chip, serif title cards with gold italic, glass pills, one-line B/W captions). Builds index.html.
Run: python3 build_index.py   (needs cuts.json, words.json; assets/video/talk.mp4 is privacy-blurred)"""
import json, html, re

cuts = json.load(open("cuts.json"))
SEGS = cuts["segments"]; SP = cuts["speed"]; TAIL = 1.4; END = round(cuts["total"] + TAIL, 3)   # outro hold (last frame frozen)
TOP = -27                       # talk.mp4 is 1080x1974; centre crop into 1920

# ---------------- overlays (OUTPUT seconds)
CHIPS = [(0.0, "Tak payah risau"), (2.58, "Sistem auto · cara ia bantu kau"), (5.75, "01 · Group support"),
         (12.28, "02 · Tugasan harian"), (20.88, "03 · Fokus utama setiap hari"), (36.01, "04 · Pantau prospek"),
         (43.98, "Ada soalan? Tanya saya")]
CARDS = [(0.05, 2.5, "TAK PAYAH RISAU", 'Sistem yang <i>buat kerja</i>'),
         (9.75, 11.6, "SUPPORT GROUP", 'Income <i>4 angka</i> ke atas'),
         (17.55, 19.9, "TUGASAN", 'Upload story <i>40 hari</i>'),
         (33.5, 35.95, "TAK PAYAH RISAU", 'Sistem <i>handle</i>'),
         (44.0, END, "ADA SOALAN?", 'Tanya di <i>komen</i>')]
# pill groups: ((start, end), [(t, text, mark)], top)
PILLS = [((6.3, 10.85), [(6.4, "Group WhatsApp", ""), (7.3, "Channel Telegram", "")], 1100),
         ((10.9, 12.25), [(10.95, "Soalan dijawab cepat", "v")], 1100),
         ((14.0, 16.3), [(14.1, "Ikut senarai tugasan", "v")], 1100),
         ((21.0, 26.4), [(22.15, "1 · Kongsi link webinar", ""), (24.3, "Fokus setiap hari", "v")], 760),
         ((26.5, 33.4), [(26.9, "2 · Follow up & beli simkad", ""), (27.5, "3 · Activate SIM card", ""), (28.1, "4 · Training wajib attend", ""), (29.8, "Sistem bantu handle", "v")], 700),
         ((37.0, 43.95), [(38.5, "Berapa daftar", "v"), (39.6, "Berapa hadir", "v"), (40.5, "Berapa beli", "v"), (42.1, "Notification masuk apps", "v")], 640)]
# camera: (t_in, t_out, origin_x, origin_y (screen px), scale)
ZOOM = [(0.0, 2.5, 540, 720, 1.14), (5.85, 9.6, 540, 640, 1.22), (12.4, 15.9, 540, 900, 1.12),
        (21.0, 23.05, 540, 1250, 1.18), (26.55, 28.5, 540, 1250, 1.15), (37.1, 40.95, 600, 1150, 1.2)]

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
    if re.search(r"[.?!,]$", w["raw"]) or w.get("segend"): phr.append(cur); cur = []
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
    t_ = " ".join(x["text"] for x in c)
    if c[0].get("segstart"): t_ = t_[:1].upper() + t_[1:]
    CAP.append((round(a, 3), round(max(b, a + 0.4), 3), t_))

# a dangling connector ("if", "and") at the end of a line moves to the next line
for i in range(len(CAP) - 1):
    a, b_, t_ = CAP[i]; w = t_.split()
    if len(w) > 2 and w[-1].lower() in ("if", "and", "dan"):
        CAP[i] = (a, b_, " ".join(w[:-1])); n_ = CAP[i + 1]; CAP[i + 1] = (n_[0], n_[1], w[-1][:1].upper() + w[-1][1:] + " " + n_[2][:1].lower() + n_[2][1:])
i = 0
while i < len(CAP) - 1:                       # "Yang nombor 2, 3," + "4 ni" -> one line
    a, b_, t_ = CAP[i]; n_ = CAP[i + 1]
    if t_.endswith(",") and len((t_ + " " + n_[2]).split()) <= 5 and len(t_ + " " + n_[2]) <= 30:
        CAP[i] = (a, n_[1], t_ + " " + n_[2]); del CAP[i + 1]
    else: i += 1
CAP[1] = (CAP[1][0], CAP[1][1], CAP[1][2]); CAP = [(a, b_, t_[:1].upper() + t_[1:]) if a >= 2.5 and a < 2.7 else (a, b_, t_) for a, b_, t_ in CAP]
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
for gi, ((ga, gb), items, ptop) in enumerate(PILLS):
    for j, (t, txt, mk) in enumerate(items):
        mark = {"x": '<span class="mk x">✕</span>', "v": '<span class="mk v">✓</span>', "": ""}[mk]
        pid = f"pill{gi}_{j}"; pills.append((pid, t))
        body.append(f'<div class="pill clip" id="{pid}" data-start="{t}" data-duration="{round(gb - t, 3)}" data-track-index="10" style="top:{ptop + j * 76}px">{html.escape(txt)}{mark}</div>')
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
# lega: warm glow on the hook relief + on "tak payah risau" when it returns; flash kept off (no terkejut beat)
fx = ['tl.fromTo("#fx-glow", {opacity:0}, {opacity:0.7, duration:0.5, ease:"sine.out", immediateRender:false}, 0.1).to("#fx-glow", {opacity:0, duration:1.2, ease:"sine.in"}, 1.4);',
      'tl.fromTo("#fx-glow", {opacity:0}, {opacity:0.7, duration:0.5, ease:"sine.out", immediateRender:false}, 33.5).to("#fx-glow", {opacity:0, duration:1.2, ease:"sine.in"}, 34.8);']

# ---------------- audio
AUD = []
def sfx(i, t, f, d, v):
    AUD.append(f'<audio id="sfx-{i}" class="clip" data-start="{round(t, 3)}" data-duration="{d}" data-track-index="{20 + len(AUD)}" src="assets/sfx/{f}.mp3" data-volume="{v}"></audio>')
sfx("hook-whoosh", 0.0, "whoosh-cinematic", 1.2, 0.14)
sfx("hook-chime", 0.15, "chime", 2.5, 0.14)
sfx("hook-cut", 2.45, "whoosh", 0.57, 0.15)
for n, a, b, lab in chips[1:]:
    if n != 1: sfx(f"chip{n}", a, "whoosh-short", 0.57, 0.14)
for n, (a, b, lab, ttl) in enumerate(CARDS[1:], 1): sfx(f"card{n}", a, "pop", 0.72, 0.13)
for pid, t in pills: sfx(pid, t, "click-soft", 0.37, 0.28)
sfx("lega", 33.5, "chime", 2.5, 0.13)
sfx("notif", 41.05, "notification", 1.0, 0.2)
sfx("end", 44.0, "sparkle", 1.5, 0.12)
pts = [(0, 0.0), (0.3, 0.06), (2.5, 0.12), (END - 1.2, 0.12), (END, 0.0)]
lane = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": round(t, 3), "v": v} for t, v in pts]}]}).replace('"', "&quot;")

import subprocess
VOICE = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "assets/video/voice.m4a"], capture_output=True, text=True).stdout), 3)
NL = "\n      "
out = f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>SA1 - Sistem auto</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family:"Inter"; src:url("assets/fonts/inter.woff2") format("woff2"); font-weight:100 900; }}
      @font-face {{ font-family:"Playfair Display"; src:url("assets/fonts/playfair.woff2") format("woff2"); font-weight:400 900; }}
      @font-face {{ font-family:"Playfair Display"; src:url("assets/fonts/playfair-italic.woff2") format("woff2"); font-weight:400 900; font-style:italic; }}
      :root {{ --glass: rgba(18,18,20,.72); --line: rgba(255,255,255,.14); --gold: #D7B46A; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#101012; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter", sans-serif; }}
      #cam {{ position:absolute; left:0; top:{TOP}px; width:1080px; height:1974px; z-index:1; }}
      #zoom {{ position:absolute; inset:0; }}
      #cam video {{ position:absolute; left:0; top:0; width:1080px; height:1974px; }}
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
      .cap {{ position:absolute; left:0; right:0; top:1470px; z-index:15; text-align:center; white-space:nowrap; }}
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
      <audio id="music" class="clip" data-start="0" data-duration="{END}" data-media-start="14" data-track-index="2" src="assets/music/lofy.mp3" data-volume="1" data-fade-out="1.2" data-automation="{lane}"></audio>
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
