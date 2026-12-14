#!/usr/bin/env python3
"""SA1: cuts.json + privacy-blurred source -> assets/video/talk.mp4 (1080x2346, silent) + assets/video/voice.m4a"""
import json, subprocess, sys
VID, AUD = sys.argv[1], sys.argv[2]
import os, tempfile
c = json.load(open("cuts.json")); S = c["speed"]; tmp = tempfile.mkdtemp(); lst = []
for i, s in enumerate(c["segments"]):           # one segment at a time (memory), exact frame counts (no drift)
    n = round((s["t"] + s["dur"]) * 30) - round(s["t"] * 30)
    a = s["v_in"]; f = f"{tmp}/s{i:02d}.mp4"; lst.append(f"file '{f}'")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(max(0, a - 1)), "-i", VID, "-vf",
                    f"trim=start={a - max(0, a - 1)},setpts=(PTS-STARTPTS)/{S},fps=30,scale=1080:-2:flags=lanczos,hqdn3d=1.5:1.5:4:4,eq=contrast=1.07:saturation=1.12:gamma=1.02,colortemperature=temperature=5900:mix=0.35,unsharp=5:5:0.7:5:5:0.0,tpad=stop_mode=clone:stop_duration=1",
                    "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", f], check=True)
open(f"{tmp}/l.txt", "w").write("\n".join(lst))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c:v", "libx264", "-crf", "16",
                "-vf", "tpad=stop_mode=clone:stop_duration=1.4", "-preset", "medium", "-g", "30", "-movflags", "+faststart", "assets/video/talk.mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", AUD, "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                "assets/video/voice.m4a"], check=True)
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,duration", "-of", "csv=p=0", "assets/video/talk.mp4", "assets/video/voice.m4a"], capture_output=True, text=True).stdout)
