#!/usr/bin/env python3
"""FL1: plan.json (per-segment speed, muted fast-forward segments) -> cuts.json + cut voice wav."""
import json, subprocess, sys
SRC, OUT = sys.argv[1], sys.argv[2]
p = json.load(open("plan.json")); segs = []; t = 0; parts = []; fr = 0
for i, seg in enumerate(p["segments"]):
    a, b, sp, mute, lab = seg[:5]; v = seg[5] if len(seg) > 5 else a; ve = seg[6] if len(seg) > 6 else None
    n = round((b - a) / sp * 30); d = n / 30          # whole frames, so video and audio never drift
    segs.append({"t": round(fr / 30, 4), "dur": round(d, 4), "frames": n, "a_in": a, "a_out": b, "v_in": v, "v_end": ve, "speed": sp, "mute": mute, "label": lab}); fr += n
    if mute: parts.append(f"anullsrc=r=48000:cl=mono,atrim=0:{d:.4f}[a{i}]")
    else: parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono,afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.3f}:d=0.015,atempo={sp},apad,atrim=0:{d:.4f}[a{i}]")
fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", OUT], check=True)
json.dump({"total": round(fr / 30, 4), "frames": fr, "vmax": p["vmax"], "segments": segs}, open("cuts.json", "w"), indent=1)
print("total", round(fr / 30, 3))
