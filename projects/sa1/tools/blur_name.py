"""Blur the 'Hi, <name>' header + account ID (SA1). Boxes from OCR samples, interpolated, held ±0.35 s at the ends."""
import cv2, json, glob, re, subprocess, sys, numpy as np
SRC, OUT = sys.argv[1], sys.argv[2]; S = {}
for f in sys.argv[3:]:
    for t, ws in json.load(open(f)).items():
        b = [w[:4] for w in ws if re.search(r'^Hi,?$|oleh|TW[ER]-|2447|Profil', w[4])]
        if b:
            x0 = min(v[0] for v in b); y0 = min(v[1] for v in b); x1 = max(v[0] + v[2] for v in b); y1 = max(v[1] + v[3] for v in b)
            S[float(t)] = (x0, y0, x1, y1)
T = sorted(S); print("samples", len(T), T[0], T[-1])
def box(t):
    if t < T[0] - 0.35 or t > T[-1] + 0.35: return None
    if t <= T[0]: return S[T[0]]
    if t >= T[-1]: return S[T[-1]]
    i = np.searchsorted(T, t) - 1; a, b = T[i], T[i + 1]; f = (t - a) / (b - a)
    return tuple(S[a][k] + (S[b][k] - S[a][k]) * f for k in range(4))
cap = cv2.VideoCapture(SRC); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                        "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
n = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    b = box(n / fps)
    if b:
        x0, y0, x1, y1 = int(b[0] - 18), int(b[1] - 14), int(b[2] + 18), int(b[3] + 14)
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
        roi = fr[y0:y1, x0:x1]; sm = cv2.resize(roi, (max(1, (x1 - x0) // 14), max(1, (y1 - y0) // 14)), interpolation=cv2.INTER_AREA)
        fr[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(sm, (x1 - x0, y1 - y0)), (0, 0), 5)
    enc.stdin.write(fr.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print("frames", n)
