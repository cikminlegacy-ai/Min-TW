"""Privacy blur: dense OCR samples (0.1 s) + per-frame scroll tracking (phase correlation) so moving text stays covered."""
import cv2, json, re, subprocess, sys, glob, numpy as np
SRC, OUT = sys.argv[1], sys.argv[2]; OCRS = sys.argv[3:]
S = {}
for f in OCRS:
    for k, v in json.load(open(f)).items(): S[round(float(k), 1)] = [b[:4] for b in v if not re.search(r'RHB|maybank', b[4], re.I)]
# OCR can't read text under dark sheets / modal: carry boxes from the last readable frame of the same screen
def carry(dst, src, xmin=0):
    for t in list(S):
        if dst[0] <= t <= dst[1]:
            S[t] = S[t] + [[max(x, xmin), y, w - (max(x, xmin) - x), h] for x, y, w, h in S.get(src, []) if x + w > xmin]
carry((20.6, 23.3), 19.7); carry((27.5, 28.3), 27.3, 1100); carry((34.3, 35.7), 27.3, 1100)
# the small formatted number under the Top up phone field is too faint for OCR: blur it with the field
for t in S:
    S[t] += [[40, y + 95, 300, 60] for x, y, w, h in S[t] if 80 < x < 130 and w > 250 and h < 60 and 500 < y < 620]
T = sorted(S)
cap = cv2.VideoCapture(SRC); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4)); N = int(cap.get(7))
# 1) vertical shift between consecutive frames (content area, below the status bar)
prev = None; dy = np.zeros(N); frames_small = []
for n in range(N):
    ok, fr = cap.read()
    if not ok: N = n; break
    g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (W // 4, H // 4)).astype(np.float32)[100:680]
    if prev is not None:
        (sx, sy), r = cv2.phaseCorrelate(prev, g)
        dy[n] = sy * 4 if r > 0.15 and abs(sx) < 2 else 0.0
    prev = g
cum = np.cumsum(dy)                       # content position offset at frame n
def boxes(n):
    t = n / fps; out = []
    for ts in T:
        if abs(ts - t) <= 0.8:
            m = int(round(ts * fps)); m = min(max(m, 0), N - 1); shift = cum[n] - cum[m]
            for x, y, w, h in S[ts]:
                if abs(ts - t) <= 0.35: out.append([x, y, w, h])                     # static copy (fixed headers)
                if abs(shift) > 2 and 0 < y + shift < H: out.append([x, y + shift, w, h])   # scrolled copy
    return out
cap = cv2.VideoCapture(SRC)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for n in range(N):
    ok, fr = cap.read()
    if not ok: break
    for x, y, w, h in boxes(n):
        P = 22; x0, y0 = max(0, int(x - P)), max(0, int(y - P)); x1, y1 = min(W, int(x + w + P)), min(H, int(y + h + P))
        if x1 - x0 > 4 and y1 - y0 > 4:
            roi = fr[y0:y1, x0:x1]
            sm = cv2.resize(roi, (max(1, (x1 - x0) // 22), max(1, (y1 - y0) // 22)), interpolation=cv2.INTER_AREA)
            fr[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(sm, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR), (0, 0), 9)
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); print("ok", N, "max |dy|", float(np.abs(dy).max()))
