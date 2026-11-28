"""FREE AI VIDEO Short (GLITCH voice), story-time style. Based on ChatGPT Wallet build_story.py.
Facts on screen come only from Google's Workspace blog (Omni 1.2 Flash in Google Vids, 5 Nov 2026).
OLD DOCSTRING: ChatGPT Wallet Short v1, "story time" style (same system as 2026-11-27_ai_bubble/edit/build_story.py):
slamming headlines, fake UI (alerts, cards, checkboxes), a talking GLITCH sticker (approved Funny Mode chibi asset,
never mirrored), expression cards from the chibi sheet, glitch cuts, camera punches, original SFX.
Facts on screen come only from OpenAI's "Introducing ChatGPT Wallet" (13 Nov 2026). The toaster gag is labelled as GLITCH's joke.
Usage: python build_story.py
"""
import sys, math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PROD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROD / "studio")); sys.path.insert(0, str(PROD))
import mglib as M
from mglib import W, H, FPS, lin, ease_out, ease_io, back_out, mix, pop, place, card

HEAD = M.FONT_ANTON; UI = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
SHEET = PROD / "keyframes/src/sheet.png"
BODY = PROD / "keyframes/src/glitch_chibi_body.png"
TAKES = ["L01_GLITCH_EXCITED_take1", "L02_GLITCH_NORMAL_take1", "L03_GLITCH_EXCITED_take1", "L04_GLITCH_COMEDY_take1",
         "L05_GLITCH_COMEDY_take1", "L06_GLITCH_SERIOUS_take1", "L07_GLITCH_COMEDY_take1"]
import os
if os.environ.get("TAKES"): TAKES = os.environ["TAKES"].split(",")
GAP = 0.12
OUT_V = PROD / "edit/_story_video.mp4"
GOLD, RED, GREEN, WHITE = (255, 222, 40), (200, 0, 40), (40, 170, 90), (255, 255, 255)

# ---------------- audio analysis ----------------
def analyse(take):
    wav = PROD / f"edit/_env_{take}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(PROD / f"audio/approved/{take}_v4_s40_sim75.mp3"), "-ac", "1", "-ar", "24000", str(wav)], check=True)
    with wave.open(str(wav)) as wf:
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    spf = 24000 // FPS; n = int(math.ceil((len(pcm) / 24000 + GAP) * FPS))
    rms = np.array([np.sqrt(np.mean(pcm[i*spf:(i+1)*spf]**2)) if i*spf < len(pcm) else 0 for i in range(n)])
    lvl = rms / (np.percentile(rms[rms > 0], 95) or 1)
    sp = lvl > 0.12; phr, cur, gap = [], None, 0
    for i, s in enumerate(sp):
        if s:
            if cur is None: cur = [i, i]
            cur[1] = i; gap = 0
        elif cur is not None:
            gap += 1
            if gap >= 6: phr.append((cur[0] / FPS, cur[1] / FPS)); cur = None
    if cur: phr.append((cur[0] / FPS, cur[1] / FPS))
    mouth = np.repeat(np.digitize(lvl, [0.12, 0.35, 0.65])[::2], 2)[:n]
    return n, phr, mouth, lvl

SEG = []; f0 = 0
for tk in TAKES:
    n, phr, mouth, lvl = analyse(tk)
    SEG.append(dict(take=tk, start=f0, n=n, phr=phr, mouth=mouth, lvl=np.pad(lvl, (0, max(0, n - len(lvl)))))); f0 += n
    print(tk, "phrases:", [(round(a, 2), round(b, 2)) for a, b in phr])
TOTAL = f0
def P(seg, k, end=False):
    ph = seg["phr"]; k = max(0, min(k, len(ph) - 1)); return ph[k][1 if end else 0]
def DUR(seg): return seg["n"] / FPS

# ---------------- assets ----------------
def sticker(im, border=10, col=(255, 255, 255)):
    a = im.split()[-1].filter(ImageFilter.MaxFilter(border * 2 + 1))
    out = Image.new("RGBA", (im.width, im.height), col + (0,)); out.putalpha(a)
    out.alpha_composite(im); return out

body = Image.open(BODY).convert("RGBA") if BODY.exists() else Image.new("RGBA", (760, 700), (0, 0, 0, 0))  # face not used
BUST_BOX = (130, 0, 620, 540); MOUTH = (376 - 130, 421)
bust = body.crop(BUST_BOX)
fade = np.asarray(bust.split()[-1], np.float32); h = fade.shape[0]
fade[h - 110:] *= np.linspace(1, 0, 110)[:, None]; bust.putalpha(Image.fromarray(fade.astype(np.uint8)))
skin = body.getpixel((376, 435))[:3] or (240, 200, 170)
def bust_mouth(level):
    b = bust.copy()
    if level:
        d = ImageDraw.Draw(b); mx, my = MOUTH
        d.ellipse((mx-15, my-6, mx+15, my+6), fill=skin + (255,))
        w, hh = {1: (9, 5), 2: (11, 9), 3: (13, 14)}[level]
        d.ellipse((mx-w, my-hh+2, mx+w, my+hh+2), fill=(70, 18, 24, 255), outline=(30, 10, 10, 255), width=2)
        if level >= 2: d.ellipse((mx-w+4, my+hh-4, mx+w-4, my+hh+1), fill=(214, 92, 104, 255))
    return sticker(b.resize((int(b.width * 1.1), int(b.height * 1.1)), Image.LANCZOS), 9)
BUSTS = [bust_mouth(l) for l in range(4)]

sheet = Image.open(SHEET).convert("RGBA") if Path(SHEET).exists() else Image.new("RGBA", (1000, 1000), (0, 0, 0, 0))  # expressions not used
def expr(box): return card(sheet.crop(box).resize((340, 350), Image.LANCZOS), 22, 6, (255, 70, 160))
EX = {"surprised": expr((500, 540, 660, 705)), "smirk": expr((190, 540, 350, 705)), "laugh": expr((345, 540, 505, 705)),
      "cry": expr((500, 745, 660, 925)), "thinking": expr((345, 745, 505, 925)), "annoyed": expr((190, 745, 350, 925))}

def T(txt, size, col=WHITE, stroke_col=RED, stroke=9):
    return M.text_layer(txt, size, HEAD, col, stroke=stroke, stroke_fill=stroke_col, pad=12)
def headline(pil, txt, t, t0, y, size=150, col=WHITE, sc=RED, rot=-4, x=W / 2):
    if t < t0: return
    s = 1.5 - 0.5 * ease_out(lin(t, t0, t0 + 0.16))
    place(pil, T(txt, size, col, sc), x, y, s, rot, ease_out(lin(t, t0, t0 + 0.1)), 0.6)
def pill(txt, size=44, bg=(255, 40, 80), fg=WHITE):
    return M.pill(txt, size, bg, fg, UI)
def wobble(t, a=4, f=6): return a * math.sin(t * f)

def window(title, lines, w=820, h=300, bar=(220, 40, 60), icon="!"):
    im = Image.new("RGBA", (w, h), (246, 246, 248, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 60], fill=bar); d.text((22, 10), title, font=M.font(UI, 32), fill=WHITE)
    d.text((w - 46, 8), "x", font=M.font(UI, 34), fill=WHITE)
    d.ellipse([28, 96, 112, 180], fill=bar); d.text((58 if icon == "!" else 46, 96), icon, font=M.font(HEAD, 60), fill=WHITE)
    d.multiline_text((136, 92), lines, font=M.font(UI, 34), fill=(30, 30, 30), spacing=8)
    d.rounded_rectangle([w - 190, h - 74, w - 24, h - 20], 10, fill=(60, 60, 60)); d.text((w - 140, h - 70), "OK", font=M.font(UI, 32), fill=WHITE)
    return card(im, 16, 3, (90, 0, 20))

def credit_card(masked=False, w=620, h=390):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(h):   # gradient
        c = tuple(int(mix(a, b, k / h)) for a, b in zip((60, 40, 160), (200, 40, 120)))
        d.line([(0, k), (w, k)], fill=c + (255,))
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=255); im.putalpha(mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([50, 110, 140, 180], 12, fill=(240, 200, 90), outline=(150, 110, 30), width=3)
    num = "**** **** **** ****" if masked else "4000  1234  5678  9010"
    d.text((50, 220), num, font=M.font(UI, 46), fill=WHITE)
    d.text((50, 300), "G. LITCH", font=M.font(UI, 34), fill=(235, 235, 255))
    for k in range(2): d.ellipse((w - 170 + k * 60, h - 120, w - 90 + k * 60, h - 40), fill=((255, 90, 60, 220), (255, 190, 40, 220))[k])
    return im

def check_box(ok=True, s=140):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], 30, fill=(GREEN if ok else (210, 40, 60)) + (255,))
    if ok: d.line([(s * .22, s * .52), (s * .43, s * .72), (s * .8, s * .3)], fill=WHITE, width=18)
    else:
        d.line([(s * .28, s * .28), (s * .72, s * .72)], fill=WHITE, width=18); d.line([(s * .72, s * .28), (s * .28, s * .72)], fill=WHITE, width=18)
    return im

def talk(pil, seg, li, t, x=None, y=None, scale=1.0, rot=0.0):
    """GLITCH is heard, not seen: a neon voice visualizer driven by his take."""
    lv = seg["lvl"]; n = len(lv)
    lay = Image.new("RGBA", (W, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bars = 31; bw = 22; gap = 10; x0 = (W - bars * (bw + gap)) / 2
    for k in range(bars):
        j = min(n - 1, max(0, li - abs(k - bars // 2) // 3))
        a = float(min(1.4, lv[j])) * (0.55 + 0.45 * abs(math.sin(k * 1.7 + t * 9)))
        hh = 14 + 170 * a
        col = (0, 230, 255) if k % 2 else (255, 46, 136)
        d.rounded_rectangle((x0 + k * (bw + gap), 200 - hh / 2, x0 + k * (bw + gap) + bw, 200 + hh / 2), 10, fill=col + (235,))
    glow = lay.resize((W // 4, 90)).filter(ImageFilter.GaussianBlur(4)).resize((W, 360))
    pil.alpha_composite(glow, (0, 1150)); pil.alpha_composite(lay, (0, 1150))
    tag = M.pill("GLITCH", 40, (255, 46, 136), WHITE, UI)
    pil.alpha_composite(tag, (int(W / 2 - tag.width / 2), 1180))

def sweat(pil, x, y, t):
    lay = Image.new("RGBA", (90, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); yy = 10 + 15 * ((t * 1.3) % 1)
    d.polygon([(45, yy), (78, yy + 70), (12, yy + 70)], fill=(140, 205, 255, 255))
    d.ellipse((12, yy + 42, 78, yy + 108), fill=(140, 205, 255, 255), outline=(30, 70, 140, 255), width=4)
    d.ellipse((26, yy + 60, 40, yy + 84), fill=WHITE + (255,))
    pil.alpha_composite(lay, (int(x), int(y)))

def bg(t, c1, c2, c3, grid=(255, 60, 90)):
    img = M.bg_gradient(t, c1, c2, c3); img = M.grid_overlay(img, t, grid, 0.06); return M.particles(img, t, 40, (255, 140, 210), speed=50)

# ---------- new props (all drawn in code) ----------
def stop_sign(s=380):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    pts = [(c + c * 0.98 * math.cos(math.radians(22.5 + 45 * k)), c + c * 0.98 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(pts, fill=(220, 20, 40, 255)); pts2 = [(c + c * 0.86 * math.cos(math.radians(22.5 + 45 * k)), c + c * 0.86 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(pts2, outline=WHITE + (255,), width=10)
    f = M.font(HEAD, int(s * 0.32)); b = f.getbbox("STOP"); d.text((c - (b[2] - b[0]) / 2 - b[0], c - (b[3] - b[1]) / 2 - b[1]), "STOP", font=f, fill=WHITE)
    return im

def prompt_box(txt, shown, w=860, h=170):
    im = Image.new("RGBA", (w, h), (24, 24, 34, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=(0, 220, 255, 255), width=5)
    s = txt[:max(0, int(shown))]
    d.text((36, 30), "Describe your video", font=M.font(UI, 28), fill=(140, 150, 180))
    d.text((36, 76), s + ("|" if int(shown * 3) % 2 == 0 else ""), font=M.font(UI, 46), fill=WHITE)
    return card(im, 30, 0)

def video_thumb(t, w=600, h=340, hue=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for k in range(h):
        a = k / h; d.line([(0, k), (w, k)], fill=(int(mix(255, 120, a)), int(mix(120, 40, a)), int(mix(60, 160, a)), 255))
    # sun + waves (a tiny generated "scene")
    d.ellipse((w * .62, h * .18, w * .82, h * .18 + w * .2), fill=(255, 230, 120, 255))
    for k in range(4):
        yy = h * .62 + k * 26
        d.line([(x, yy + 10 * math.sin(x / 40 + t * 4 + k)) for x in range(0, w, 8)], fill=(40, 200, 255, 255), width=10)
    d.ellipse((w / 2 - 50, h / 2 - 50, w / 2 + 50, h / 2 + 50), fill=(0, 0, 0, 120))
    d.polygon([(w / 2 - 16, h / 2 - 26), (w / 2 - 16, h / 2 + 26), (w / 2 + 28, h / 2)], fill=WHITE + (255,))
    d.rectangle((0, h - 12, w * ((t * 0.4) % 1), h), fill=(255, 40, 80, 255))
    return card(im, 24, 6, WHITE)

def frame_strip(t, labels=("FIRST", "", "LAST")):
    out = Image.new("RGBA", (960, 380), (0, 0, 0, 0))
    for k in range(3):
        f = cat(t + k * 0.4, 260)
        fr = Image.new("RGBA", (280, 300), (30, 30, 46, 255)); fr.alpha_composite(f, (10, 20))
        fr = card(fr, 18, 5, (0, 220, 255))
        out.alpha_composite(fr, (k * 330, 0))
        if labels[k]:
            lab = M.pill(labels[k], 34, (255, 40, 80), WHITE, UI); out.alpha_composite(lab, (k * 330 + 150 - lab.width // 2, 300))
    return out

def fine_print(w=820, h=380):
    im = Image.new("RGBA", (w, h), (250, 248, 240, 255)); d = ImageDraw.Draw(im)
    d.text((30, 24), "TERMS", font=M.font(UI, 40), fill=(30, 30, 30))
    for k in range(9):
        d.line([(30, 100 + k * 30), (w - 30 - (k * 37) % 160, 100 + k * 30)], fill=(150, 150, 150, 255), width=8)
    return card(im, 18, 4, (60, 60, 60))

def magnifier(txt, r=170):
    s = r * 2 + 120; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 20
    d.line([(c + r * .7, c + r * .7), (s - 20, s - 20)], fill=(90, 60, 30, 255), width=34)
    d.ellipse((20, 20, 20 + 2 * r, 20 + 2 * r), fill=(255, 255, 240, 255), outline=(40, 40, 50, 255), width=16)
    f = M.font(HEAD, 64); lines = txt.split("\n")
    for i, ln in enumerate(lines):
        b = f.getbbox(ln); d.text((c - (b[2] - b[0]) / 2 - b[0], c - 40 * len(lines) + i * 80 - b[1]), ln, font=f, fill=(200, 0, 40))
    return im

def slot(n, used=False, s=200):
    im = Image.new("RGBA", (s, int(s * 1.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, int(s * 1.2) - 1], 30, fill=((70, 70, 90) if used else (0, 220, 255)) + (255,), outline=WHITE + (255,), width=6)
    f = M.font(HEAD, 90); b = f.getbbox("15s"); d.text(((s - (b[2] - b[0])) / 2 - b[0], s * 0.6 - (b[3] - b[1]) / 2 - b[1]), "15s", font=f, fill=(20, 20, 30) if not used else (150, 150, 170))
    return im

def cat(t, s=360):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = 14 * math.sin(t * 12); sw = 18 * math.sin(t * 6)
    col = (255, 170, 60, 255); out = (40, 20, 10, 255)
    d.ellipse((90, 170 + b, 270, 320 + b), fill=col, outline=out, width=6)            # body
    d.ellipse((110, 60 + b, 250, 190 + b), fill=col, outline=out, width=6)            # head
    d.polygon([(122, 100 + b), (140, 30 + b), (175, 80 + b)], fill=col, outline=out)  # ears
    d.polygon([(238, 100 + b), (220, 30 + b), (185, 80 + b)], fill=col, outline=out)
    d.ellipse((145, 110 + b, 165, 135 + b), fill=out); d.ellipse((195, 110 + b, 215, 135 + b), fill=out)
    d.arc((160, 135 + b, 200, 165 + b), 20, 160, fill=out, width=5)
    d.line([(100, 220 + b), (40, 160 + b + sw)], fill=out, width=14); d.line([(260, 220 + b), (320, 160 + b - sw)], fill=out, width=14)  # arms up
    d.line([(270, 280 + b), (340, 240 + b + sw)], fill=out, width=12)  # tail
    for k in range(3):   # music notes
        nx = 40 + k * 120; ny = 30 + 20 * math.sin(t * 5 + k)
        d.ellipse((nx, ny + 30, nx + 26, ny + 52), fill=(255, 255, 255, 220)); d.line([(nx + 24, ny + 40), (nx + 24, ny)], fill=(255, 255, 255, 220), width=5)
    return im

SRC = "Source: Google, Nov 5 2026"
OVR = {"L01": [0, 1.1, 3.29, 4.88], "L02": [0, 1.69, 4.2], "L05": [0.08, 0.9, 2.25, 4.0]}   # hand-timed from the take's pauses
def phr(seg, k):   # phrase start with proportional fallback when detection merges phrases
    o = OVR.get(seg["take"][:3])
    if o and k < len(o): return o[k]
    ph = seg["phr"]
    return ph[k][0] if k < len(ph) else DUR(seg) * min(0.9, (k + 0.5) / (len(ph) + 1.5))

# ---------------- scenes ----------------
def s01(seg, t, li):   # "STOP scrolling! Google just made AI video... FREE! Like, actually free!"
    img = bg(t, (30, 6, 14), (70, 10, 30), (12, 4, 10)); pil = M.to_pil(img).convert("RGBA")
    p1, p2, p3 = phr(seg, 1), phr(seg, 2), phr(seg, 3)
    if t < p1:
        place(pil, stop_sign(), W / 2, 420, 1.6 - 0.6 * ease_out(lin(t, 0, 0.14)), -8 + wobble(t, 3, 9), 1, 0.6)
        headline(pil, "SCROLLING!", t, 0.25, 760, 170, rot=4)
    else:
        k = ease_out(lin(t, p1 - 0.05, p1 + 0.3))
        place(pil, window("BREAKING", "Google just made\nAI VIDEO...", 860, 300, (40, 120, 255)), W / 2, mix(-300, 330, k), 1, mix(-12, -3, k), 1, 0.6)
    if t >= p2:
        headline(pil, "FREE!", t, p2, 740, 330, GOLD, (200, 0, 80), rot=-6)
        place(pil, M.pill("$0", 90, GREEN, WHITE, UI), 860, 980, pop(t, p2 + 0.2), 10, 1, 0.5)
    if t >= p3:
        place(pil, M.pill("ACTUALLY FREE", 52, (40, 40, 44), WHITE, UI), W / 2, 1060, pop(t, p3), -3)
    k = back_out(lin(t, 0.0, 0.3), 1.8)
    talk(pil, seg, li, t, 330, mix(2400, 1560, k), 1.0, -2)
    img = M.to_np(pil.convert("RGB"))
    if 0 <= t - p2 < 0.14: img = M.flash(img, 0.6 * (1 - (t - p2) / 0.14))
    shake = 9 if p2 <= t < p2 + 0.4 else (6 if t < 0.25 else 0)
    return M.camera(img, 1.02 + 0.05 * lin(t, 0, DUR(seg)), 0.5, 0.5, 0, shake, t)

def s02(seg, t, li):   # "It's in Google Vids. Anyone with a Google account gets their new video model, Omni 1.2 Flash."
    img = bg(t, (8, 14, 34), (14, 40, 90), (4, 6, 18), (60, 160, 255)); pil = M.to_pil(img).convert("RGBA")
    p1, p2 = phr(seg, 1), phr(seg, 2)
    headline(pil, "GOOGLE VIDS", t, 0.05, 280, 170, WHITE, (20, 80, 220), rot=-3)
    place(pil, M.pill("vids.new", 56, (255, 255, 255), (20, 60, 200), UI), W / 2, 450, pop(t, 0.4), 2)
    if t >= p1:
        place(pil, M.pill("ANYONE WITH A GOOGLE ACCOUNT", 46, (255, 40, 80), WHITE, UI), W / 2, 620, pop(t, p1), -2)
    if t >= p2:
        chip = window("NEW MODEL", "Omni 1.2 Flash", 760, 230, (120, 60, 255), "*")
        place(pil, chip, W / 2 + 40, 900, pop(t, p2, 0.22), 3, 1, 0.5)
    place(pil, M.text_layer(SRC, 30, UI, (200, 205, 230), pad=6, shadow=False), W / 2, 1090, 1, 0, 0.8, 0)
    k = back_out(lin(t, 0.05, 0.45), 1.6)
    talk(pil, seg, li, t, mix(-300, 300, k), 1580, 0.95, 3)
    return M.camera(M.to_np(pil.convert("RGB")), 1.02 + 0.04 * lin(t, 0, DUR(seg)), 0.5, 0.5)

def s03(seg, t, li):   # "Type a sentence, boom, video. Drop in a picture, it comes alive. Same character, first frame to last!"
    img = bg(t, (6, 24, 30), (10, 60, 80), (4, 10, 14), (0, 230, 255)); pil = M.to_pil(img).convert("RGBA")
    p1, p2, p3 = phr(seg, 1), phr(seg, 2), phr(seg, 4) if len(seg["phr"]) > 4 else phr(seg, 3)
    if t < p2:
        headline(pil, "TEXT", t, 0.05, 230, 150, rot=-3, sc=(0, 120, 160))
        place(pil, prompt_box("a cat surfing a rainbow", lin(t, 0.2, p1) * 23), W / 2, 450, ease_out(lin(t, 0, 0.2)), -2, 1, 0.5)
        if t >= p1:
            headline(pil, "BOOM!", t, p1, 690, 170, GOLD, rot=5)
            place(pil, video_thumb(t), W / 2, 960, pop(t, p1 + 0.1, 0.22), -3, 1, 0.5)
    elif t < p3:
        headline(pil, "PHOTO", t, p2, 230, 150, rot=-3, sc=(0, 120, 160))
        alive = lin(t, p2 + 0.5, p2 + 0.9)
        still = Image.new("RGBA", (400, 400), (250, 240, 225, 255)); still.alpha_composite(cat(0.0 if alive == 0 else t, 400))
        ph = card(still, 20, 8, WHITE)
        place(pil, ph, W / 2, 620 + wobble(t, 10 * alive, 8), pop(t, p2, 0.22), -4 + wobble(t, 4 * alive, 7), 1, 0.5)
        if alive > 0: headline(pil, "IT COMES ALIVE", t, p2 + 0.5, 920, 130, GOLD, rot=3)
    else:
        headline(pil, "SAME CHARACTER", t, p3, 260, 140, rot=-2, sc=(0, 120, 160))
        place(pil, frame_strip(t), W / 2, 620, pop(t, p3 + 0.1, 0.25), 0, 1, 0.5)
        headline(pil, "FIRST TO LAST FRAME", t, p3 + 0.5, 930, 90, GOLD, rot=2)
    talk(pil, seg, li, t, 300, 1600, 0.9, 0)
    shake = 7 if p1 <= t < p1 + 0.3 else 0
    return M.camera(M.to_np(pil.convert("RGB")), 1.02 + 0.03 * ease_io(lin(t, 0, DUR(seg))), 0.5, 0.5, 0, shake, t)

def s04(seg, t, li):   # "But nothing is free. So I read the fine print. You're welcome."
    img = bg(t, (20, 10, 26), (44, 16, 50), (8, 4, 10), (200, 80, 255)); pil = M.to_pil(img).convert("RGBA")
    p1, p2 = phr(seg, 1), phr(seg, 2)
    if t < p1:
        headline(pil, "BUT...", t, 0.05, 330, 200, rot=-4)
        headline(pil, "NOTHING IS FREE", t, 0.45, 520, 130, GOLD, rot=3)
    elif t < p2:
        place(pil, fine_print(), W / 2, 520, pop(t, p1, 0.22), -3, 1, 0.5)
        mx = mix(250, 820, ease_io(lin(t, p1 + 0.2, p2)))
        place(pil, magnifier("3/mo\n15s"), mx, 560, pop(t, p1 + 0.2), -10, 1, 0.5)
        headline(pil, "THE FINE PRINT", t, p1 + 0.1, 900, 120, rot=-2)
    else:
        headline(pil, "YOU'RE", t, p2, 400, 180, rot=-4)
        headline(pil, "WELCOME", t, p2 + 0.2, 580, 200, GOLD, rot=3)
    talk(pil, seg, li, t, 290, 1590, 0.95, 2)
    return M.camera(M.to_np(pil.convert("RGB")), 1.02 + (0.06 if t >= p2 else 0), 0.5, 0.4)

def s05(seg, t, li):   # "Three videos. A MONTH. Fifteen seconds each. THREE!"
    img = bg(t, (30, 6, 14), (80, 14, 30), (12, 4, 10)); pil = M.to_pil(img).convert("RGBA")
    p1, p2, p3 = phr(seg, 1), phr(seg, 2), phr(seg, 3)
    if t < p3:
        headline(pil, "3 VIDEOS", t, 0.05, 260, 180, GOLD, rot=-3)
        if t >= p1: headline(pil, "A MONTH", t, p1, 440, 160, rot=3)
        for k in range(3):
            if t >= 0.2 + k * 0.15:
                place(pil, slot(k), W / 2 + (k - 1) * 250, 760, pop(t, 0.2 + k * 0.15), [-5, 3, 6][k], 1, 0.4)
        if t >= p2: place(pil, M.pill("15 SECONDS EACH", 60, (40, 40, 44), WHITE, UI), W / 2, 1010, pop(t, p2), -2)
    else:
        headline(pil, "THREE!", t, p3, 520, 360, GOLD, (200, 0, 40), rot=-5)
        for k in range(3): place(pil, slot(k, True, 150), W / 2 + (k - 1) * 200, 860, 1, [-5, 3, 6][k], 1, 0.4)
    talk(pil, seg, li, t, 290, 1600, 0.92, -2)
    img = M.to_np(pil.convert("RGB"))
    if 0 <= t - p3 < 0.16: img = M.flash(img, 0.7 * (1 - (t - p3) / 0.16))
    shake = 10 if 0 <= t - p3 < 0.45 else (4 if p1 <= t < p1 + 0.25 else 0)
    return M.camera(img, 1.02 + 0.05 * ease_io(lin(t, 0, DUR(seg))), 0.5, 0.5, 0, shake, t)

def s06(seg, t, li):   # "Real talk: write your prompt and storyboard first. Don't burn a free video on a test."
    img = M.bg_gradient(t, (10, 12, 22), (22, 26, 44), (6, 6, 12)); img = M.grid_overlay(img, t, (120, 140, 200), 0.04)
    pil = M.to_pil(img).convert("RGBA"); p1, p2 = phr(seg, 1), phr(seg, 2)
    headline(pil, "REAL TALK", t, 0.05, 260, 170, WHITE, (60, 60, 120), rot=0)
    if t >= p1:
        for k, lab in enumerate(["1. WRITE YOUR PROMPT", "2. STORYBOARD IT"]):
            tk = p1 + 0.2 + k * 0.9
            if t >= tk:
                place(pil, check_box(True, 110), 190, 470 + k * 170, pop(t, tk), -4, 1, 0.3)
                place(pil, M.pill(lab, 48, (60, 70, 120), WHITE, UI), 600, 470 + k * 170, pop(t, tk + 0.05), 0)
    if t >= p2:
        place(pil, window("Warning", "Don't burn a free\nvideo on a test.", 820, 290, (230, 150, 20)), W / 2, 960, pop(t, p2, 0.22), -3, 1, 0.5)
    talk(pil, seg, li, t, 290, 1610, 0.9, 0)
    return M.camera(M.to_np(pil.convert("RGB")), 1.0 + 0.06 * ease_io(lin(t, 0, DUR(seg))), 0.5, 0.5)

def s07(seg, t, li):   # "What would YOU make with your three? Comment below! I already wasted mine on a dancing cat."
    img = bg(t, (30, 6, 14), (70, 10, 30), (12, 4, 10)); pil = M.to_pil(img).convert("RGBA")
    p1, p2 = phr(seg, 1), phr(seg, 2)
    if t < p2:
        headline(pil, "WHAT WOULD", t, 0.05, 250, 130, rot=-3)
        headline(pil, "YOU MAKE?", t, 0.3, 400, 170, GOLD, rot=2)
        if t >= p1:
            headline(pil, "COMMENT BELOW!", t, p1, 620, 120, rot=-2)
    else:
        place(pil, cat(t), W / 2 + 160, 560, pop(t, p2, 0.25), 0, 1, 0.4)
        headline(pil, "...ON A DANCING CAT", t, p2 + 0.3, 900, 100, (220, 220, 240), (60, 0, 20), rot=2)
        place(pil, M.pill("GLITCH'S JOKE", 30, (60, 60, 70), WHITE, UI), W / 2, 1020, pop(t, p2 + 0.5), 0)
        
    talk(pil, seg, li, t, W / 2 - 200, 1560, 1.0, 0)
    return M.camera(M.to_np(pil.convert("RGB")), 1.02 + 0.04 * lin(t, 0, DUR(seg)), 0.5, 0.5)

SCENES = [s01, s02, s03, s04, s05, s06, s07]

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for si, seg in enumerate(SEG):
            for fr in [0.15, 0.4, 0.7, 0.92]:
                li = int(seg["n"] * fr); im = SCENES[si](seg, li / FPS, li)
                M.to_pil(im).resize((270, 480)).save(f"/tmp/st_{si}_{fr}.png")
        from glob import glob
        fs = sorted(glob("/tmp/st_*.png")); sh = Image.new("RGB", (270 * 4, 480 * 7))
        for i, f in enumerate(fs): sh.paste(Image.open(f), ((i % 4) * 270, (i // 4) * 480))
        sh.save(str(PROD / "qa/stills_sheet.jpg")); sys.exit()
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-tune", "animation", "-crf", "17", "-pix_fmt", "yuv420p", str(OUT_V)], stdin=subprocess.PIPE)
    for si, seg in enumerate(SEG):
        for li in range(seg["n"]):
            t = li / FPS; g = (seg["start"] + li) / FPS
            img = SCENES[si](seg, t, li)
            if si and li < 5: img = M.glitch_slices(img, g, 1 - li / 5)
            proc.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
        print("scene", si + 1, "done", flush=True)
    proc.stdin.close(); proc.wait()
    # ---------- audio: takes + SFX ----------
    sfx = []
    for si, seg in enumerate(SEG):
        s0 = seg["start"] / FPS; p = lambda k: s0 + phr(seg, k)
        if si: sfx += [("glitch.wav", s0, 0.5), ("whoosh.wav", max(0, s0 - 0.1), 0.4)]
        ev = {0: [("impact.wav", s0 + 0.02, .8), ("pop.wav", s0 + .25, .5), ("whoosh.wav", p(1) - .1, .5), ("impact.wav", p(2), 1.0), ("ding.wav", p(2) + .2, .6), ("pop.wav", p(3), .6)],
              1: [("pop.wav", s0 + .05, .5), ("pop.wav", s0 + .4, .5), ("pop.wav", p(1), .6), ("ding.wav", p(2), .5), ("pop.wav", p(2) + .3, .5)],
              2: [("pop.wav", s0 + .1, .4)] + [("pop.wav", s0 + .2 + k * 0.12, .15) for k in range(8)] + [("impact.wav", p(1), .7), ("whoosh.wav", p(2), .5), ("ding.wav", p(2) + .5, .5), ("pop.wav", p(4) if len(seg["phr"]) > 4 else p(3), .6)],
              3: [("pop.wav", s0 + .05, .4), ("boing.wav", s0 + .6, .4), ("whoosh.wav", p(1), .5), ("impact.wav", p(2), .6)],
              4: [("impact.wav", s0 + .05, .6)] + [("pop.wav", s0 + .2 + k * .15, .5) for k in range(3)] + [("impact.wav", p(1), .6), ("pop.wav", p(2), .6), ("impact.wav", p(3), 1.0), ("boing.wav", p(3) + .5, .4)],
              5: [("impact.wav", s0 + .05, .5), ("ding.wav", p(1) + .2, .5), ("ding.wav", p(1) + 1.1, .5), ("glitch.wav", p(2), .5)],
              6: [("pop.wav", s0 + .05, .6), ("pop.wav", s0 + .3, .5), ("pop.wav", p(1), .6), ("whoosh.wav", p(2), .4), ("boing.wav", p(2) + .4, .5)]}
        sfx += [e for e in ev[si] if e[1] < s0 + DUR(seg)]
    args = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT_V)]; fc = []
    for k, seg in enumerate(SEG):
        args += ["-i", str(PROD / f"audio/approved/{seg['take']}_v4_s40_sim75.mp3")]
        fc.append(f"[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{seg['n']/FPS:.4f}[v{k}]")
    nv = len(SEG)
    fc.append("".join(f"[v{k}]" for k in range(nv)) + f"concat=n={nv}:v=0:a=1,acompressor=threshold=-20dB:ratio=3" + (",volume=0" if os.environ.get("NOVOICE") else "") + "[voice]")
    for j, (name, at, gain) in enumerate(sfx):
        args += ["-i", str(PROD / "sfx" / name)]; ms = int(max(0, at) * 1000)
        fc.append(f"[{nv+1+j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain*0.45:.2f},adelay={ms}|{ms}[s{j}]")
    fc.append("[voice]" + "".join(f"[s{j}]" for j in range(len(sfx))) + f"amix=inputs={1+len(sfx)}:normalize=0:duration=first,atrim=0:{TOTAL/FPS:.4f},alimiter=limit=0.6:attack=2:release=50:level=false[mix]")
    args += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "pcm_s16le", str(PROD / "edit/_story_premix.mov")]
    subprocess.run(args, check=True)
    print("premix ok:", round(TOTAL / FPS, 2), "s,", len(sfx), "sfx")
