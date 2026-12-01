"""Song config: "Benar Salah, Hanyalah Salah" — DNANDA (60 s clip).

Lyrics (chorus), verified against published lyrics; word timings from
faster-whisper large-v3 on the full mix, hand-corrected where Whisper misheard
("Biasalah di bertemu" -> "Biar salah di matamu"):

    Biar ku pergi
    Meninggalkan tempat untuk yang lain
    Kalau memang harus begini akhirnya
    Biar salah di matamu
    Mungkin benarku ada
    Di hati yang lain  (x3)

Usage:  set TYPO_SONG=<this file> && python render_typography.py
"""
import os

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO = os.path.join(_ROOT, "assets", "audio", "Benar Salah Hanyalah Salah.mp3")
assert os.path.exists(AUDIO), AUDIO
OUT = os.path.join(_ROOT, "outputs", "videos", "tipografi_coding_benar_salah.mp4")
DUR = 60.0
FADE_OUT = 1.0
FILE_NAME = "benarSalah.ts"
FUNC_NAME = "benarSalah"

HEADER = "export function benarSalah(\n  aku: Soul,\n) {\n"

EVENTS = [
    (1.86, 3.26, "  biar"),                # Biar
    (3.26, 4.24, "Ku"),                    # ku
    (4.24, 6.46, ".pergi();"),             # pergi
    (8.68, 10.08, "\n  meninggalkan("),    # Meninggalkan
    (10.08, 10.70, "tempat)"),             # tempat
    (10.70, 11.32, "\n    .untuk("),       # untuk
    (11.32, 12.16, "yang"),                # yang
    (12.16, 13.12, "Lain);"),              # lain
    (14.28, 15.32, "\n\n  if ("),          # Kalau
    (15.32, 16.04, "memang"),              # memang
    (16.04, 17.28, ".harus("),             # harus
    (17.28, 18.70, "begini)) {"),          # begini
    (18.70, 20.24, "\n    akhirnya();"),   # akhirnya
    (20.60, 21.00, "\n  }"),
    (22.04, 22.70, "\n\n  biar"),          # Biar
    (22.70, 23.44, "Salah"),               # salah
    (23.44, 24.40, ".di"),                 # di
    (24.40, 25.24, "Matamu();"),           # matamu
    (25.24, 26.96, "\n  mungkin"),         # Mungkin
    (26.96, 28.06, ".benarKu"),            # benarku
    (28.06, 28.80, ".ada("),               # ada
    (28.80, 29.84, "\n    di"),            # Di
    (29.84, 30.74, "Hati("),               # hati
    (30.74, 30.96, "yang"),                # yang
    (30.96, 32.42, "Lain),"),              # lain
    (32.42, 34.76, "\n    di"),            # Di (held)
    (34.76, 37.80, "Hati("),               # hati (melisma)
    (37.80, 38.34, "yang"),                # yang
    (38.34, 39.76, "Lain),"),              # lain
    (42.44, 43.84, "\n    di"),            # Di
    (43.84, 45.24, "Hati("),               # hati
    (45.24, 45.64, "yang"),                # yang
    (45.64, 47.46, "Lain),"),              # lain
    (47.90, 48.50, "\n  );\n}"),
    (49.20, 54.00, "\n// benar salah, hanyalah salah"),   # outro: the title, as a comment
]

POPUPS = {
    "pergi": ["pergi", "pergilah", "pulang"],
    "harus": ["harus", "haruskah", "hampa"],
    "benarKu": ["benarKu", "benarMu", "bersalah"],
}

# ---- camera (time, value); eased with quintic smoothstep between keys
SCALE_K = [(0, 0.38), (1.8, 1.00), (6.45, 1.08), (7.3, 0.44), (8.0, 0.44), (8.9, 1.10),
           (13.15, 1.16), (13.7, 0.82), (14.4, 1.10), (20.25, 1.20), (21.0, 0.42), (21.3, 0.42),
           (22.1, 1.12), (28.8, 1.22), (32.4, 1.25), (39.75, 1.45), (40.7, 0.40), (41.5, 0.40),
           (42.4, 1.20), (47.5, 1.35), (48.2, 0.90), (49.2, 1.15), (54.0, 1.22), (56.6, 0.36),
           (60.0, 0.34)]
ROLL_K = [(0, -9), (4, -5), (6.5, -7), (8.0, 3), (13.2, 5), (14.4, -6), (20.3, -2), (22.1, 5),
          (28.8, 3), (32.4, -6), (39.8, -1), (42.4, 5), (47.6, 2), (49.2, -4), (54, -2), (57, 0)]
YAW_K = [(0, 24), (6.5, 16), (8.0, -14), (13.2, -10), (14.4, 18), (20.3, 6), (22.1, -18), (28.8, -12),
         (32.4, 14), (39.8, 4), (42.4, -16), (47.6, -6), (49.2, 12), (54, 10), (57, 3)]
PITCH_K = [(0, 18), (6.5, 12), (8.0, 14), (14.4, 12), (20.3, 5), (22.1, 14), (32.4, 10), (39.8, 4),
           (42.4, 13), (49.2, 10), (54, 6), (57, 2)]
ANCHOR_X_K = [(0, 0.55), (1.8, 0.64), (6.5, 0.62), (7.3, 0.5), (8.9, 0.6), (14.4, 0.64), (20.6, 0.5),
              (22.1, 0.6), (32.4, 0.64), (40.2, 0.5), (42.4, 0.6), (49.2, 0.62), (55.5, 0.5)]
ANCHOR_Y_K = [(0, 0.50), (1.8, 0.53), (7.3, 0.5), (8.9, 0.53), (20.6, 0.5), (22.1, 0.53), (40.2, 0.5),
              (42.4, 0.53), (55.5, 0.5)]
