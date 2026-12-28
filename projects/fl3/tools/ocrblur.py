"""FL3 privacy: fixed blur boxes (SSM cert, app switcher, gallery, inbox, typed address/email/registration no.)
+ OCR every 0.2 s in ranges: any line with address/email/reg-no text is blurred across its full width.
usage: ocrblur.py in.mp4 out.mp4 terms.txt  (terms.txt = regex of private words, kept out of git)"""
import cv2, re, sys, subprocess, pytesseract
IN, OUT = sys.argv[1], sys.argv[2]
PAT = re.compile(open(sys.argv[3]).read().strip(), re.I)   # private terms live outside the repo
RANGES = [(55.0, 182.0), (214.0, 246.0)]
FIXED = [(0.0, 18.0, (0, 330, 384, 280)),        # SSM certificate body (name, reg no, address)
         (17.9, 20.8, (0, 0, 384, 848)),         # app switcher (Telegram, cert)
         (147.1, 158.8, (0, 92, 384, 756)),      # photo album (personal photos)
         (187.1, 203.3, (0, 88, 384, 692)),      # inbox (other people's names/avatars) + control centre
         (59.0, 95.5, (5, 238, 374, 50)),        # street address field while typing
         (95.5, 118.6, (0, 120, 384, 52)), (95.5, 118.6, (5, 238, 374, 50)),   # address line + email field
         (118.4, 130.4, (0, 60, 384, 520)),      # basic-info form (address + email lines, sheets shift layout)
         (161.1, 173.0, (5, 580, 374, 50)), (161.1, 162.8, (5, 480, 374, 160)),  # registration number
         (173.0, 179.2, (5, 238, 374, 50)),      # editing registration number
         (220.4, 222.6, (0, 420, 384, 150)), (222.6, 246.0, (0, 425, 384, 55))]   # About this account: address
cap = cv2.VideoCapture(IN); fps = cap.get(5); W, H = int(cap.get(3)), int(cap.get(4))
hits = {}
for a, b in RANGES:
    t = a
    while t <= b:
        cap.set(1, int(round(t * fps))); ok, f = cap.read()
        if ok:
            g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
            d = pytesseract.image_to_data(g, config='--psm 11', output_type=pytesseract.Output.DICT)
            hits[round(t, 1)] = [(d['top'][i] / 3, d['height'][i] / 3) for i, w in enumerate(d['text']) if w.strip() and PAT.search(w)]
        t += 0.2
print("frames with hits:", sum(1 for v in hits.values() if v), "/", len(hits))
cap = cv2.VideoCapture(IN)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                        "-i", IN, "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
def blur(f, x, y, w, h):
    x0, y0 = max(0, int(x)), max(0, int(y)); x1, y1 = min(W, int(x + w)), min(H, int(y + h))
    if x1 - x0 < 2 or y1 - y0 < 2: return
    r = f[y0:y1, x0:x1]; s = cv2.resize(r, (max(1, (x1 - x0) // 8), max(1, (y1 - y0) // 8)), interpolation=cv2.INTER_AREA)
    f[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(s, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST), (0, 0), 4)
n = 0
while True:
    ok, f = cap.read()
    if not ok: break
    t = n / fps
    for a, b, (x, y, w, h) in FIXED:
        if a <= t <= b: blur(f, x, y, w, h)
    for ts, bx in hits.items():
        if abs(ts - t) <= 0.35:
            for y, h in bx:
                if h < 60: blur(f, 0, y - 6, W, h + 12)      # whole line
    enc.stdin.write(f.tobytes()); n += 1
enc.stdin.close(); enc.wait()
