#!/usr/bin/env python3
"""TW1: plan.json -> cuts.json + cut audio (work/cut.wav). Audio and video can come from different source times (hook)."""
import json, subprocess, sys
SRC = sys.argv[1]; OUT = sys.argv[2]
p = json.load(open("plan.json")); S = p["speed"]; segs = []; t = 0; parts = []
for i, (a, b, v, l) in enumerate(p["segments"]):
    d = (b - a) / S
    segs.append({"t": round(t, 3), "dur": round(d, 3), "a_in": a, "a_out": b, "v_in": v if v is not None else a, "label": l}); t += d
    parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.3f}:d=0.015,atempo={S}[a{i}]")
fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", OUT], check=True)
json.dump({"speed": S, "total": round(t, 3), "segments": segs}, open("cuts.json", "w"), indent=1)
print("total", round(t, 3))
