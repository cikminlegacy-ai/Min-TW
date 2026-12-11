import cv2, pytesseract, re, sys
PAT = re.compile(r'7077|8355|0117|1170|TWE|2446|gmail|cikmin|legacy|\d{7,}|PO-|M187|6313|twtopup|[A-Za-z0-9]@[A-Za-z]', re.I)
V, K, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
cap = cv2.VideoCapture(V); n = int(cap.get(7))
for f in range(K * 2, n, 2 * N):
    cap.set(1, f); ok, fr = cap.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), None, fx=1.25, fy=1.25)
    ws = [w for img in (g, cv2.equalizeHist(g)) for w in pytesseract.image_to_string(img, config='--psm 11').split() if PAT.search(w)]
    if ws: print(f"{f/30:.2f}", ws, flush=True)
print("done", K, flush=True)
