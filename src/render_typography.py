"""
Cinematic code-typing lyric video ("tipografi coding") — renderer.

Reference style : ssstik.io_1796039585557.mp4 (macro camera on a code editor,
                  lyrics typed as TypeScript, shallow depth of field).
Audio           : ssstik.io_1796036419357.mp3

Typography decisions (from skills/ — see video/TYPOGRAPHY_NOTES.md):
  * typeface-selection : role = code -> monospace with disambiguated forms.
                         Ubuntu Mono (humanist mono, large x-height ~0.52em,
                         open apertures) — warm voice for a love song, and it
                         matches the reference's editor face.
  * typography-accessibility : Medium weight (not Regular) because thin strokes
                         lose effective contrast once DOF blur / bloom / video
                         compression are applied. Every syntax colour on the
                         background is checked >= 4.5:1 (see contrast_report()).
  * motion-typography  : text animates INTO rest; camera moves are eased and
                         mostly happen between phrases; cursor blink is 1 Hz and
                         beat "punches" are spaced >= 0.35 s, so nothing exceeds
                         the WCAG 2.3.1 three-flashes-per-second limit.
  * hierarchy-and-scale: one size for code; hierarchy carried by focus (sharp vs
                         defocused), colour and the active-line band, not by size.

Usage:  python render_typography.py [--preview t1,t2,...] [--workers N]
"""
import math, os, sys, subprocess, argparse
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "assets", "audio", "Bola Mata Sayu.mp3")
OUT = os.path.join(ROOT, "outputs", "videos", "tipografi_coding_cinematic.mp4")
FONT_PATH = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Microsoft\Windows\Fonts\UbuntuMono[wght].ttf")
if not os.path.exists(FONT_PATH):
    FONT_PATH = r"C:\Windows\Fonts\consola.ttf"

W, H, FPS = 1080, 1920, 30
DUR = 25.077
NFRAMES = int(round(DUR * FPS))

# ----------------------------------------------------------------------------
# Typesetting
# ----------------------------------------------------------------------------
F = 132                      # page font size (px on the page texture)
LH = int(round(F * 1.55))    # line pitch on the page — editor-style open leading
PAD_X = 170
TOP = 360                    # room for tab bar + breadcrumbs

BG = (7, 9, 13)
PAL = {
    "kw":    (204, 120, 230),   # export / async / function / const
    "fn":    (97, 175, 239),    # function & method names
    "type":  (86, 196, 206),    # Soul, properties
    "decl":  (229, 192, 123),   # const declaration name
    "obj":   (238, 102, 118),   # objects / receivers
    "param": (232, 160, 102),   # parameters / arguments
    "punc":  (150, 158, 172),
    "br1":   (229, 192, 123),   # bracket pair colourisation (VS Code style)
    "br2":   (204, 120, 230),
    "br3":   (97, 175, 239),
    "plain": (222, 226, 232),
}

HEADER = "export async function sebuahJanji(\n  kita: Soul[],\n) {\n"
FILE_NAME = "sebuahJanji.ts"
FUNC_NAME = "sebuahJanji"

# (start, end, text) — word timings from faster-whisper (large-v3) on the song,
# hand-tuned. Leading "\n" + indentation is entered instantly (auto-indent).
EVENTS = [
    (0.30, 1.64, "  const berjanji"),      # Berjanji
    (1.64, 2.50, "Pula = "),               # pula
    (2.50, 3.14, "kami"),                  # kami
    (3.14, 5.06, "\n    .bertemu("),       # bertemu
    (5.06, 6.20, "besok"),                 # besok
    (6.20, 6.74, "Hari)"),                 # hari
    (6.74, 7.88, "\n    .di"),             # di
    (7.88, 8.84, "Tempat("),               # tempat
    (8.84, 9.70, "yang"),                  # yang
    (9.70, 10.30, "Mungkin)"),             # mungkin
    (10.30, 11.36, "\n    .jadi"),         # jadi
    (11.36, 12.44, "Saksi();"),            # saksi
    (12.44, 15.04, "\n\n  bola"),          # Bola
    (15.04, 17.32, "Matamu"),              # matamu
    (17.32, 19.62, ".sayu"),               # sayu
    (19.62, 21.14, "\n    .memandangku("), # memandangku
    (21.14, 21.92, "dengan"),              # dengan
    (21.92, 23.02, ".rayu);"),             # rayu
    (23.30, 23.60, "\n}"),
]

POPUPS = {  # autocomplete popups shown while a method name after "." is typed
    "bertemu": ["bertemu", "berjanji", "bersama"],
    "memandangku": ["memandangku", "memelukku", "menantimu"],
}

KEYWORDS = {"export", "async", "function", "const", "return", "await", "if", "else", "let", "for", "of", "while"}
COMMENT_COL = (106, 153, 85)   # comments (// ...) — VS Code green, muted
FADE_OUT = 0.8                 # seconds of fade at the end
# Optional end card (screen-space signature), e.g.
#   ENDCARD = dict(start=26.0, kicker="// dibuat oleh", title="bang jek")
ENDCARD = None

# ---- per-song config: pass --song <path> or set env TYPO_SONG=<path> to override
_song_path = os.environ.get("TYPO_SONG")
if not _song_path and "--song" in sys.argv:
    _si = sys.argv.index("--song")
    if _si + 1 < len(sys.argv):
        _song_path = sys.argv[_si + 1]
_CFG = None
if _song_path:
    import importlib.util
    _spec = importlib.util.spec_from_file_location("typo_song", _song_path)
    _CFG = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_CFG)


def _apply_cfg():
    if _CFG is not None:
        globals().update({k: v for k, v in vars(_CFG).items() if k.isupper()})


_apply_cfg()
NFRAMES = int(round(DUR * FPS))


def build_doc():
    text = HEADER + "".join(e[2] for e in EVENTS)
    T = [-1e9] * len(HEADER)
    rng = np.random.default_rng(7)
    for (s, e, chunk) in EVENTS:
        # instant part: leading newlines + indentation
        k = 0
        while k < len(chunk) and chunk[k] == "\n":
            k += 1
        if k:
            while k < len(chunk) and chunk[k] == " ":
                k += 1
        inst, typed = chunk[:k], chunk[k:]
        T += [s] * len(inst)
        n = len(typed)
        if n:
            span = min((e - s) * 0.88, n * 0.24)     # long sung notes -> slower typing, capped
            span = max(span, n * 0.035)
            w = 1.0 + 0.45 * rng.standard_normal(n)  # humanised key rhythm
            w = np.clip(w, 0.35, 2.0)
            c = np.cumsum(w) / w.sum()
            c = np.concatenate([[0.0], c[:-1]])
            T += list(s + 0.02 + span * c)
    assert len(T) == len(text)
    return text, np.array(T)


def highlight(text):
    cols = [PAL["plain"]] * len(text)
    i, depth = 0, 0
    prev_ident = ""
    while i < len(text):
        ch = text[i]
        if text.startswith("//", i):          # line comment
            j = text.find("\n", i)
            j = len(text) if j < 0 else j
            for k in range(i, j):
                cols[k] = COMMENT_COL
            i = j
            continue
        if ch.isalpha() or ch == "_":
            j = i
            while j < len(text) and (text[j].isalnum() or text[j] == "_"):
                j += 1
            word = text[i:j]
            before = text[i - 1] if i > 0 else ""
            after = text[j] if j < len(text) else ""
            if word in KEYWORDS:
                c = PAL["kw"]
            elif prev_ident == "function":
                c = PAL["fn"]
            elif prev_ident == "const":
                c = PAL["decl"]
            elif before == "." and after == "(":
                c = PAL["fn"]
            elif before == ".":
                c = PAL["type"]
            elif after == "(":
                c = PAL["fn"]
            elif after == ":":
                c = PAL["param"]
            elif word[:1].isupper():
                c = PAL["type"]
            elif before == "(":
                c = PAL["param"]
            else:
                c = PAL["obj"]
            for k in range(i, j):
                cols[k] = c
            prev_ident = word
            i = j
            continue
        if ch in "([{":
            cols[i] = PAL[("br1", "br2", "br3")[depth % 3]]
            depth += 1
        elif ch in ")]}":
            depth -= 1
            cols[i] = PAL[("br1", "br2", "br3")[depth % 3]]
        elif not ch.isspace():
            cols[i] = PAL["punc"]
        i += 1
    return cols


def rel_lum(c):
    def ch(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((rel_lum(a), rel_lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def contrast_report():
    hl = (20, 25, 34)
    d = dict(PAL, comment=COMMENT_COL)
    return {k: (round(contrast(v, BG), 2), round(contrast(v, hl), 2)) for k, v in d.items()}


TEXT, TIMES = build_doc()
COLORS = highlight(TEXT)
# layout: line / col for every char
LINE, COL = [], []
_l = _c = 0
for ch in TEXT:
    LINE.append(_l); COL.append(_c)
    if ch == "\n":
        _l += 1; _c = 0
    else:
        _c += 1
NLINES = _l + 1
LINES_TXT = TEXT.split("\n")
MAXCOLS = max(len(s) for s in LINES_TXT)

_font_cache = {}


def font(size, weight="Medium"):
    key = (size, weight)
    if key not in _font_cache:
        f = ImageFont.truetype(FONT_PATH, size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        _font_cache[key] = f
    return _font_cache[key]


FONT = font(F)
CW = FONT.getlength("a")
GUTTER = 5 * CW
PW = int(PAD_X * 2 + GUTTER + (MAXCOLS + 3) * CW)
PH = int(TOP + NLINES * LH + 700)


def char_xy(line, col):
    """page coords: (x of char cell left, y of line centre)"""
    return PAD_X + GUTTER + col * CW, TOP + line * LH + LH / 2


def caret_at(t):
    n = int(np.searchsorted(TIMES, t, side="right"))  # visible char count (TIMES sorted)
    if n == 0:
        return 0, 0, n
    i = n - 1
    if TEXT[i] == "\n":
        return LINE[i] + 1, 0, n
    return LINE[i], COL[i] + 1, n


assert np.all(np.diff(TIMES) >= 0)

# popups: find method identifiers
POPUP_SPANS = []
for name, items in POPUPS.items():
    idx = TEXT.find("." + name)
    if idx >= 0:
        s = TIMES[idx + 1]
        e = TIMES[idx + len(name)] + 0.25
        POPUP_SPANS.append((s, e, LINE[idx], COL[idx] + 1, name, items))

# ----------------------------------------------------------------------------
# Camera
# ----------------------------------------------------------------------------

def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def keyed(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * smooth((t - t0) / (t1 - t0))
    return keys[-1][1]


SCALE_K = [(0, 0.40), (1.3, 1.00), (6.5, 1.08), (12.25, 1.12), (13.1, 0.50), (13.8, 0.48),
           (14.9, 1.14), (22.9, 1.30), (24.4, 0.34), (25.2, 0.33)]
ROLL_K = [(0, -9), (3.2, -5), (7.5, -7.5), (12.25, -4), (13.4, 1.5), (15, 4), (19.5, 6), (22.9, 3.5), (24.6, 0)]
YAW_K = [(0, 24), (6.5, 16), (12.25, 18), (13.4, 4), (14.9, -16), (22.9, -11), (24.6, 4)]
PITCH_K = [(0, 18), (6.5, 12), (12.25, 13), (13.4, 4), (14.9, 14), (22.9, 9), (24.6, 2)]
ANCHOR_X_K = [(0, 0.55), (1.3, 0.64), (12.25, 0.64), (13.4, 0.5), (14.9, 0.58), (22.9, 0.6), (24.6, 0.5)]
ANCHOR_Y_K = [(0, 0.50), (1.3, 0.53), (12.25, 0.53), (13.4, 0.5), (14.9, 0.52), (24.6, 0.5)]
FOCAL = 1500.0
_apply_cfg()   # song config may replace the camera keys above

def detect_beats():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", AUDIO, "-ac", "1", "-ar", "11025", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    sr, hop, nfft = 11025, 110, 1024
    freqs = np.fft.rfftfreq(nfft, 1 / sr)
    band = (freqs > 35) & (freqs < 160)
    win = np.hanning(nfft)
    env = []
    for i in range(0, len(x) - nfft, hop):
        env.append(np.abs(np.fft.rfft(x[i:i + nfft] * win))[band].sum())
    env = np.array(env)
    on = np.maximum(np.diff(env, prepend=env[0]), 0)
    on = np.convolve(on, np.ones(3) / 3, "same")
    thr = on.mean() + 1.8 * on.std()
    beats, last = [], -9
    for i in range(1, len(on) - 1):
        t = (i * hop + nfft / 2) / sr
        if on[i] > thr and on[i] >= on[i - 1] and on[i] >= on[i + 1] and t - last > 0.35:
            beats.append(t); last = t
    return np.array(beats)


def simulate_camera():
    beats = detect_beats()
    dt = 1.0 / FPS
    pos = None
    vel = np.zeros(2)
    states = []
    omega, zeta = 5.5, 0.92
    for f in range(NFRAMES):
        t = f * dt
        line, col, n = caret_at(t)
        cx, cy = char_xy(line, col)
        # code-block centre for wide shots
        maxline = max(line, 2)
        bx = PAD_X + (GUTTER + MAXCOLS * CW) / 2
        by = TOP + (maxline + 1) * LH / 2
        scale = keyed(SCALE_K, t)
        wide = min(max((1.0 - scale) / 0.55, 0.0), 1.0)
        wide = smooth(wide)
        target = np.array([cx + (bx - cx) * wide, cy + (by - cy) * wide])
        if pos is None:
            pos = target.copy()
        for _ in range(4):  # spring sub-steps
            h = dt / 4
            acc = omega ** 2 * (target - pos) - 2 * zeta * omega * vel
            vel += acc * h
            pos += vel * h
        punch = 0.0
        if len(beats):
            d = t - beats[beats <= t + 1e-6][-1] if np.any(beats <= t) else 9
            punch = math.exp(-d / 0.16) if d < 1.0 else 0.0
        s = scale * (1 + 0.028 * punch * (1 - wide))
        s *= 1 + 0.012 * math.sin(2 * math.pi * 0.09 * t)
        hand_r = 0.35 * math.sin(2 * math.pi * 0.13 * t + 1) + 0.18 * math.sin(2 * math.pi * 0.37 * t)
        hx = 6 * math.sin(2 * math.pi * 0.21 * t) + 3 * math.sin(2 * math.pi * 0.53 * t + 2)
        hy = 5 * math.sin(2 * math.pi * 0.17 * t + 0.7) + 3 * math.sin(2 * math.pi * 0.41 * t + 1)
        states.append(dict(
            t=t, fx=pos[0], fy=pos[1], scale=s, wide=wide, punch=punch,
            roll=keyed(ROLL_K, t) + hand_r, yaw=keyed(YAW_K, t), pitch=keyed(PITCH_K, t),
            sx=keyed(ANCHOR_X_K, t) * W + hx, sy=keyed(ANCHOR_Y_K, t) * H + hy,
            caret_line=line, caret_col=col, n=n,
        ))
    return states


def rot(roll, yaw, pitch):
    r, y, p = map(math.radians, (roll, yaw, pitch))
    Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    return Rz @ Rx @ Ry


def project(st, pts):
    R = rot(st["roll"], st["yaw"], st["pitch"])
    D = FOCAL / st["scale"]
    out = []
    for (u, v) in pts:
        P = R @ np.array([u - st["fx"], v - st["fy"], 0.0])
        z = max(D + P[2], 50.0)
        out.append((st["sx"] + FOCAL * P[0] / z, st["sy"] + FOCAL * P[1] / z))
    return np.array(out, np.float32)


# ----------------------------------------------------------------------------
# Page drawing
# ----------------------------------------------------------------------------

def lerp_c(a, b, k):
    return tuple(int(round(a[i] + (b[i] - a[i]) * k)) for i in range(3))


def draw_page(st):
    t = st["t"]
    img = Image.new("RGB", (PW, PH), BG)
    d = ImageDraw.Draw(img)
    small = font(int(F * 0.44), "Regular")
    # tab bar + breadcrumbs (only really visible in wide shots)
    tabw = int(150 + small.getlength(FILE_NAME) + 90)
    d.rectangle([0, 0, PW, 128], fill=(4, 5, 8))
    d.rectangle([0, 0, tabw, 128], fill=BG)
    d.rectangle([0, 0, tabw, 5], fill=(97, 175, 239))
    d.text((70, 66), "TS", font=small, fill=(49, 120, 198), anchor="lm")
    d.text((150, 66), FILE_NAME, font=small, fill=(210, 214, 222), anchor="lm")
    d.ellipse([tabw - 80, 56, tabw - 58, 78], fill=(200, 205, 215))
    d.text((PAD_X, 200), f"src  ›  lagu  ›  {FILE_NAME}  ›  ƒ {FUNC_NAME}", font=small,
           fill=(110, 117, 130), anchor="lm")

    line, col, n = st["caret_line"], st["caret_col"], st["n"]
    # active-line band (eases to the new line)
    prev_y = line
    if n > 0 and TEXT[n - 1] == "\n":
        age = t - TIMES[n - 1]
        prev_y = line - 1 + smooth(age / 0.14)
    by = TOP + prev_y * LH
    d.rectangle([0, by, PW, by + LH], fill=(18, 23, 32))
    d.rectangle([0, by, PW, by + 3], fill=(30, 37, 50))
    d.rectangle([0, by + LH - 3, PW, by + LH], fill=(30, 37, 50))

    # line numbers
    lnf = font(int(F * 0.62), "Regular")
    for L in range(min(line, NLINES - 1) + 1):
        y = TOP + L * LH + LH / 2
        c = (150, 158, 172) if L == line else (52, 58, 72)
        d.text((PAD_X + 3 * CW, y), str(L + 1), font=lnf, fill=c, anchor="rm")

    # code text — run-grouped, with fresh characters drawn hot
    base_off = F * 0.27
    i = 0
    while i < n:
        ch = TEXT[i]
        if ch == "\n" or ch == " ":
            i += 1
            continue
        age = t - TIMES[i]
        if age < 0.22:
            k = 0.4 + 0.6 * smooth(age / 0.05)
            hot = 0.55 * (1 - smooth(age / 0.22))
            c = lerp_c(BG, lerp_c(COLORS[i], (255, 255, 255), hot), k)
            x, y = char_xy(LINE[i], COL[i])
            d.text((x, y + base_off), ch, font=FONT, fill=c, anchor="ls")
            i += 1
            continue
        j = i
        while (j < n and TEXT[j] not in "\n" and COLORS[j] == COLORS[i]
               and t - TIMES[j] >= 0.22):
            j += 1
        x, y = char_xy(LINE[i], COL[i])
        d.text((x, y + base_off), TEXT[i:j], font=FONT, fill=COLORS[i], anchor="ls")
        i = j

    # autocomplete popup
    pf = font(int(F * 0.5), "Regular")
    pcw = pf.getlength("a")
    for (s, e, L, C, name, items) in POPUP_SPANS:
        if s <= t <= e:
            a = smooth((t - s) / 0.08) * (1 - smooth((t - e + 0.08) / 0.08))
            typed = sum(1 for k in range(len(name)) if TIMES[TEXT.find("." + name) + 1 + k] <= t)
            x0, yc = char_xy(L, C)
            x0 -= 40
            y0 = yc + LH * 0.55
            rowh = int(F * 0.78)
            wbox = int(pcw * 16 + 120)
            ov = Image.new("RGBA", (wbox, rowh * len(items) + 16), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.rounded_rectangle([0, 0, wbox - 1, rowh * len(items) + 15], 14,
                                 fill=(22, 27, 36, 255), outline=(52, 60, 76, 255), width=3)
            for r, it in enumerate(items):
                ry = 8 + r * rowh
                if r == 0:
                    od.rectangle([3, ry, wbox - 4, ry + rowh], fill=(16, 56, 92, 255))
                od.rounded_rectangle([24, ry + rowh / 2 - 16, 56, ry + rowh / 2 + 16], 6,
                                     fill=(184, 120, 230, 255))
                m = min(typed, len(it)) if it.startswith(name[:typed]) else 0
                od.text((80, ry + rowh / 2), it[:m], font=pf, fill=(48, 170, 255, 255), anchor="lm")
                od.text((80 + pcw * m, ry + rowh / 2), it[m:], font=pf, fill=(214, 218, 226, 255),
                        anchor="lm")
            if a < 1:
                ov.putalpha(ov.getchannel("A").point(lambda v: int(v * a)))
            img.paste(ov, (int(x0), int(y0)), ov)

    # caret
    cx, cy = char_xy(line, col)
    last = TIMES[n - 1] if n > 0 else 0
    idle = t - last
    alpha = 1.0
    if idle > 0.55:
        alpha = 0.5 + 0.5 * math.cos(2 * math.pi * (idle - 0.55) * 1.0)   # 1 Hz, smooth
    cc = lerp_c(BG, (232, 242, 255), alpha)
    d.rectangle([cx + 2, cy - F * 0.58, cx + 2 + F * 0.1, cy + F * 0.48], fill=cc)
    return img


# ----------------------------------------------------------------------------
# Frame compositing
# ----------------------------------------------------------------------------
_G = {}


def _globals():
    if not _G:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _G["xx"], _G["yy"] = xx, yy
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2)
        _G["vig"] = np.clip(1 - 0.62 * np.clip(r - 0.25, 0, None) ** 1.6, 0, 1)[..., None].astype(np.float32)
        rng = np.random.default_rng(3)
        _G["grain"] = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    return _G


def render_frame(st):
    G = _globals()
    t = st["t"]
    page = draw_page(st)
    pts = [(0, 0), (PW, 0), (PW, PH), (0, PH)]
    dst = project(st, pts)
    src = np.array(pts, np.float32)
    # mip-level for minification to avoid aliasing
    eff = st["scale"]
    arr = np.asarray(page)
    if eff < 0.75:
        k = max(eff / 0.9, 0.2)
        arr = cv2.resize(arr, (int(PW * k), int(PH * k)), interpolation=cv2.INTER_AREA)
        src = src * k
    Hm = cv2.getPerspectiveTransform(src, dst)
    frame = cv2.warpPerspective(arr, Hm, (W, H), flags=cv2.INTER_CUBIC,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=BG)
    img = frame.astype(np.float32) / 255.0

    # ---- depth of field around the caret line
    cl, cc = st["caret_line"], st["caret_col"]
    p0 = char_xy(cl, cc)
    pp = project(st, [p0, (p0[0] + 6 * CW, p0[1]), (p0[0], p0[1] + LH)])
    c0 = pp[0]
    dirv = pp[1] - pp[0]
    dirv /= (np.linalg.norm(dirv) + 1e-6)
    lh_s = float(np.linalg.norm(pp[2] - pp[0]))
    dx, dy = G["xx"] - c0[0], G["yy"] - c0[1]
    perp = np.abs(dx * dirv[1] - dy * dirv[0])
    along = np.abs(dx * dirv[0] + dy * dirv[1])
    w = np.clip((perp - 0.5 * lh_s) / (2.4 * lh_s), 0, 1)
    w = np.maximum(w, 0.75 * np.clip((along - 3.2 * lh_s) / (6.0 * lh_s), 0, 1))
    amount = smooth((st["scale"] - 0.55) / 0.4)
    w = (w * amount)[..., None]
    if amount > 0.01:
        sa = max(lh_s * 0.05, 1.0)
        sb = max(lh_s * 0.14, 2.0)
        half = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        bA = cv2.resize(cv2.GaussianBlur(half, (0, 0), sa / 2), (W, H), interpolation=cv2.INTER_LINEAR)
        q = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bB = cv2.resize(cv2.GaussianBlur(q, (0, 0), sb / 4), (W, H), interpolation=cv2.INTER_LINEAR)
        w1 = np.clip(w * 2, 0, 1)
        w2 = np.clip(w * 2 - 1, 0, 1)
        img = img * (1 - w1) + bA * w1
        img = img * (1 - w2) + bB * w2

    # ---- end card (signature) — drawn before bloom so the title glows too
    if ENDCARD and t >= ENDCARD["start"]:
        img = draw_endcard(img, t)

    # ---- bloom + anamorphic streak (caret and fresh glyphs glow)
    q = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(q - 0.42, 0, None)
    bloom = cv2.GaussianBlur(br, (0, 0), 6) * 0.9 + cv2.GaussianBlur(br, (0, 0), 22) * 0.9
    streak_src = np.clip(q - 0.72, 0, None)
    streak = cv2.GaussianBlur(streak_src, (0, 0), sigmaX=60, sigmaY=1.2) * 2.4
    streak *= np.array([0.55, 0.75, 1.0], np.float32)
    glow = cv2.resize(bloom * (1 + 0.35 * st["punch"]) + streak, (W, H), interpolation=cv2.INTER_LINEAR)
    img = img + glow * 0.55

    # ---- chromatic aberration (radial, edges only)
    def scale_ch(ch, s):
        M = np.array([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * H / 2]], np.float32)
        return cv2.warpAffine(ch, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    img[..., 0] = scale_ch(img[..., 0].copy(), 1.0045)
    img[..., 2] = scale_ch(img[..., 2].copy(), 0.9955)

    # ---- grade: cool shadows, gentle S-curve, vignette, grain
    img = img * G["vig"]
    img = img + np.array([0.004, 0.007, 0.013], np.float32) * (1 - img)
    img = np.clip(img, 0, 1)
    img = img * img * (3 - 2 * img) * 0.35 + img * 0.65
    g = G["grain"][int(t * FPS) % 6]
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    img = img + g * 0.012

    # ---- fades (with an end card, hold or optionally fade gently at the tail)
    if ENDCARD:
        fo = ENDCARD.get("fade_out", 0.0)
        fade = smooth(t / 0.45) * (1 - smooth((t - (DUR - fo - 0.04)) / fo) if fo > 0 else 1.0)
    else:
        fade = smooth(t / 0.45) * (1 - smooth((t - (DUR - FADE_OUT - 0.05)) / FADE_OUT))
    img = img * fade
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def draw_endcard(img, t):
    """Screen-space signature card.

    Typography (skills): display role -> same family as the code (one-family
    pairing, contrast by weight: Bold title vs Regular kicker); the title is
    sized from the frame width (~70 % of 1080 px for 8 monospace cells) rather
    than a fixed constant; kicker and title share one left alignment axis; the
    line is positioned from its *final* width so typing never re-centres it
    (no reflow while being read); after typing it rests, caret blinks at 1 Hz.
    """
    ec = ENDCARD
    te = t - ec["start"]
    # background: code recedes into a dark, defocused texture
    kb = smooth(te / 0.8)
    q = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    blur = cv2.resize(cv2.GaussianBlur(q, (0, 0), 9), (W, H), interpolation=cv2.INTER_LINEAR)
    img = img * (1 - kb) + blur * 0.16 * kb

    title, kicker = ec["title"], ec.get("kicker", "")
    n = len(title)
    TS = int(ec.get("size", (W * 0.70) / (n * 0.5)))   # Ubuntu Mono advance = 0.5 em
    ft = font(TS, "Bold")
    fk = font(max(int(TS * 0.30), 28), "Regular")
    adv = ft.getlength("a")
    kadv = fk.getlength("a")
    x0 = (W - n * adv) / 2
    base = H * 0.53
    kbase = base - TS * 0.95

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    t_k = ec.get("kicker_at", 0.5)
    t_t = ec.get("title_at", 1.15)
    per = ec.get("per_char", 0.095)

    def glyph(dr, x, y, ch, col, age, fnt):
        if age < 0 or ch == " ":
            return
        a = 0.4 + 0.6 * smooth(age / 0.05)
        hot = 0.55 * (1 - smooth(age / 0.25))
        c = lerp_c(col, (255, 255, 255), hot)
        dr.text((x, y), ch, font=fnt, fill=c + (int(255 * a),), anchor="ls")

    for i, ch in enumerate(kicker):
        glyph(d, x0 + i * kadv, kbase, ch, COMMENT_COL, te - (t_k + i * 0.035), fk)
    cols = ec.get("colors") or [(236, 242, 255)] * n
    last = t_t
    for i, ch in enumerate(title):
        ti = t_t + i * per
        glyph(d, x0 + i * adv, base, ch, cols[i], te - ti, ft)
        if te >= ti:
            last = ti
    typed = sum(1 for i in range(n) if te >= t_t + i * per)
    if te >= t_t - 0.3:
        idle = te - last
        alpha = 1.0 if idle < 0.5 else 0.5 + 0.5 * math.cos(2 * math.pi * (idle - 0.5))
        cx = x0 + typed * adv + 6
        d.rectangle([cx, base - TS * 0.74, cx + TS * 0.075, base + TS * 0.12],
                    fill=(232, 242, 255, int(255 * alpha * smooth((te - t_t + 0.3) / 0.15))))
    arr = np.asarray(ov).astype(np.float32) / 255.0
    a = arr[..., 3:4]
    return img * (1 - a) + arr[..., :3] * a


def _init_worker():
    cv2.setNumThreads(1)


def _worker(st):
    return render_frame(st).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--song", default="", help="Path to song config .py")
    ap.add_argument("--preview", default="")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 4) - 2))
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    print("font:", FONT_PATH, "CW", CW, "page", PW, PH)
    print("contrast vs bg / vs active line:", contrast_report())
    states = simulate_camera()
    if args.preview:
        outdir = os.path.join(ROOT, "outputs", "previews")
        os.makedirs(outdir, exist_ok=True)
        for ts in args.preview.split(","):
            fi = min(int(float(ts) * FPS), NFRAMES - 1)
            fr = render_frame(states[fi])
            p = os.path.join(outdir, f"f_{float(ts):05.2f}.png")
            Image.fromarray(fr).save(p)
            print("saved", p)
        return
    from multiprocessing import Pool
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", AUDIO, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", f"{DUR:.3f}", "-movflags", "+faststart", args.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(args.workers, initializer=_init_worker) as pool:
        for k, buf in enumerate(pool.imap(_worker, states, chunksize=4)):
            ff.stdin.write(buf)
            if k % 30 == 0:
                print(f"frame {k}/{NFRAMES}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done:", args.out)


if __name__ == "__main__":
    main()
