# TW1 — Cara top up & subscribe OG35 (tone wow)

Screen-recording tutorial (no face), 72 s source → **40.2 s** final. Funnel 3 (tutorial / convert).
Style = TQ1 house style (rules.md §13): top topic chip, serif title cards with gold italic accent,
glass pills ✓, one-line B/W captions (46 px, dark glass pill behind for white app UI), subtle SFX.

## Hook (user picked #3, copied to 0–3 s)
- Audio 57.36–60.12 s "Berjaya top up, barulah start subscribe." (sentence also stays in its place at 30.5 s).
- Video: 0–0.73 s "Verifying payment…" modal (top up) → white 2-frame flash + whoosh → Subscribe Plans list.
- Card: TIP PENTING / *Top up dulu, baru subscribe*.

## Cuts (speed 1.2×, speaker kurang lancar)
Removed: "eee", "Okay," openers, "So, proceed" (duplicate of "proceed to payment"), "yang cik, yang cik" repeat,
"saya back to, apa, saya back to, back to apps" (34.3–41.7 s — also shows the phone app switcher + Photos library),
"dekat bagian mesej tuan lah", "kan, kan akan naik, dah berjaya top up".
Last line "Boleh tanya detail dengan saya" plays over the home screen (source 65.9 s) instead of the lock screen,
which shows Notification Center with other people's names.

## Privacy (blurred by default)
Phone number, account ID (TWE-…), Gkash email, mobile no, order ID, reference no.
Dense OCR (tesseract, every 0.1 s of kept footage) + scroll tracking (phase correlation) → pixelate+blur boxes
(tools/ocr2.py, tools/blur2.py; tools/leak2.py re-checks talk.mp4). Final talk.mp4 re-checked with OCR for leaks.

## Mood map (rules.md §15)
| Masa | Emosi | Muzik | SFX | Grade | Transition |
|---|---|---|---|---|---|
| 0–2.3 | Terkejut kecil (tip) | senyap 0.7 s → masuk | whoosh + impact, whoosh pada cut | flash putih 2 frame | zoom-snap ke modal, push perlahan |
| 2.3–30.4 | Yakin / tutorial | "Lucky Acoustic" 0.11 | click pada tap, pop kad, click-soft pill, notification (mesej berjaya) | neutral (warna app tak diubah) | zoom ke butang: OG35, Top Up, RM35, FPX |
| 30.5–36.3 | Lega | sama | chime + glow hangat | hangat lembut (glow) | pill 1·2 ✓, zoom ke "Valid until" |
| 36.9–40.2 | CTA | fade out | sparkle | — | kad "Tanya di komen", hold 1.4 s |

Music: "Lucky Acoustic" — Jesse Keller (Jamendo, CC BY 3.0). SFX: Pixabay (HyperFrames bundle).
Openverse was rate-limited (429) during this edit, so the track was reused from CONS1.

## Rebuild
```
python3 mkcut.py <src.mp4> work/cut.wav     # cuts.json + cut audio
python3 mktalk.py <blurred.mp4> work/cut.wav  # talk.mp4 (1080x2346) + voice.m4a
python3 mkwords.py && python3 build_index.py
npm run check
```
