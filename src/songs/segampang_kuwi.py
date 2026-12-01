"""Song config: "DJ Segampang Kuwi Caramu" — reff of "Tanpo Tresnamu" (Denny Caknan), DJ remix clip (29.4 s).

Lyrics (reff, Javanese), text from published lyrics. Whisper could not transcribe the
processed DJ vocal, so word timings come from forced alignment (faster-whisper
large-v3 with the known lyric as decoder prefix; 4 runs — jw/id x full/band-passed —
agreed within ~0.2 s). Line 2's start was corrected to the 7.53 s phrase grid that
lines 1, 3, 4 follow (4.1 / 11.6 / 19.2 / 26.7 s).

    Segampang kuwi caramu
    Ngapusi roso atimu
    Saiki aku dewe neng kene
    Ming sepi tanpo tresnamu

The clip's audio fades out at ~28.8 s; the video runs on 4 s past it for the
wide reveal and the "bang jek" end card (audio is padded with silence).
"""
import os

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO = os.path.join(_ROOT, "assets", "audio", "dj segampang kuwi caramu.mp3")
assert os.path.exists(AUDIO), AUDIO
OUT = os.path.join(_ROOT, "outputs", "videos", "tipografi_coding_segampang_kuwi_caramu.mp4")
DUR = 33.6
FILE_NAME = "segampangKuwi.ts"
FUNC_NAME = "segampangKuwi"

HEADER = ""   # typed live during the 4 s DJ intro

EVENTS = [
    (0.35, 1.55, "export function "),
    (1.60, 2.60, "segampangKuwi("),
    (2.70, 3.30, "\n  aku: Ati,"),
    (3.40, 3.90, "\n) {"),
    (4.10, 5.50, "\n  segampang"),        # Segampang
    (5.50, 6.62, ".kuwi("),               # kuwi
    (6.62, 8.60, "caramu);"),             # caramu
    (11.60, 13.20, "\n  ngapusi("),       # Ngapusi
    (13.20, 14.18, "roso"),               # roso
    (14.18, 16.25, ".atimu);"),           # atimu
    (19.17, 20.57, "\n\n  saiki"),        # Saiki
    (20.57, 21.59, ".aku"),               # aku
    (21.59, 22.70, ".dewe"),              # dewe
    (22.70, 24.50, "\n    .neng"),        # neng
    (24.50, 25.23, "Kene()"),             # kene
    (26.70, 27.94, "\n    .ming"),        # Ming
    (27.94, 28.77, "Sepi("),              # sepi
    (28.77, 29.10, "tanpo"),              # tanpo
    (29.10, 29.60, "Tresnamu);"),         # tresnamu
    (29.75, 30.00, "\n}"),
]

POPUPS = {
    "kuwi": ["kuwi", "kowe", "kuwat"],
    "atimu": ["atimu", "atiku", "ayumu"],
    "dewe": ["dewe", "dewean", "dino"],
}

# Signature end card requested by the user: "bang jek".
ENDCARD = dict(
    start=30.70,
    kicker="// dibuat oleh",
    kicker_at=0.40,
    title="bang jek",
    title_at=0.85,
    per_char=0.09,
    fade_out=0.45,
    colors=[(236, 242, 255)] * 4 + [(236, 242, 255)] + [(204, 120, 230)] * 3,
)

# ---- camera (time, value)
SCALE_K = [(0, 0.42), (1.0, 0.95), (4.0, 1.02), (8.6, 1.10), (9.4, 0.38), (10.6, 0.38), (11.5, 1.12),
           (16.3, 1.20), (17.0, 0.37), (18.3, 0.37), (19.1, 1.12), (25.2, 1.22), (25.8, 0.86),
           (26.6, 1.18), (29.75, 1.32), (30.40, 0.35), (33.6, 0.34)]
ROLL_K = [(0, -8), (4, -5), (9.5, 2), (11.5, 5), (16.5, -1), (19.1, -6), (25.5, 2), (26.6, 5), (30.4, 0)]
YAW_K = [(0, 22), (4, 16), (9.5, -6), (11.5, -16), (16.5, 4), (19.1, 18), (25.5, -8), (26.6, -16),
         (29.75, -10), (30.4, 2)]
PITCH_K = [(0, 16), (4, 12), (9.5, 4), (11.5, 14), (16.5, 3), (19.1, 13), (26.6, 12), (30.4, 2)]
ANCHOR_X_K = [(0, 0.55), (1.0, 0.62), (8.7, 0.62), (9.5, 0.5), (11.5, 0.6), (16.5, 0.5), (19.1, 0.64),
              (25.5, 0.6), (30.3, 0.5)]
ANCHOR_Y_K = [(0, 0.52), (9.5, 0.5), (11.5, 0.53), (16.5, 0.5), (19.1, 0.53), (30.3, 0.5)]
