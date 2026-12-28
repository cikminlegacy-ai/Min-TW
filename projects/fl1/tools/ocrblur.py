"""FL1 privacy: OCR (3x upscale, every 0.2 s) in given ranges for email text -> blur boxes (+-0.3 s), plus fixed boxes.
usage: ocrblur.py in.mp4 out.mp4"""
import cv2, re, sys, subprocess, numpy as np, pytesseract
IN, OUT = sys.argv[1], sys.argv[2]
PAT = re.compile(r'cik|legacy|gmail|@|\.com$|signed|mlnhassan|muhaimin.*@', re.I)
RANGES = [(78.0, 116.5), (183.0, 193.0)]
FIXED = [(0.0, 9.45, (0, 88, 288, 486)), (9.45, 11.2, (0, 88, 48, 486)), (182.0, 193.0, (0, 505, 288, 115)), (78.0, 93.6, (12, 160, 264, 66)), (93.6, 98.0, (12, 48, 264, 180))]   # Keep toast (slides in from bottom); typed email in Registered address field          # own-video thumbnail grid (faces) on the profile page
cap = cv2.VideoCapture(IN); fps = cap.get(5); W, H = int(cap.get(3)), int(cap.get(4)); N = int(cap.get(7))
hits = {}
for a, b in RANGES:
    t = a
    while t <= b:
        cap.set(1, int(round(t * fps))); ok, f = cap.read()
        if ok:
            g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
            d = pytesseract.image_to_data(g, config='--psm 11', output_type=pytesseract.Output.DICT)
            hits[round(t, 1)] = [(d['left'][i] / 3, d['top'][i] / 3, d['width'][i] / 3, d['height'][i] / 3) for i, w in enumerate(d['text']) if w.strip() and PAT.search(w)]
        t += 0.2
print("frames with hits:", sum(1 for v in hits.values() if v), "/", len(hits))
cap = cv2.VideoCapture(IN)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                        "-i", IN, "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
def blur(f, x, y, w, h, p=4):
    x0, y0 = max(0, int(x - p)), max(0, int(y - p)); x1, y1 = min(W, int(x + w + p)), min(H, int(y + h + p))
    if x1 - x0 < 2 or y1 - y0 < 2: return
    r = f[y0:y1, x0:x1]; s = cv2.resize(r, (max(1, (x1 - x0) // 6), max(1, (y1 - y0) // 6)), interpolation=cv2.INTER_AREA)
    f[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(s, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST), (0, 0), 3)
n = 0
while True:
    ok, f = cap.read()
    if not ok: break
    t = n / fps
    for a, b, (x, y, w, h) in FIXED:
        if a <= t <= b: blur(f, x, y, w, h, 0)
    for ts, bx in hits.items():
        if abs(ts - t) <= 0.3:
            for x, y, w, h in bx:
                if w < 200: blur(f, x - 3, y, w + 6, h)          # pad: thin field text
    enc.stdin.write(f.tobytes()); n += 1
enc.stdin.close(); enc.wait()
