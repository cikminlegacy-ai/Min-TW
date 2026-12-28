# FL1 — Tutorial setup Lead Form untuk LIVE

Team-training tutorial: TikTok screen recording (288x624, 5:27) → 2:56, 1080x1920. Funnel 3, TQ1 house style.

- **Hook (#2):** "Tekan garis 3 · business suite · pilih get leads" is copied to 0–2.7 s, with matching video
  offsets (`plan.json` v_in and v_end), and a card that reads `3 tekan je → Get leads`.
- **Pacing:** speech segments play at 1.2×. Typing and searching are muted fast-forwards at 2–5×, with a ⏩ badge
  and the music raised.
- **Tutorial camera:** every named function gets a centred zoom (1.45–1.6×, clamped to the frame), a pulsing gold
  ring and a gold label. Keyframes are in source seconds and were measured on gridded frames at the exact moment
  (the page scrolls a lot), so re-measure if the cuts change.
- **Layout:** step chips 01–08 sit at the top, with a "Contoh:" pill for each example value. Cards sit at y 1130,
  below the rings, and captions move up to 1190 whenever a callout is low.
- **Screen:** the phone screen is 886x1920, centred on a dark blurred copy of itself.
- **Privacy:** `tools/ocrblur.py` blurs the profile video-thumbnail grid (0–9.45 s, then the left strip), the email
  OCR hits (78–116 s) and the Google Keep "signed in as" toast.
- **Music:** "Lucky Acoustic" by Jesse Keller (CC BY 3.0), mood yakin.
