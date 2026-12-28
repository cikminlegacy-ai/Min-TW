#!/usr/bin/env python3
"""FL1: source words -> output-time caption words (speech segments only, per-segment speed) + text fixes."""
import json, re
c = json.load(open("cuts.json")); src = []
for s_ in json.load(open("transcript.json")):
    for i, w in enumerate(s_["words"]): src.append(dict(w, segend=(i == len(s_["words"]) - 1), segstart=(i == 0)))
FIX = {"suit": "Suite", "business": "Business", "bagian": "bahagian", "Bagian": "bahagian", "tip": "tick", "ujung": "hujung", "Ujung": "Hujung", "url": "URL",
       "studio": "Studio", "Setakan": "set", "Pada": "Dah", "Get": "Get", "leads": "Leads", "HTTPS": "https://", "Tick": "tick",
       "language": "Language", "Form": "form", "name": "name", "Purpose": "Purpose", "statement": "Statement", "personal": "Personal",
       "information": "Information", "register": "Registered", "address": "Address", "Upload": "Uploaded", "link": "link", "text": "text",
       "In": "In", "review": "Review", "approve": "approve", "webinar,": "webinar", "Whatsapp": "WhatsApp", "add": "Add", "website": "website", "service": "Service", "customize": "Customized", "Customize": "Customized", "Contact": "Contact", "contact": "Contact", "log": "lock", "live": "LIVE", "tools": "tools", "Profile": "profile", "profile": "profile", "edit": "edit", "description": "Description", "title": "Title", "save": "Save", "Lead": "Lead", "lead": "Lead", "card": "card", "kolam": "kurungan", "license": "Licence", "License": "Licence", "verify": "verify", "account": "account", "Approve": "approve", "tiktok": "TikTok", "inbox": "Inbox", "submit": "Submit", "confirm": "Confirm", "industry": "Industry", "next": "Next", "upload": "upload", "choose": "Choose", "image": "image", "verified": "Verified", "applicable": "applicable", "not": "Not", "kod": "kod", "aku": "saya"}
KEEPCASE = {"Business", "Suite", "Leads", "Get", "URL", "TikTok", "Studio", "Language", "Melayu", "Purpose", "Statement", "Personal", "Information",
            "Registered", "Address", "Uploaded", "In", "Review", "Add", "ID", "WhatsApp", "Affiliate", "Telco", "https://", "Service", "Customized", "Contact", "LIVE", "Description", "Title", "Save", "Lead", "Free", "SSM", "Licence", "Inbox", "Submit", "Confirm", "Industry", "Next", "Choose", "Verified", "Not"}
out = []
for k, s in enumerate(c["segments"]):
    if s["mute"]: continue
    for w in src:
        ov = min(w["e"], s["a_out"]) - max(w["s"], s["a_in"])
        if ov >= 0.5 * (w["e"] - w["s"]) or ov >= 0.22:
            raw = w["w"].strip(); txt = re.sub(r"[.,?]$", "", raw); txt = FIX.get(txt, txt)
            if txt == "Telekom": txt = "Telco"
            if not txt: continue
            if txt not in KEEPCASE and not re.fullmatch(r"[A-Z]{2,}|\d+", txt): txt = txt[:1].lower() + txt[1:]
            st = s["t"] + (max(w["s"], s["a_in"]) - s["a_in"]) / s["speed"]; en = s["t"] + (min(w["e"], s["a_out"]) - s["a_in"]) / s["speed"]
            out.append({"text": txt, "raw": raw, "start": round(st, 3), "end": round(en, 3), "seg": k, "segstart": w["segstart"], "segend": w["segend"] or abs(w["e"] - s["a_out"]) < 0.12})
m = []
for w in out:
    if m and w["text"].startswith("-"): m[-1]["text"] += w["text"]; m[-1]["end"] = w["end"]; m[-1]["raw"] = w["raw"]
    elif m and m[-1]["text"] == "garis" and w["text"] == "3": m[-1]["text"] = "garis 3"; m[-1]["end"] = w["end"]; m[-1]["raw"] = w["raw"]
    else: m.append(w)
json.dump(m, open("words.json", "w"), indent=0)
print(len(m)); print(" | ".join(f'{w["start"]:.1f} {w["text"]}' for w in m))
