import cv2, pytesseract, json, sys
V, OUT, K, N = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
cap = cv2.VideoCapture(V); fps = cap.get(5); n = int(cap.get(7)); res = {}
for f in range(K * 3, n, 3 * N):
    cap.set(1, f); ok, fr = cap.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC)
    d = pytesseract.image_to_data(g, config='--psm 11', output_type=pytesseract.Output.DICT)
    res[round(f / fps, 2)] = [[d['left'][i] / 2.5, d['top'][i] / 2.5, d['width'][i] / 2.5, d['height'][i] / 2.5, w, d['conf'][i]] for i, w in enumerate(d['text']) if w.strip()]
json.dump(res, open(OUT, "w"))
