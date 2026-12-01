# typography-video

Cinematic **code-typing kinetic typography** videos (`1080×1920`, `30 fps`, portrait 9:16) rendered in Python with 3D macro camera perspective, shallow depth of field, autocomplete popups, anamorphic bloom, film grain, and beat-reactive motion — grounded in the decision procedures of [`typography-skills`](https://github.com/jpoindexter/typography-skills).

## Project Structure

```text
typography-video/
├── assets/
│   ├── audio/                     # Source audio tracks (.mp3)
│   └── reference/                 # Reference style video (Contoh.mp4)
├── docs/                          # Typography decision records & audits
│   ├── TYPOGRAPHY_NOTES.md
│   ├── TYPOGRAPHY_NOTES_BENAR_SALAH.md
│   └── TYPOGRAPHY_NOTES_SEGAMPANG_KUWI.md
├── outputs/
│   ├── previews/                  # Rendered contact sheets & framing checks
│   ├── subtitles/                 # Plain-text SRT captions (real-text backup)
│   └── videos/                    # Final rendered MP4 videos
│       └── drafts/                # Earlier Bola Mata Sayu iterations
├── src/
│   ├── render_typography.py       # Modular 3D macro code-editor renderer
│   └── songs/                     # Per-song lyric timestamps & camera curves
│       ├── bola_mata_sayu.py
│       ├── benar_salah.py
│       └── segampang_kuwi.py
├── requirements.txt
└── README.md
```

## Rendered Videos

| Song | Duration | Output | Notes |
|---|---|---|---|
| **Bola Mata Sayu** | `25.07 s` | [tipografi_coding_cinematic.mp4](outputs/videos/tipografi_coding_cinematic.mp4) | [TYPOGRAPHY_NOTES.md](docs/TYPOGRAPHY_NOTES.md) |
| **Benar Salah, Hanyalah Salah** (DNANDA) | `60.00 s` | [tipografi_coding_benar_salah.mp4](outputs/videos/tipografi_coding_benar_salah.mp4) | [TYPOGRAPHY_NOTES_BENAR_SALAH.md](docs/TYPOGRAPHY_NOTES_BENAR_SALAH.md) |
| **DJ Segampang Kuwi Caramu** (*Tanpo Tresnamu* + `bang jek` end card) | `33.60 s` | [tipografi_coding_segampang_kuwi_caramu.mp4](outputs/videos/tipografi_coding_segampang_kuwi_caramu.mp4) | [TYPOGRAPHY_NOTES_SEGAMPANG_KUWI.md](docs/TYPOGRAPHY_NOTES_SEGAMPANG_KUWI.md) |

## Requirements

- Python 3.11+
- `ffmpeg` on `PATH`
- `Ubuntu Mono` variable font (`UbuntuMono[wght].ttf`, falls back to `consola.ttf` on Windows)

```sh
pip install -r requirements.txt
```

## Usage

Render a full video using one of the song configs:

```sh
# Bola Mata Sayu (default)
python src/render_typography.py --song src/songs/bola_mata_sayu.py

# Benar Salah, Hanyalah Salah
python src/render_typography.py --song src/songs/benar_salah.py

# DJ Segampang Kuwi Caramu (includes "bang jek" end card)
python src/render_typography.py --song src/songs/segampang_kuwi.py
```

Render preview frames only at specific timestamps (seconds):

```sh
python src/render_typography.py --song src/songs/segampang_kuwi.py --preview 6.2,30.45,32.6
```
