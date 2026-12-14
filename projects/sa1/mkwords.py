#!/usr/bin/env python3
"""TW1: source word timings (transcript.json) -> output-time caption words (words.json) via cuts.json; text fixes."""
import json, re
c = json.load(open("cuts.json")); S = c["speed"]
src = []
for s_ in json.load(open("transcript.json")):
    for i, w in enumerate(s_["words"]): src.append(dict(w, segend=(i == len(s_["words"]) - 1), segstart=(i == 0)))
FIX = {"ni": "ni", "Facebook": "Facebook"}
out = []
for k, s in enumerate(c["segments"]):
    for w in src:
        ov = min(w["e"], s["a_out"]) - max(w["s"], s["a_in"])
        if ov >= 0.5 * (w["e"] - w["s"]) or ov >= 0.22:
            raw = w["w"].strip(); txt = raw if re.fullmatch(r"\d,", raw) else re.sub(r"[.,]$", "", raw); txt = FIX.get(txt, txt)
            if txt not in ("Facebook", "WhatsApp", "Telegram") and not txt.isupper(): txt = txt[:1].lower() + txt[1:]
            st = s["t"] + (max(w["s"], s["a_in"]) - s["a_in"]) / S; en = s["t"] + (min(w["e"], s["a_out"]) - s["a_in"]) / S
            out.append({"text": txt, "raw": raw, "start": round(st, 3), "end": round(en, 3), "seg": k, "segstart": w["segstart"], "segend": w["segend"] or abs(w["e"] - s["a_out"]) < 0.12})
# merge "OG" "35" -> OG35 ; "250" "GB" -> 250GB ; capitalise sentence starts per segment
m = []
for w in out:
    if m and w["text"].startswith("-"):
        m[-1]["text"] += w["text"]; m[-1]["end"] = w["end"]; m[-1]["raw"] = w["raw"]
    elif m and ((m[-1]["text"] == "OG" and w["text"] == "35") or (m[-1]["text"] == "250" and w["text"] == "GB")):
        m[-1]["text"] += w["text"]; m[-1]["end"] = w["end"]; m[-1]["raw"] = w["raw"]
    else: m.append(w)
json.dump(m, open("words.json", "w"), indent=0)
print(len(m), " ".join(w["text"] for w in m))
