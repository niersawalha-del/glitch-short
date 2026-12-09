"""GLITCH Reel 2026-12-10: Codex CLI 0.175.0 - `codex exec --cloud` (GLITCH voice + REX cameo).
Facts on screen only from the official Codex changelog (Codex CLI 0.175.0, 2026-12-09):
 - "Run Cloud tasks from scripts with codex exec --cloud, resume existing Cloud threads, and stream results as JSON."
 - `codex cloud` and `codex apply` were removed: "Use codex exec --cloud for non-interactive Cloud runs."
The 3 AM cron job is labelled as an EXAMPLE idea; REX's line is labelled REX'S JOKE.
Usage: python build.py [stills]   -> renders silent video work/out/visuals.mp4 (+ SFX track work/out/sfx.wav)
"""
import sys, math, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(WORK.parent / "studio_kit"))
import mglib as M
from mglib import W, H, FPS, lin, ease_out, ease_io, back_out, mix, pop, place, card

HEAD = M.FONT_ANTON; UI = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
MONO = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
GOLD, RED, GREEN, WHITE, CYAN, PINK, PURPLE = (255, 222, 40), (200, 0, 40), (40, 190, 100), (255, 255, 255), (0, 230, 255), (255, 46, 136), (160, 70, 255)
LN = json.load(open(WORK / "lines.json"))
LVL = np.array([float(x) for x in open(WORK / "lvl.txt").read().strip().split(",")])
ORDER = ["L1", "L2", "L3", "L4", "L5", "L6", "R2", "L7"]
TOTAL = 42.805
NF = int(math.ceil(TOTAL * FPS))
SRC = "Source: OpenAI Codex changelog - CLI 0.175.0 - Dec 9, 2026"
OUT = WORK / "out"; OUT.mkdir(exist_ok=True)

def lvl_at(f): return float(LVL[min(len(LVL) - 1, max(0, f))])

# ---------------- characters ----------------
def sticker(im, border=10, col=(255, 255, 255)):
    a = im.split()[-1].filter(ImageFilter.MaxFilter(border * 2 + 1))
    out = Image.new("RGBA", im.size, col + (0,)); out.putalpha(a); out.alpha_composite(im); return out

G = Image.open(WORK / "assets/glitch.png").convert("RGBA")
bust = G.crop((90, 0, 700, 560))
fa = np.asarray(bust.split()[-1], np.float32).copy(); fa[560 - 120:] *= np.linspace(1, 0, 120)[:, None]
bust.putalpha(Image.fromarray(fa.astype(np.uint8)))
MOUTH = (312, 425); SKIN = bust.getpixel((312, 445))[:3]
def bust_mouth(level):
    b = bust.copy()
    if level:
        d = ImageDraw.Draw(b); mx, my = MOUTH
        d.ellipse((mx - 17, my - 7, mx + 17, my + 7), fill=SKIN + (255,))
        w, hh = {1: (10, 5), 2: (12, 9), 3: (14, 14)}[level]
        d.ellipse((mx - w, my - hh + 2, mx + w, my + hh + 2), fill=(70, 18, 24, 255), outline=(30, 10, 10, 255), width=2)
        if level >= 2: d.ellipse((mx - w + 4, my + hh - 4, mx + w - 4, my + hh + 1), fill=(214, 92, 104, 255))
    return sticker(b.resize((int(b.width * 0.72), int(b.height * 0.72)), Image.LANCZOS), 8, PINK)
BUSTS = [bust_mouth(l) for l in range(4)]

REXIM = Image.open(WORK / "assets/rex_arms.png").convert("RGBA").resize((570, 531), Image.LANCZOS)
REX_CARD = card(REXIM, 34, 8, PURPLE)

def rex_with_smoke(t):
    im = REX_CARD.copy(); d = ImageDraw.Draw(im)
    # cigarette from the corner of his mouth (drawn in code)
    d.line([(212, 300), (140, 318)], fill=(245, 245, 240, 255), width=11)
    d.line([(212, 300), (196, 304)], fill=(220, 150, 80, 255), width=11)
    glow = 200 + int(55 * math.sin(t * 7))
    d.ellipse((132, 311, 146, 325), fill=(255, glow // 2, 30, 255))
    # smoke puffs drifting up
    sm = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
    for k in range(7):
        ph = (t * 0.45 + k / 7) % 1
        x = 138 - 25 * ph + 22 * math.sin(ph * 6 + k); y = 310 - 260 * ph; r = 10 + 40 * ph
        sd.ellipse((x - r, y - r, x + r, y + r), fill=(225, 220, 235, int(150 * (1 - ph))))
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(6)))
    return im

# ---------------- helpers ----------------
def T(txt, size, col=WHITE, stroke_col=RED, stroke=9):
    return M.text_layer(txt, size, HEAD, col, stroke=stroke, stroke_fill=stroke_col, pad=12)
def headline(pil, txt, t, t0, y, size=150, col=WHITE, sc=RED, rot=-4, x=W / 2):
    if t < t0: return
    s = 1.5 - 0.5 * ease_out(lin(t, t0, t0 + 0.16))
    place(pil, T(txt, size, col, sc), x, y, s, rot, ease_out(lin(t, t0, t0 + 0.1)), 0.6)
def pill(txt, size=44, bg=PINK, fg=WHITE): return M.pill(txt, size, bg, fg, UI)
def wob(t, a=4, f=6): return a * math.sin(t * f)
def src(pil, y=1085):
    place(pil, M.text_layer(SRC, 28, UI, (200, 205, 230), pad=6, shadow=False), W / 2, y, 1, 0, 0.85, 0)

def bg(t, c1, c2, c3, grid=(255, 60, 90), parts=(255, 140, 210)):
    img = M.bg_gradient(t, c1, c2, c3); img = M.grid_overlay(img, t, grid, 0.06)
    return M.particles(img, t, 40, parts, speed=50)

def terminal(lines, w=900, h=420, title="night_shift.sh", cursor=True, t=0.0, colors=None):
    h = max(h, 100 + len(lines) * 72 + 10)
    im = Image.new("RGBA", (w, h), (16, 18, 28, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 58], fill=(40, 44, 62))
    for k, c in enumerate([(255, 95, 90), (255, 190, 50), (40, 200, 90)]): d.ellipse((22 + k * 38, 18, 46 + k * 38, 42), fill=c)
    d.text((w / 2 - len(title) * 9, 14), title, font=M.font(UI, 28), fill=(190, 195, 215))
    f = M.font(MONO, 48)
    for i, ln in enumerate(lines):
        col = (colors[i] if colors and i < len(colors) else (235, 240, 255))
        d.text((30, 88 + i * 72), ln, font=f, fill=col)
    if cursor and int(t * 3) % 2 == 0 and lines:
        x = 30 + f.getlength(lines[-1]); y = 88 + (len(lines) - 1) * 72
        d.rectangle([x + 4, y + 4, x + 30, y + 54], fill=CYAN)
    return card(im, 22, 4, CYAN)

def typed(txt, t, t0, t1): return txt[:int(len(txt) * clamp01((t - t0) / max(0.01, t1 - t0)))]
def clamp01(x): return max(0.0, min(1.0, x))

def cloud(s=420, col=(235, 245, 255)):
    h = int(s * 0.62); im = Image.new("RGBA", (s, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (x, y, r) in [(0.27, 0.36, 0.15), (0.5, 0.24, 0.2), (0.73, 0.36, 0.15)]:
        d.ellipse((s * (x - r), s * (y - r), s * (x + r), s * (y + r)), fill=col + (255,))
    d.rounded_rectangle((s * 0.08, s * 0.3, s * 0.92, s * 0.58), int(s * 0.14), fill=col + (255,))
    f = M.font(HEAD, int(s * 0.13))
    txt = "CODEX CLOUD"; b = f.getbbox(txt)
    d.text((s / 2 - (b[2] - b[0]) / 2, s * 0.36), txt, font=f, fill=(30, 60, 140))
    return sticker(im, 6, CYAN)

def json_panel(t, t0, w=820, h=360):
    im = Image.new("RGBA", (w, h), (10, 24, 30, 255)); d = ImageDraw.Draw(im)
    f = M.font(MONO, 36); n = int(clamp01((t - t0) / 1.6) * 8)
    for i in range(n):
        y = 24 + i * 40 - max(0, n - 8) * 40
        d.text((24, y), "{", font=f, fill=(255, 200, 80))
        x = 60
        for k in range(2 + (i % 3)):
            ww = 50 + ((i * 37 + k * 53) % 90)
            d.rounded_rectangle((x, y + 8, x + ww, y + 30), 8, fill=((0, 200, 255) if k % 2 == 0 else (120, 255, 160)) + (255,))
            x += ww + 22
        d.text((x, y), "}", font=f, fill=(255, 200, 80))
    return card(im, 20, 4, (120, 255, 160))

def stop_sign(s=380):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    pts = [(c + c * 0.98 * math.cos(math.radians(22.5 + 45 * k)), c + c * 0.98 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(pts, fill=(220, 20, 40, 255))
    pts2 = [(c + c * 0.86 * math.cos(math.radians(22.5 + 45 * k)), c + c * 0.86 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(pts2, outline=WHITE + (255,), width=10)
    f = M.font(HEAD, int(s * 0.32)); b = f.getbbox("STOP")
    d.text((c - (b[2] - b[0]) / 2 - b[0], c - (b[3] - b[1]) / 2 - b[1]), "STOP", font=f, fill=WHITE)
    return im

def robot(t, s=360, sleepy=False):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); b = 8 * math.sin(t * 8)
    body = (190, 200, 220, 255); out = (40, 44, 70, 255)
    d.line([(s / 2, 40 + b), (s / 2, 80 + b)], fill=out, width=8); d.ellipse((s / 2 - 16, 22 + b, s / 2 + 16, 54 + b), fill=PINK + (255,))
    d.rounded_rectangle((70, 80 + b, s - 70, 210 + b), 30, fill=body, outline=out, width=7)
    if sleepy:
        d.line([(120, 145 + b), (160, 145 + b)], fill=out, width=8); d.line([(s - 160, 145 + b), (s - 120, 145 + b)], fill=out, width=8)
    else:
        for x in (140, s - 140): d.ellipse((x - 20, 125 + b, x + 20, 165 + b), fill=CYAN + (255,), outline=out, width=5)
    d.rounded_rectangle((100, 225 + b, s - 100, 330 + b), 24, fill=body, outline=out, width=7)
    d.rectangle((150, 255 + b, s - 150, 290 + b), fill=(60, 220, 120, 255))
    return im

def clock(t, s=300):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    d.ellipse((6, 6, s - 6, s - 6), fill=(250, 250, 255, 255), outline=(40, 40, 70, 255), width=12)
    for k in range(12):
        a = math.radians(k * 30); d.line([(c + 0.38 * s * math.sin(a), c - 0.38 * s * math.cos(a)), (c + 0.43 * s * math.sin(a), c - 0.43 * s * math.cos(a))], fill=(40, 40, 70), width=6)
    d.line([(c, c), (c + 0.26 * s, c)], fill=(30, 30, 50), width=12)   # hour hand at 3
    d.line([(c, c), (c, c - 0.36 * s)], fill=(220, 30, 60), width=8)   # minute hand at 12
    d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(30, 30, 50))
    return im

def moon(s=220):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s, s), fill=(255, 240, 170, 255)); d.ellipse((s * 0.32, -s * 0.08, s * 1.15, s * 0.8), fill=(0, 0, 0, 0))
    return im

def notif(title, body, w=860, h=200):
    im = Image.new("RGBA", (w, h), (245, 246, 250, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 40, 146, 160), 26, fill=GREEN)
    d.line([(52, 102), (80, 130), (122, 74)], fill=WHITE, width=14)
    d.text((176, 42), title, font=M.font(UI, 42), fill=(25, 25, 35)); d.text((176, 104), body, font=M.font(UI, 34), fill=(90, 90, 110))
    return card(im, 34, 0)

def cmd_card(txt, w=760, h=150, col=(30, 32, 48), fg=WHITE, border=(255, 255, 255)):
    im = Image.new("RGBA", (w, h), col + (255,)); d = ImageDraw.Draw(im); f = M.font(MONO, 54)
    d.text((40, h / 2 - 32), "$ " + txt, font=f, fill=fg)
    return card(im, 26, 5, border)

def stamp(txt, size=110, col=(230, 20, 50)):
    f = M.font(HEAD, size); b = f.getbbox(txt); w, h = b[2] - b[0] + 70, b[3] - b[1] + 60
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), 18, outline=col + (255,), width=12)
    d.text((35 - b[0], 30 - b[1]), txt, font=f, fill=col + (255,))
    return im

def window(title, lines, w=820, h=300, bar=(220, 40, 60), icon="!"):
    im = Image.new("RGBA", (w, h), (246, 246, 248, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 60], fill=bar); d.text((22, 10), title, font=M.font(UI, 32), fill=WHITE)
    d.text((w - 46, 8), "x", font=M.font(UI, 34), fill=WHITE)
    d.ellipse([28, 96, 112, 180], fill=bar); d.text((58 if icon == "!" else 44, 96), icon, font=M.font(HEAD, 60), fill=WHITE)
    d.multiline_text((136, 92), lines, font=M.font(UI, 38), fill=(30, 30, 30), spacing=10)
    return card(im, 16, 3, (90, 0, 20))

def check_box(ok=True, s=120):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], 28, fill=(GREEN if ok else (210, 40, 60)) + (255,))
    d.line([(s * .22, s * .52), (s * .43, s * .72), (s * .8, s * .3)], fill=WHITE, width=16)
    return im

def stopwatch(t, s=300):
    im = Image.new("RGBA", (s, s + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2 + 40
    d.rectangle((s / 2 - 22, 0, s / 2 + 22, 40), fill=(200, 200, 215));
    d.ellipse((10, 50, s - 10, s + 30), fill=(250, 250, 255), outline=GOLD, width=14)
    a = t * 4; d.line([(s / 2, c), (s / 2 + 0.33 * s * math.sin(a), c - 0.33 * s * math.cos(a))], fill=(220, 30, 60), width=10)
    d.ellipse((s / 2 - 12, c - 12, s / 2 + 12, c + 12), fill=(30, 30, 50))
    return im

def choice(letter, txt, col, w=440, h=300):
    im = Image.new("RGBA", (w, h), col + (255,)); d = ImageDraw.Draw(im)
    d.ellipse((w / 2 - 50, 26, w / 2 + 50, 126), fill=WHITE); f = M.font(HEAD, 70); b = f.getbbox(letter)
    d.text((w / 2 - (b[2] - b[0]) / 2 - b[0], 76 - (b[3] - b[1]) / 2 - b[1]), letter, font=f, fill=col)
    f2 = M.font(HEAD, 74); b = f2.getbbox(txt); d.text((w / 2 - (b[2] - b[0]) / 2 - b[0], 170), txt, font=f2, fill=WHITE)
    return card(im, 30, 6, WHITE)

def arrow(w=200, h=120, col=GOLD):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, h * .3), (w * .6, h * .3), (w * .6, 0), (w, h / 2), (w * .6, h), (w * .6, h * .7), (0, h * .7)], fill=col + (255,))
    return im

def no_human(s=260):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((s * .38, s * .14, s * .62, s * .38), fill=WHITE); d.rounded_rectangle((s * .3, s * .42, s * .7, s * .82), 30, fill=WHITE)
    d.ellipse((10, 10, s - 10, s - 10), outline=(230, 20, 50), width=22); d.line([(s * .2, s * .2), (s * .8, s * .8)], fill=(230, 20, 50), width=22)
    return im

# ---------------- voice visualizer + GLITCH sticker ----------------
def visualizer(pil, f, t, who="GLITCH"):
    lay = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bars, bw, gap = 31, 22, 10; x0 = (W - bars * (bw + gap)) / 2
    cols = ((0, 230, 255), PINK) if who == "GLITCH" else ((200, 140, 255), (120, 40, 220))
    for k in range(bars):
        a = min(1.4, lvl_at(f - abs(k - bars // 2) // 3)) * (0.55 + 0.45 * abs(math.sin(k * 1.7 + t * 9)))
        hh = 14 + 150 * a; c = cols[k % 2]
        d.rounded_rectangle((x0 + k * (bw + gap), 150 - hh / 2, x0 + k * (bw + gap) + bw, 150 + hh / 2), 10, fill=c + (235,))
    glow = lay.resize((W // 4, 75)).filter(ImageFilter.GaussianBlur(4)).resize((W, 300))
    y0 = 1150
    pil.alpha_composite(glow, (0, y0)); pil.alpha_composite(lay, (0, y0))
    tag = pill(who, 40, PINK if who == "GLITCH" else PURPLE)
    pil.alpha_composite(tag, (int(W / 2 - tag.width / 2), y0 - 10))

def glitch_sticker(pil, f, t, enter=1.0):
    lv = lvl_at(f); m = int(np.digitize(lv, [0.15, 0.4, 0.7]))
    b = BUSTS[m]; bob = 10 * min(1.2, lv) * abs(math.sin(t * 11))
    place(pil, b, W / 2, mix(2300, 1700, enter) - bob, 1.0, wob(t, 2, 3), 1, 0.5)

# ---------------- scenes (t = seconds into the line) ----------------
def P(k, i): ph = LN[k]["phr"]; return ph[min(i, len(ph) - 1)]
def DUR(k): return LN[k]["end"] - LN[k]["start"]

def sL1(t, f):   # STOP scrolling! | Codex now takes orders from a script. | No human needed... | kinda!
    pil = M.to_pil(bg(t, (30, 6, 14), (70, 10, 30), (12, 4, 10))).convert("RGBA")
    p1, p2, p3 = P("L1", 1), P("L1", 2), P("L1", 3)
    if t < p1:
        place(pil, stop_sign(), W / 2, 440, 1.6 - 0.6 * ease_out(lin(t, 0, 0.14)), -8 + wob(t, 3, 9), 1, 0.6)
        headline(pil, "SCROLLING!", t, 0.3, 790, 170, rot=4)
    elif t < p2:
        place(pil, terminal(["$ ./night_shift.sh", "> codex: on it."], 900, 260, t=t), W / 2, 380, pop(t, p1, 0.22), -3, 1, 0.5)
        headline(pil, "CODEX TAKES", t, p1 + 0.15, 650, 150, rot=-3)
        headline(pil, "ORDERS FROM A SCRIPT", t, p1 + 0.6, 830, 86, GOLD, rot=2)
    else:
        place(pil, no_human(), W / 2, 420, pop(t, p2, 0.25), wob(t, 4, 5), 1, 0.5)
        headline(pil, "NO HUMAN NEEDED", t, p2 + 0.1, 720, 130, rot=-3)
        if t >= p3:
            place(pil, pill("...KINDA", 70, (40, 40, 48)), W / 2 + 120, 900, pop(t, p3), 6)
    visualizer(pil, f, t); glitch_sticker(pil, f, t, back_out(lin(t, 0, 0.35), 1.6))
    img = M.to_np(pil.convert("RGB"))
    shake = 7 if t < 0.25 else (5 if p3 <= t < p3 + 0.3 else 0)
    return M.camera(img, 1.02 + 0.04 * lin(t, 0, DUR("L1")), 0.5, 0.45, 0, shake, t)

def sL2(t, f):   # Type codex exec, dash dash cloud... and your script sends a task to Codex Cloud. The results stream back as JSON!
    pil = M.to_pil(bg(t, (6, 14, 34), (12, 40, 90), (4, 6, 18), (60, 160, 255))).convert("RGBA")
    a1, a2, a3 = 1.25, 2.29, P("L2", 1)
    place(pil, pill("NEW: CODEX CLI 0.175.0", 46, (40, 120, 255)), W / 2, 200, pop(t, 0.05), -2)
    cmd = typed('$ codex exec --cloud', t, 0.25, a1 + 0.6)
    if t < a2 + 0.2:
        place(pil, terminal([cmd], 940, 200, title="terminal", t=t), W / 2, 420, ease_out(lin(t, 0, 0.2)), -2, 1, 0.5)
        if t >= a1: headline(pil, "--CLOUD", t, a1, 680, 190, GOLD, (20, 60, 200), rot=4)
    elif t < a3:
        k = ease_io(lin(t, a2, a2 + 0.5))
        place(pil, terminal(["$ codex exec --cloud"], 760, 180, title="your script", cursor=False), mix(W / 2, 330, k), mix(420, 820, k), mix(1, 0.75, k), -2, 1, 0.5)
        place(pil, cloud(460), mix(W / 2, 760, k), mix(-200, 360, k), 1, wob(t, 2, 2), 1, 0.4)
        if k > 0.9:
            for j in range(4):   # task packets flying up
                ph = ((t - a2) * 1.4 + j / 4) % 1
                place(pil, pill("TASK", 30, PINK), mix(400, 700, ph), mix(720, 470, ph), 1, 0, 1 - ph * 0.5, 0)
        headline(pil, "SCRIPT  >  CLOUD", t, a2 + 0.3, 1010, 110, rot=-2, sc=(20, 60, 200))
    else:
        place(pil, cloud(380), 760, 300, 1, wob(t, 2, 2), 1, 0.4)
        place(pil, json_panel(t, a3), W / 2 - 40, 640, pop(t, a3, 0.22), -2, 1, 0.5)
        headline(pil, "RESULTS STREAM AS JSON", t, a3 + 0.15, 900, 100, GOLD, rot=2)
    src(pil, 1090)
    visualizer(pil, f, t); glitch_sticker(pil, f, t)
    shake = 6 if a1 <= t < a1 + 0.3 else 0
    return M.camera(M.to_np(pil.convert("RGB")), 1.02 + 0.03 * ease_io(lin(t, 0, DUR("L2"))), 0.5, 0.45, 0, shake, t)

def sL3(t, f):   # Picture this: | a cron job at 3 AM. | Codex does the boring stuff, and you wake up to the results.
    p1, p2 = P("L3", 1), P("L3", 2); wake = p2 + 1.4
    night = 1 - ease_io(lin(t, wake, wake + 0.6))
    c1 = tuple(int(mix(a, b, night)) for a, b in zip((255, 160, 90), (6, 8, 30))); c2 = tuple(int(mix(a, b, night)) for a, b in zip((255, 90, 120), (20, 20, 70)))
    pil = M.to_pil(bg(t, c1, c2, (10, 6, 20), (120, 120, 255), (255, 255, 220))).convert("RGBA")
    place(pil, pill("EXAMPLE IDEA", 40, (60, 60, 80)), W / 2, 170, pop(t, 0.05), 0)
    if t < p2:
        headline(pil, "PICTURE THIS", t, 0.05, 330, 140, rot=-3, sc=(40, 40, 140))
        if t >= p1:
            place(pil, moon(), 860, 520, pop(t, p1), -10, 1, 0)
            place(pil, clock(t), 300, 560, pop(t, p1, 0.25), wob(t, 4, 6), 1, 0.4)
            headline(pil, "3:00 AM", t, p1 + 0.2, 560, 150, GOLD, (40, 40, 140), rot=4, x=700)
            place(pil, terminal(["0 3 * * * ./night_shift.sh"], 900, 180, title="crontab", cursor=False), W / 2, 880, pop(t, p1 + 0.4, 0.22), -1, 1, 0.5)
    elif t < wake:
        place(pil, moon(), 860, 380, 1, -10, 1, 0)
        place(pil, robot(t), W / 2, 560, pop(t, p2, 0.25), wob(t, 5, 7), 1, 0.5)
        headline(pil, "CODEX: BORING STUFF", t, p2 + 0.1, 880, 110, rot=-2, sc=(40, 40, 140))
        for k in range(3):
            if t > p2 + 0.4 + k * 0.25: place(pil, check_box(True, 90), 300 + k * 240, 1020, pop(t, p2 + 0.4 + k * 0.25), -4, 1, 0.3)
    else:
        place(pil, notif("Night shift done", "Results ready for you"), W / 2, 520, pop(t, wake, 0.25), -2, 1, 0.5)
        headline(pil, "GOOD MORNING", t, wake + 0.2, 820, 150, WHITE, (220, 80, 40), rot=3)
    visualizer(pil, f, t); glitch_sticker(pil, f, t)
    return M.camera(M.to_np(pil.convert("RGB")), 1.02 + 0.03 * lin(t, 0, DUR("L3")), 0.5, 0.45)

def sL4(t, f):   # But there's a catch. | codex cloud... | and codex apply? | Removed. | Gone.
    pil = M.to_pil(bg(t, (24, 6, 10), (60, 8, 20), (8, 2, 6))).convert("RGBA")
    p1, p2, p3, p4 = [P("L4", i) for i in (1, 2, 3, 4)]
    if t < p1:
        headline(pil, "BUT...", t, 0.05, 380, 220, rot=-4)
        headline(pil, "THERE'S A CATCH", t, 0.45, 600, 130, GOLD, rot=3)
    else:
        gone = lin(t, p4, p4 + 0.35)
        for i, (txt, tt) in enumerate([("codex cloud", p1), ("codex apply", p2)]):
            if t >= tt:
                y = 380 + i * 240; c = cmd_card(txt, 620, 150); cx = 400
                if gone > 0:
                    a = 1 - gone; place(pil, c, cx + (i * 2 - 1) * 260 * gone, y + 200 * gone ** 2, 1, (i * 2 - 1) * 25 * gone, a, 0.4)
                else:
                    place(pil, c, cx, y, pop(t, tt, 0.22), [-2, 2][i], 1, 0.5)
                if p3 <= t and gone < 1: place(pil, stamp("REMOVED", 70), 870, y + 20, mix(1.8, 1, ease_out(lin(t, p3 + i * 0.1, p3 + i * 0.1 + 0.15))), -12, (1 - gone) * ease_out(lin(t, p3 + i * 0.1, p3 + i * 0.1 + 0.1)), 0.3)
        if t >= p4: headline(pil, "GONE.", t, p4, 620, 300, WHITE, RED, rot=-5)
        src(pil, 1060)
    visualizer(pil, f, t); glitch_sticker(pil, f, t)
    img = M.to_np(pil.convert("RGB"))
    if t >= p4: img = M.glitch_slices(img, t, 0.5 * (1 - lin(t, p4, p4 + 0.4)), 3)
    shake = 9 if p3 <= t < p3 + 0.35 else (8 if p4 <= t < p4 + 0.3 else 0)
    return M.camera(img, 1.02 + 0.04 * lin(t, 0, DUR("L4")), 0.5, 0.45, 0, shake, t)

def sL5(t, f):   # If your old scripts used them... [laugh] they just broke. | Swap them for codex exec, dash dash cloud.
    pil = M.to_pil(bg(t, (20, 10, 26), (44, 16, 50), (8, 4, 10), (200, 80, 255))).convert("RGBA")
    p1 = P("L5", 1); brk = p1 - 1.0
    if t < p1:
        place(pil, terminal(["$ ./old_script.sh", "  codex cloud ...", "  codex apply ..."], 900, 300, title="old_script.sh", cursor=False,
                            colors=[(235, 240, 255), (255, 120, 120), (255, 120, 120)]), W / 2, 400, pop(t, 0.05, 0.22), -2 + wob(t, 2 * (t > brk), 30), 1, 0.5)
        headline(pil, "OLD SCRIPTS?", t, 0.2, 690, 140, rot=-3)
        if t >= brk:
            place(pil, window("ERROR", "Your old script:\nBROKEN.", 760, 260), W / 2 + 30, 900, pop(t, brk, 0.2), 4, 1, 0.5)
    else:
        place(pil, cmd_card("codex cloud", 640, 130, (60, 30, 40), (255, 150, 150), (255, 80, 80)), W / 2, 340, pop(t, p1), -2, 1, 0.4)
        place(pil, arrow(160, 110).rotate(-90, expand=True), W / 2, 520, pop(t, p1 + 0.3), 0, 1, 0)
        place(pil, cmd_card("codex exec --cloud", 900, 150, (20, 60, 40), WHITE, (90, 255, 150)), W / 2, 700, pop(t, p1 + 0.5, 0.22), 2, 1, 0.5)
        place(pil, check_box(True, 110), 930, 610, pop(t, p1 + 0.9), 8, 1, 0.3)
        headline(pil, "SWAP IT", t, p1 + 0.2, 930, 150, GOLD, rot=-3)
        src(pil, 1060)
    visualizer(pil, f, t); glitch_sticker(pil, f, t)
    img = M.to_np(pil.convert("RGB"))
    if brk <= t < brk + 0.15: img = M.flash(img, 0.5 * (1 - (t - brk) / 0.15))
    shake = 9 if brk <= t < brk + 0.4 else 0
    return M.camera(img, 1.02 + 0.03 * lin(t, 0, DUR("L5")), 0.5, 0.45, 0, shake, t)

def sL6(t, f):   # Real talk: | run it once, | watch it work... | THEN put it on a timer.
    img = M.bg_gradient(t, (10, 12, 22), (22, 26, 44), (6, 6, 12)); img = M.grid_overlay(img, t, (120, 140, 200), 0.04)
    pil = M.to_pil(img).convert("RGBA"); p = [P("L6", i) for i in range(4)]
    headline(pil, "REAL TALK", t, 0.05, 230, 170, WHITE, (60, 60, 120), rot=0)
    for k, lab in enumerate(["1. RUN IT ONCE", "2. WATCH IT WORK", "3. THEN SCHEDULE IT"]):
        tk = p[k + 1]
        if t >= tk:
            place(pil, check_box(True, 100), 170, 450 + k * 165, pop(t, tk), -4, 1, 0.3)
            place(pil, pill(lab, 50, (60, 70, 130) if k < 2 else (200, 140, 0)), 600, 450 + k * 165, pop(t, tk + 0.05), 0)
    if t >= p[3] + 0.4: place(pil, stopwatch(t), W / 2, 1000, 0.75 * pop(t, p[3] + 0.4), wob(t, 5, 8), 1, 0.4)
    visualizer(pil, f, t); glitch_sticker(pil, f, t)
    return M.camera(M.to_np(pil.convert("RGB")), 1.0 + 0.05 * ease_io(lin(t, 0, DUR("L6"))), 0.5, 0.45)

def sR2(t, f):   # REX: I automated my mornings once. | Now the robot's late too.
    pil = M.to_pil(bg(t, (14, 6, 26), (40, 14, 70), (6, 2, 12), (160, 70, 255), (200, 160, 255))).convert("RGBA")
    k = back_out(lin(t, 0, 0.3), 1.5)
    place(pil, rex_with_smoke(t), W / 2, mix(-400, 560, k), 1.15, -2 + wob(t, 1, 2), 1, 0.6)
    place(pil, pill("REX", 50, PURPLE), 230, 250, pop(t, 0.1), -6)
    place(pil, pill("REX'S JOKE", 36, (60, 40, 80)), 850, 250, pop(t, 0.2), 6)
    cap1 = M.text_layer("\"I automated my mornings once.\"", 50, UI, WHITE, stroke=5, stroke_fill=(40, 10, 70))
    cap2 = M.text_layer("\"Now the robot's late too.\"", 60, UI, GOLD, stroke=5, stroke_fill=(40, 10, 70))
    place(pil, cap1, W / 2, 940, pop(t, 0.15), 0, 1, 0.3)
    if t >= 2.0: place(pil, cap2, W / 2, 1040, pop(t, 2.0), -2, 1, 0.3)
    if t >= 2.2: place(pil, robot(t, sleepy=True), 880, 760, 0.62 * pop(t, 2.2), 10, 1, 0.4)
    visualizer(pil, f, t, "REX")
    return M.camera(M.to_np(pil.convert("RGB")), 1.02 + 0.03 * lin(t, 0, DUR("R2")), 0.5, 0.4)

def sL7(t, f):   # So what goes on YOUR night shift: | bug fixes... | or reports? | Tell me below! | [laughs] And remember... no human needed. | Kinda.
    pil = M.to_pil(bg(t, (30, 6, 14), (70, 10, 30), (12, 4, 10))).convert("RGBA")
    a_bug, a_rep, a_tell, a_rem, a_kinda = 1.6, 2.6, 3.5, 4.7, 6.85
    if t < a_rem:
        headline(pil, "YOUR NIGHT SHIFT?", t, 0.05, 260, 130, rot=-3)
        if t >= a_bug: place(pil, choice("A", "BUG FIXES", (220, 40, 90)), 300, 580, pop(t, a_bug, 0.22), -5, 1, 0.5)
        if t >= a_rep: place(pil, choice("B", "REPORTS", (40, 110, 230)), 780, 580, pop(t, a_rep, 0.22), 5, 1, 0.5)
        if t >= a_tell:
            headline(pil, "TELL ME BELOW", t, a_tell, 870, 130, GOLD, rot=2)
            place(pil, arrow(150, 100).rotate(-90, expand=True), W / 2, 1010 + 12 * math.sin(t * 9), pop(t, a_tell + 0.2), 0, 1, 0)
    else:
        place(pil, no_human(), W / 2, 420, pop(t, a_rem, 0.25), wob(t, 4, 5), 1, 0.5)
        headline(pil, "NO HUMAN NEEDED", t, a_rem + 0.5, 720, 130, rot=-3)
        if t >= a_kinda: place(pil, pill("...KINDA", 70, (40, 40, 48)), W / 2 + 120, 900, pop(t, a_kinda), 6)
    visualizer(pil, f, t); glitch_sticker(pil, f, t)
    img = M.to_np(pil.convert("RGB"))
    end = DUR("L7")
    if t > end - 0.12: img = M.glitch_slices(img, t, 0.8, 7)   # loop cut back into the STOP sign
    return M.camera(img, 1.02 + 0.04 * lin(t, 0, end), 0.5, 0.45)

SCENES = dict(L1=sL1, L2=sL2, L3=sL3, L4=sL4, L5=sL5, L6=sL6, R2=sR2, L7=sL7)

def frame(fi):
    g = fi / FPS
    k = ORDER[0]
    for kk in ORDER:
        if g >= LN[kk]["start"] - 0.04: k = kk
    t = g - LN[k]["start"]
    img = SCENES[k](max(0.0, t), fi)
    li = int(round(t * FPS))
    if k != "L1" and 0 <= li < 5: img = M.glitch_slices(img, g, 1 - li / 5)
    img = M.vignette_fast(img); img = M.grain(img, g, 6)
    return img

def sfx_events():
    ev = []
    for k in ORDER:
        s0 = LN[k]["start"]; p = lambda i: s0 + P(k, i)
        if k != "L1": ev += [("glitch.wav", s0, 0.5), ("whoosh.wav", max(0, s0 - 0.1), 0.35)]
    s = lambda k: LN[k]["start"]
    ev += [("impact.wav", 0.02, 0.8), ("pop.wav", 0.3, 0.5), ("whoosh.wav", s("L1") + P("L1", 1) - 0.1, 0.4), ("pop.wav", s("L1") + P("L1", 1) + 0.6, 0.4),
           ("impact.wav", s("L1") + P("L1", 2), 0.6), ("boing.wav", s("L1") + P("L1", 3), 0.45)]
    ev += [("pop.wav", s("L2") + 0.05, 0.4)] + [("pop.wav", s("L2") + 0.3 + j * 0.09, 0.12) for j in range(14)] + [("impact.wav", s("L2") + 1.25, 0.6), ("whoosh.wav", s("L2") + 2.3, 0.5), ("ding.wav", s("L2") + P("L2", 1), 0.45)]
    ev += [("pop.wav", s("L3") + 0.05, 0.4), ("ding.wav", s("L3") + P("L3", 1), 0.4), ("pop.wav", s("L3") + P("L3", 2), 0.5)] + [("pop.wav", s("L3") + P("L3", 2) + 0.4 + j * 0.25, 0.35) for j in range(3)] + [("ding.wav", s("L3") + P("L3", 2) + 1.4, 0.6)]
    ev += [("impact.wav", s("L4") + 0.05, 0.6), ("pop.wav", s("L4") + P("L4", 1), 0.5), ("pop.wav", s("L4") + P("L4", 2), 0.5), ("impact.wav", s("L4") + P("L4", 3), 0.8), ("impact.wav", s("L4") + P("L4", 3) + 0.1, 0.6), ("poof.wav", s("L4") + P("L4", 4), 0.7)]
    ev += [("pop.wav", s("L5") + 0.05, 0.4), ("impact.wav", s("L5") + P("L5", 1) - 1.0, 0.8), ("whoosh.wav", s("L5") + P("L5", 1), 0.45), ("ding.wav", s("L5") + P("L5", 1) + 0.9, 0.55)]
    ev += [("impact.wav", s("L6") + 0.05, 0.45)] + [("ding.wav", s("L6") + P("L6", i), 0.4) for i in (1, 2, 3)]
    ev += [("whoosh.wav", s("R2") + 0.02, 0.4), ("pop.wav", s("R2") + 2.0, 0.4), ("boing.wav", s("R2") + 2.2, 0.35)]
    ev += [("pop.wav", s("L7") + 0.05, 0.5), ("pop.wav", s("L7") + 1.6, 0.5), ("pop.wav", s("L7") + 2.6, 0.5), ("whoosh.wav", s("L7") + 3.5, 0.4), ("impact.wav", s("L7") + 4.7, 0.5), ("boing.wav", s("L7") + 6.85, 0.5)]
    return ev

def render_sfx():
    SR = 48000; mix_ = np.zeros(int(TOTAL * SR) + SR, np.float32)
    for name, at, gain in sfx_events():
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(WORK.parent / "studio_kit/sfx" / name), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        y = np.frombuffer(raw, np.float32) * gain * 0.45; i = int(max(0, at) * SR)
        n = min(len(y), len(mix_) - i); mix_[i:i + n] += y[:n]
    mix_ = mix_[:int(TOTAL * SR)]
    import wave
    with wave.open(str(OUT / "sfx.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(mix_, -0.95, 0.95) * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        tiles = []
        for k in ORDER:
            for fr in (0.12, 0.38, 0.62, 0.9):
                g = LN[k]["start"] + DUR(k) * fr; tiles.append(M.to_pil(frame(int(g * FPS))).resize((270, 480)))
        sh = Image.new("RGB", (270 * 4, 480 * len(ORDER)))
        for i, im in enumerate(tiles): sh.paste(im, ((i % 4) * 270, (i // 4) * 480))
        sh.save(str(OUT / "stills_sheet.jpg"), quality=85); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "sfx":
        render_sfx(); sys.exit()
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, NF)
    part = OUT / f"part_{a:05d}.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-tune", "animation", "-crf", "18", "-pix_fmt", "yuv420p", str(part)], stdin=subprocess.PIPE)
    for fi in range(a, b):
        proc.stdin.write(np.clip(frame(fi), 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait(); print("done", a, b)
