import cv2, pytesseract, re, json, sys
SRC, CUTS, OUT, K, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
PAT = re.compile(r'7077|8355|0117|1170|TWE|2446|gmail|cikmin|legacy|\d{7,}|PO-|M187|\+60|6313|twtopup|[A-Za-z0-9]@[A-Za-z]', re.I)
c = json.load(open(CUTS)); ts = set()
for s in c["segments"]:
    a = s["v_in"] - 0.2; b = s["v_in"] + (s["a_out"] - s["a_in"]) + 0.2; x = a
    while x <= b: ts.add(round(round(x / 0.1) * 0.1, 1)); x += 0.1
ts = sorted(t for t in ts if t >= 0)[K::N]
import os
cap = cv2.VideoCapture(SRC); fps = cap.get(5); res = json.load(open(OUT)) if os.path.exists(OUT) else {}
res = {float(k): v for k, v in res.items()}
ts = [t for t in ts if t not in res]
for t in ts:
    cap.set(1, int(round(t * fps))); ok, fr = cap.read()
    if not ok: continue
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); imgs = [g] + ([cv2.equalizeHist(g)] if g.mean() < 150 else [])
    bx = []
    for img in imgs:
        d = pytesseract.image_to_data(img, config='--psm 11', output_type=pytesseract.Output.DICT)
        bx += [[d['left'][i], d['top'][i], d['width'][i], d['height'][i], w] for i, w in enumerate(d['text']) if w.strip() and PAT.search(w)]
    res[t] = bx
    json.dump(res, open(OUT, 'w'))
json.dump(res, open(OUT, "w"))
