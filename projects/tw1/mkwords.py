#!/usr/bin/env python3
"""TW1: source word timings (transcript.json) -> output-time caption words (words.json) via cuts.json; text fixes."""
import json, re
c = json.load(open("cuts.json")); S = c["speed"]
src = [w for s in json.load(open("transcript.json")) for w in s["words"]]
FIX = {"gift": "GB", "bagian": "bahagian", "apps.": "apps"}
out = []
for k, s in enumerate(c["segments"]):
    for w in src:
        m = (w["s"] + w["e"]) / 2
        if s["a_in"] <= m <= s["a_out"]:
            raw = w["w"].strip(); txt = re.sub(r"[.,]$", "", raw); txt = FIX.get(txt, txt)
            st = s["t"] + (max(w["s"], s["a_in"]) - s["a_in"]) / S; en = s["t"] + (min(w["e"], s["a_out"]) - s["a_in"]) / S
            out.append({"text": txt, "raw": raw, "start": round(st, 3), "end": round(en, 3), "seg": k})
# merge "OG" "35" -> OG35 ; "250" "GB" -> 250GB ; capitalise sentence starts per segment
m = []
for w in out:
    if m and ((m[-1]["text"] == "OG" and w["text"] == "35") or (m[-1]["text"] == "250" and w["text"] == "GB")):
        m[-1]["text"] += w["text"]; m[-1]["end"] = w["end"]; m[-1]["raw"] = w["raw"]
    else: m.append(w)
json.dump(m, open("words.json", "w"), indent=0)
print(len(m), " ".join(w["text"] for w in m))
