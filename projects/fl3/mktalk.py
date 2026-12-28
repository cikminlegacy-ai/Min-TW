#!/usr/bin/env python3
"""FL3: cuts.json + blurred source -> assets/video/talk.mp4 (1080x1920: phone screen 886x1920 centred on a dark blurred copy) + voice.m4a"""
import json, subprocess, sys, tempfile
VID, WAV = sys.argv[1], sys.argv[2]
c = json.load(open("cuts.json")); tmp = tempfile.mkdtemp(); lst = []
for i, s in enumerate(c["segments"]):
    a = s["v_in"]; b = min(a + s["a_out"] - s["a_in"], c["vmax"], s.get("v_end") or 1e9); f = f"{tmp}/s{i:02d}.mp4"; lst.append(f"file '{f}'"); ss = max(0, a - 1)
    vf = (f"trim=start={a - ss}:end={b - ss},setpts=(PTS-STARTPTS)/{s['speed']},fps=30,split[m][g];"
          "[g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:3,eq=brightness=-0.32:saturation=0.6[bg];"
          "[m]scale=870:1920:flags=lanczos,unsharp=5:5:0.8:5:5:0.0[fg];[bg][fg]overlay=105:0,tpad=stop_mode=clone:stop_duration=30")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", VID, "-filter_complex", vf, "-frames:v", str(s["frames"]),
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", f], check=True)
open(f"{tmp}/l.txt", "w").write("\n".join(lst))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-vf", "tpad=stop_mode=clone:stop_duration=1.6",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", "30", "-movflags", "+faststart", "assets/video/talk.mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", WAV, "-af", "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                "assets/video/voice.m4a"], check=True)
