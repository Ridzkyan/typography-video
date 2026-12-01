# Typography notes — `tipografi_coding_benar_salah.mp4`

Routed to: `motion-typography`, `typeface-selection`, `hierarchy-and-scale`, plus `typography-accessibility` (always co-loaded when text has to be read).
Assumption: vertical 1080×1920 / 30 fps video (60.0 s) for TikTok/Reels/Shorts adapting the macro code-editor cinematography of `Contoh.mp4` to *"Benar Salah, Hanyalah Salah"* (DNANDA, `Benar Salah Hanyalah Salah.mp3`).

## Decisions and the inputs behind them

| Decision | Procedure / inputs | Skill |
|---|---|---|
| **Ubuntu Mono, Medium (wght 500)** | Role = *code* → monospace with unambiguous `0 O l 1 I` and crisp punctuation. Melancholic ballad tone → humanist mono (open apertures, gentler terminals) rather than rigid geometric mono. Measured large x-height (≈0.52 em) holds legibility under shallow DOF; Medium weight prevents thin strokes from losing contrast under bloom, blur, and H.264 compression. | typeface-selection, typography-accessibility |
| **Single code-body size anchor; non-size hierarchy** | Changing code font size between lines would break editor realism. Hierarchy is carried by: (1) optical focus (sharp active line vs. two-tier Gaussian DOF defocus on surrounding lines), (2) active-line luminance band (`#121720` with hairline borders), (3) semantic syntax palette + muted green outro comment (`// benar salah, hanyalah salah`). | hierarchy-and-scale |
| **On-screen sizing** | Derived from phone arm's-length viewing distance, x-height, and per-shot measure (~14–18 chars in macro close-ups; full 34-char width + 19 lines in the final wide reveal). Rendered on a `3152×4955` page at `132 px` and scaled by camera distance from `0.34×` (wide) to `1.45×` (peak chorus close-up) — chosen from these inputs, not as a universal constant. | hierarchy-and-scale |
| **Leading 1.55×** | Open editor leading so defocused adjacent lines read as soft atmospheric texture without colliding with ascenders/descenders on the active line. | type-foundations (via body-text) |
| **Motion: animate into rest** | Glyphs fade in over 50 ms with a 220 ms warm highlight decay, then rest. Camera tracks the caret via a critically damped spring (`ω=5.5, ζ=0.92`), while major wide pull-backs (`7.3 s`, `21.0 s`, `40.7 s`, `54.0–56.6 s`) are timed to musical/lyric phrase breaks rather than mid-word. | motion-typography |
| **Flashing safety (WCAG 2.3.1)** | Caret uses a smooth 1 Hz cosine blink during idle pauses; low-frequency beat pulses are capped at `< 3%` scale with `≥ 0.35 s` minimum spacing — well below 3 flashes/second. | motion-typography, typography-accessibility |
| **Syntax & comment contrast (WCAG 1.4.3)** | Every token colour measured programmatically via `contrast_report()` against both background `#07090d` and active-line band `#141922`: **5.98:1 – 15.32:1** on background and **5.29:1 – 13.55:1** on active line (including outro comment `#6a9955` at `5.98:1` / `5.29:1`). All pass AA ≥ 4.5:1 for normal text. | typography-accessibility |

## Conflicts resolved
- ***"Text being read must not move"* (`motion-typography`, Rule 1) vs. handheld camera aesthetic of `Contoh.mp4` (product context, Rule 2):** Rule 1 governs motion amplitude — handheld drift is bounded to `≤ ±6 px` and `±0.5°`, and the critically damped spring stabilizes the word being typed near the focal anchor.
- **WCAG 1.4.4 (200% zoom) & 1.4.12 (text spacing) on baked video:** Baked MP4 frames fall under the 1.4.5 essential-presentation exception and cannot respond to browser zoom or `prefers-reduced-motion`; real plain-text lyrics are shipped alongside in `video/tipografi_coding_benar_salah.srt`.

## Verification & checks (rendered frames)
- **Video container (`ffprobe`):** `1080×1920`, `30 fps`, `1800` frames, `60.000 s` exact match to audio, H.264 `yuv420p` (`~12.8 Mbps`) + AAC `194 kbps`, `+faststart`, `92.8 MB`.
- **Squint & framing checks (`hierarchy-and-scale` §6):** **pass** — inspected 30-frame contact sheet (`0.5 fps` across full 60 s) plus full-res frames at `5.5 s`, `7.7 s`, `21.2 s`, `41.0 s`, and `57.5 s`; all wide reveals frame lines 1–19 cleanly without right-edge clipping.
- **Grayscale check (`hierarchy-and-scale` §6):** **pass** — inspected rendered grayscale frame at `27.8 s` (`mungkin.benarKu` + autocomplete popup); reading order remains clear through focus sharpness, active-line band, and caret luminance without relying on colour alone.
- **Off-scale code sizes:** none (1 code-body anchor across all 19 lines; chrome/gutter/popup strictly subordinate).

## Unverified
- Not tested by live playback on a physical phone or low-end device (verified via extracted rendered frames and contact sheet on desktop).
- Lyric text was verified against published lyrics of *"Benar Salah, Hanyalah Salah"* (DNANDA) to fix Whisper's mishearing (`"Biasalah di bertemu"` → `"Biar salah di matamu"`), while word timestamps come from Whisper `large-v3` on the full mix without vocal separation (`~±150 ms` tolerance on melismas/sustained notes).
- `prefers-reduced-motion`, 200% browser zoom (1.4.4), and text-spacing override (1.4.12) do not apply to baked MP4 video; see `tipografi_coding_benar_salah.srt` for real-text captions.
