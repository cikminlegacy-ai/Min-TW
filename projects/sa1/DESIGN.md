# SA1 — Sistem auto (walkthrough dashboard)

Source: "SISTEM AUTO TW.mp4" (Drive), 69 s, 464x848 phone footage of a monitor → **46.3 s** final. Funnel 2 (consider, lembut).
Style = TQ1 house style (chip 01–04, serif cards + gold italic, glass pills ✓, B/W one-line captions at y 1470 so they sit
below the dashboard lists). Footage upscaled 2.3× (lanczos + hqdn3d + light unsharp), warm grade baked in mktalk.py.

## Hook (user picked #1)
Audio/video 51.56–54.66 s "Tak payah risau, sistem yang akan bantu handle kat sini." copied to 0–2.6 s
(sentence also stays in place at 33.5 s). Card TAK PAYAH RISAU / *Sistem yang buat kerja*, warm glow + soft chime.

## Cuts (speed 1.2×, kurang lancar)
Dropped: "Ok" opener, "yang mana", "Mostly yang akan bantu lah" (repeat of support line), "Itu pertama lah, and then",
"contoh ni", "lah" tails, "Ni kat sini" (repeated by "Bahan utamanya kat sini"), "akan ni lah / akan … tolong" stumble,
"Tu boleh monitor" (repeat), "Itu" before "berapa orang yang beli".

## Privacy
"Hi, Solehah" header + account ID TWE-… blurred (OCR boxes, tools/blur_name.py). Video segment after it starts at 35.03 s
(the header scrolls past unblurred at 34.9 s, so that frame is not used).

## Mood map (rules.md §15)
| Masa | Emosi | Muzik | SFX | Grade | Transition |
|---|---|---|---|---|---|
| 0–2.6 | Lega | lo-fi masuk perlahan | whoosh cinematic + chime lembut | hangat (glow) | slow push ke dashboard |
| 2.6–36 | Yakin / tunjuk sistem | "Lofy" lo-fi 0.12 | whoosh-short chip, pop kad, click-soft pill | hangat lembut, kontras +7% | zoom ke kad support, tugasan, senarai 1–4 |
| 33.5–36 | Lega (ulang hook) | sama | chime | glow | kad *Sistem handle* |
| 36–44 | Kagum (data) | sama | click-soft per pill, notification | — | zoom ke kad Daftar/Hadir/Beli |
| 44–46.3 | CTA | fade out | sparkle | — | kad "Tanya di komen", hold 1.4 s |

Music: "Lofy" — macouno (Jamendo, CC BY 3.0) — Openverse still rate-limited (429), track reused from AW1 (different genre from TW1).

## Stabilizer (v2)
Handheld shake removed with `tools/stab.py` (LK feature tracking → RANSAC partial affine → Gaussian-smoothed trajectory, sigma 10 frames, fixed 1.12× crop). vidstab made it worse because it follows the scrolling web page. Jitter 2.95 → 1.15 px (−61%). Run on the blurred source before mktalk.py.
