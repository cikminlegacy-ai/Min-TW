"""Handheld stabilizer: LK feature tracking -> RANSAC partial affine per frame -> Gaussian-smoothed trajectory -> warp + fixed crop zoom.
usage: stab.py in.mp4 out.mp4 [sigma_frames] [zoom]  (also prints jitter before/after)"""
import cv2, numpy as np, sys, subprocess
def gaussian_filter1d(a, sig, axis=0, mode="nearest"):
    a = np.asarray(a, float); r = int(3 * sig) + 1; k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    a2 = np.moveaxis(a, axis, 0); pad = np.concatenate([np.repeat(a2[:1], r, 0), a2, np.repeat(a2[-1:], r, 0)])
    out = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, pad); return np.moveaxis(out, 0, axis)
IN, OUT = sys.argv[1], sys.argv[2]
SIG = float(sys.argv[3]) if len(sys.argv) > 3 else 12; Z = float(sys.argv[4]) if len(sys.argv) > 4 else 1.08
def traj(path):
    c = cv2.VideoCapture(path); ok, f = c.read(); pg = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); T = [[0, 0, 0]]
    while True:
        ok, f = c.read()
        if not ok: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        p0 = cv2.goodFeaturesToTrack(pg, 400, 0.01, 8)
        dx = dy = da = 0
        if p0 is not None and len(p0) > 10:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(pg, g, p0, None, winSize=(21, 21), maxLevel=3)
            m = st.ravel() == 1
            if m.sum() > 10:
                M, inl = cv2.estimateAffinePartial2D(p0[m], p1[m], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None:
                    dx, dy, da = M[0, 2], M[1, 2], np.arctan2(M[1, 0], M[0, 0])
        T.append([dx, dy, da]); pg = g
    return np.array(T)
d = traj(IN); cum = np.cumsum(d, 0)
sm = np.stack([gaussian_filter1d(cum[:, i], SIG, mode="nearest") for i in range(3)], 1)
corr = sm - cum
# limit correction so the crop margin is never exceeded
c = cv2.VideoCapture(IN); W, H = int(c.get(3)), int(c.get(4)); fps = c.get(5)
mx, my = W * (Z - 1) / 2 * 0.95, H * (Z - 1) / 2 * 0.95
corr[:, 0] = np.clip(corr[:, 0], -mx, mx); corr[:, 1] = np.clip(corr[:, 1], -my, my)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                      "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
i = 0
while True:
    ok, f = c.read()
    if not ok: break
    dx, dy, da = corr[min(i, len(corr) - 1)]
    M = cv2.getRotationMatrix2D((W / 2, H / 2), np.degrees(da), Z); M[0, 2] += dx * Z; M[1, 2] += dy * Z
    p.stdin.write(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes()); i += 1
p.stdin.close(); p.wait()
def jit(t):
    cum = np.cumsum(t, 0)[:, :2]; return round(float(np.abs(cum - gaussian_filter1d(cum, 4, axis=0, mode="nearest")).mean()), 3)
print("jitter px  before", jit(d), "after", jit(traj(OUT)), "| max corr px", np.abs(corr[:, :2]).max(0).round(1))
