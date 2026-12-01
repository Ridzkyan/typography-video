# Typography notes — `tipografi_coding_cinematic.mp4`

Routed to: `motion-typography`, `typeface-selection`, `hierarchy-and-scale`, plus `typography-accessibility` (always co-loaded when text has to be read).
Assumption: this is a vertical 1080×1920 / 30 fps video for TikTok or Reels that copies the reference's look (a macro camera on a code editor, lyrics typed as TypeScript, shallow depth of field).

## Decisions and the inputs behind them

| Decision | Procedure / inputs | Skill |
|---|---|---|
| **Ubuntu Mono, Medium (wght 500)** | Role is *code*, so it has to be monospace with clearly different `0 O l 1 I`. The tone is a love song, so a humanist mono (open apertures, angled stress) fits better than a geometric one. Its large x-height (≈0.52 em, measured) holds up under defocus. It is also close to the reference's editor face. Medium instead of Regular because thin strokes lose effective contrast after blur, bloom and H.264 compression. | typeface-selection, typography-accessibility |
| **One code size, with hierarchy from focus** | In a single-voice editor scene, size changes would break the conceit. Hierarchy comes from (1) focus: the caret line is sharp and everything else falls off with depth of field, (2) the active-line band, (3) syntax colour. | hierarchy-and-scale |
| **On-screen size** | Picked from the reading distance (phone held at arm's length), the line length visible per shot (about 14–16 characters in close-ups, the full 34-character line in the wide reveal) and the x-height. The page renders at 132 px and the camera scales it from 0.33× (wide) to 1.3× (close). These numbers come from this video's inputs and are not universal values. | hierarchy-and-scale |
| **Leading 1.55×** | Editor-style open leading, so the defocused neighbouring lines read as texture and don't collide with the sharp line. | type-foundations (via body-text) |
| **Motion: animate into rest** | Each glyph fades in over 50 ms, glows "hot" for 220 ms, then stays still. Camera moves are eased with a quintic smoothstep and a critically damped spring follow. The big pulls and pushes happen at phrase breaks (12.3 s, 23.1 s), not mid-word. | motion-typography |
| **No flashing** | The cursor blinks with a smooth 1 Hz cosine. Beat "punches" are a scale change of under 3% and are spaced at least 0.35 s apart. Nothing approaches 3 flashes per second (WCAG 2.3.1). | motion-typography, typography-accessibility |
| **Contrast** | Measured by the script (`contrast_report()`). Every syntax colour against the background and against the active-line band is ≥ 5.7:1, which passes 1.4.3 AA for normal-size text. | typography-accessibility |

## Conflicts resolved
- *"Text being read must not move"* vs. the reference's constant handheld camera. **Rule 1 (accessibility/perception) wins on degree, and product context sets the genre.** The handheld drift is kept below ±6 px and ±0.5°, and the spring follow keeps the word being typed near a fixed point on screen.
- 1.4.4 / 1.4.12 (resize and text spacing) don't apply to baked video, where the image of text is the essential presentation (1.4.5 exception). To make up for it, the lyrics also ship as real text in `tipografi_coding_cinematic.srt`.

## Verification & checks (rendered frames)
- **Contrast (WCAG 1.4.3):** Every syntax token measured programmatically against both editor background `#07090d` and active-line band `#141922`: range **6.45:1 – 15.32:1** on background and **5.70:1 – 13.55:1** on active line (all pass AA ≥ 4.5:1 for normal text).
- **Hierarchy checks (`hierarchy-and-scale` §6):**
  - *Squint check:* **pass** — active line band, focus sharpness, and glowing caret immediately anchor reading order.
  - *Grayscale check:* **pass** (inspected rendered grayscale frame at `t = 16.5 s`) — focal depth + active-line luminance band maintain hierarchy without relying on colour alone.
  - *Levels:* 3 visual levels (editor chrome/gutter → unfocused surrounding code → active focused line) sharing 1 code-body size anchor to preserve editor realism; off-scale ad-hoc code sizes: none.
- **Motion checks (`motion-typography` §6):**
  - *Read-during-motion:* mitigated — glyphs enter quickly (50 ms) and rest; major zoom/pan transitions occur at phrase boundaries (`12.3 s`, `23.1 s`).
  - *WCAG 2.3.1 (flashes):* **pass** — 1 Hz smooth cosine caret blink, beat scale pulse < 3% spaced ≥ 0.35 s apart (≤ 3 flashes/s).

## Unverified
- Not watched on a physical phone or a low-end device (tested via extracted rendered frames on desktop).
- Word timings come from Whisper large-v3 run on the full mix (vocals were not isolated); sustained vocal notes may drift by ~±150 ms.
- `prefers-reduced-motion`, 200% browser zoom (1.4.4), and text-spacing override (1.4.12) do not apply to baked MP4 video (1.4.5 essential presentation); plain-text captions are provided in `tipografi_coding_cinematic.srt`.
