# Typography notes — `tipografi_coding_segampang_kuwi_caramu.mp4`

Routed to: `motion-typography`, `typeface-selection`, `hierarchy-and-scale`, plus `typography-accessibility` (always co-loaded when text has to be read).
Assumption: vertical 1080×1920 / 30 fps video (`33.600 s`) for TikTok/Reels/Shorts adapting the macro code-editor cinematography of `Contoh.mp4` to *"DJ Segampang Kuwi Caramu"* (`Tanpo Tresnamu` reff, `dj segampang kuwi caramu.mp3`), concluding with the requested `"bang jek"` end card.

## Decisions and the inputs behind them

| Decision | Procedure / inputs | Skill |
|---|---|---|
| **Ubuntu Mono, Medium (wght 500) + Bold/Regular end card** | Role = *code* → monospace with disambiguated `0 O l 1 I` and clear punctuation; Javanese/Indonesian breakup ballad tone → humanist mono (`Ubuntu Mono`, open apertures, measured large x-height ≈0.52 em) over rigid geometric mono. Medium weight in code prevents thin strokes from losing effective contrast under shallow DOF, bloom, and H.264 compression; the end card pairs **Bold** (`bang jek`) against **Regular** (`// dibuat oleh`) within the same family rather than mixing unrelated display faces. | typeface-selection, typography-accessibility |
| **Single code-body size anchor; non-size hierarchy** | Changing code font size between lines would break editor realism. Hierarchy during the code sequence is carried by: (1) optical focus (sharp active line vs. two-tier Gaussian DOF on adjacent lines), (2) active-line luminance band (`#121720` with hairline borders), (3) semantic TypeScript palette. On the end card, hierarchy comes from weight contrast (Bold vs. Regular), size step (`~0.30×` kicker), and vertical proximity. | hierarchy-and-scale |
| **On-screen sizing** | Derived from phone arm's-length viewing distance, x-height, and measure: code renders on a `3152×3110` page (`132 px`, `CW = 74.0 px`) scaled by camera distance from `0.34×` (wide) to `1.32×` (close-up). The end-card title (`8` monospace cells for `bang jek`) is sized dynamically from frame width (`(W * 0.70) / (n * 0.5)`) and pre-positioned from its final width so typing never re-centres or reflows the line. | hierarchy-and-scale, motion-typography |
| **Leading 1.55×** | Open editor leading keeps out-of-focus neighbouring lines legible as soft texture without vertical collision against the active line. | type-foundations (via body-text) |
| **Motion: animate into rest** | Glyphs fade in over `50 ms` with a `220 ms` warm highlight decay, then stay still. Camera follows the caret via a critically damped spring (`ω=5.5, ζ=0.92`), while major wide pull-backs (`9.4 s`, `17.0 s`, `30.4 s`) happen at phrase breaks rather than mid-word. End card blurs the code backdrop (`0.8 s` ease), types `// dibuat oleh` then `bang jek` (`90 ms/char`), rests, and fades smoothly over the final `0.45 s`. | motion-typography |
| **Flashing safety (WCAG 2.3.1)** | Caret blinks via a smooth `1 Hz` cosine during idle pauses; low-frequency beat scale pulse is `< 3%` with `≥ 0.35 s` minimum spacing — well below 3 flashes/second. | motion-typography, typography-accessibility |
| **Contrast (WCAG 1.4.3)** | Every token colour measured programmatically via `contrast_report()` against both `#07090d` background and `#141922` active-line band: **5.98:1 – 15.32:1** on background and **5.29:1 – 13.55:1** on active line (`comment` `#6a9955` = `5.98:1` / `5.29:1`; end-card white `#ecf2ff` and purple `#cc78e6` ≥ `7.02:1` on dark backdrop). All pass AA `≥ 4.5:1`. | typography-accessibility |

## Conflicts resolved
- ***"Text being read must not move"* (`motion-typography`, Rule 1) vs. handheld camera aesthetic of `Contoh.mp4` (product context, Rule 2):** Rule 1 bounds the drift amplitude (`≤ ±6 px`, `≤ ±0.5°`), and the spring follow keeps the active word anchored near a predictable focal region.
- **WCAG 1.4.4 (200% zoom) & 1.4.12 (text spacing) on baked video:** Baked MP4 frames fall under the 1.4.5 essential-presentation exception and cannot respond to browser zoom or `prefers-reduced-motion`; plain-text captions are provided alongside in `video/tipografi_coding_segampang_kuwi_caramu.srt`.

## Verification & checks (rendered frames)
- **Video container (`ffprobe`):** `1080×1920`, `30 fps`, `1008` frames, `33.600 s`, H.264 `yuv420p` (`~11.60 Mbps`) + AAC (`~170 kbps`, padded smoothly across the `4 s` outro tail), `49,467,883 bytes` (`~47.2 MiB`), `+faststart`.
- **Squint & framing checks (`hierarchy-and-scale` §6):** **pass** — inspected 34-frame contact sheet (`1 fps`, `0–33 s`) plus full-res `chk_wide.png` (`30.45 s`) and `chk_endcard.png` (`32.6 s`); all 10 code lines (`export function segampangKuwi(` through `}`) and the `"bang jek"` end card frame cleanly with zero edge clipping.
- **Grayscale check (`hierarchy-and-scale` §6):** **pass** — inspected rendered grayscale frame `chk_gray.png` (`14.8 s`, `roso.at|` + autocomplete popup); reading order remains clear through focus sharpness, active-line band, and caret luminance without relying on colour alone.

## Unverified
- Not watched in live playback on a physical phone or low-end device (verified via extracted rendered frames and contact sheet on desktop).
- Because the DJ remix vocal is heavily processed, Whisper could not transcribe it blind; Javanese lyric text was sourced from published *"Tanpo Tresnamu"* lyrics and aligned via forced-prefix alignment (`faster-whisper large-v3`, 4 runs across `jw`/`id` × full/band-passed agreeing within `~0.2 s`, with line 2 anchored to the `~7.53 s` phrase grid). Word timestamps carry roughly `~±150–200 ms` uncertainty on stretched/remixed vocals.
- `prefers-reduced-motion`, 200% browser zoom (1.4.4), and text-spacing override (1.4.12) do not apply to baked MP4 video; see `video/tipografi_coding_segampang_kuwi_caramu.srt`.
