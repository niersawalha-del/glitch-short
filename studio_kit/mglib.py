"""Small motion-graphics toolkit for the GLITCH channel-revival Short (1080x1920, 24 fps).
Everything is drawn from scratch with PIL/numpy; real screenshots/sheets are passed in as images."""
import math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops

W, H, FPS = 1080, 1920, 24
FONT_ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
FONT_ARCH = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
FONT_INTER_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FONT_INTER_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lin(t, t0, t1): return clamp((t - t0) / max(1e-6, t1 - t0))
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in(x): return x ** 3
def ease_io(x): return x * x * (3 - 2 * x)
def back_out(x, s=1.70158):
    x -= 1; return x * x * ((s + 1) * x + s) + 1
def elastic(x):
    if x <= 0: return 0
    if x >= 1: return 1
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi / 3)) + 1
def mix(a, b, k): return a + (b - a) * k

# ---------- backgrounds ----------
_rng = np.random.default_rng(3)
_grain = [(_rng.random((H // 2, W // 2)) * 255).astype(np.uint8) for _ in range(6)]

def bg_gradient(t, c1=(26, 6, 14), c2=(58, 10, 40), c3=(10, 4, 18), sat=1.0):
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    wob = 0.15 * np.sin(t * 0.8 + x * 3)
    k = np.clip(y + wob, 0, 1)[..., None]
    a = np.array(c1, np.float32); b = np.array(c2, np.float32); c = np.array(c3, np.float32)
    img = np.where(k < 0.5, a + (b - a) * (k / 0.5), b + (c - b) * ((k - 0.5) / 0.5))
    img = np.broadcast_to(img, (H, W, 3)).astype(np.float32)
    if sat < 1:
        g = img.mean(2, keepdims=True); img = g + (img - g) * sat
    return img

def grid_overlay(img, t, color=(255, 60, 90), alpha=0.07, spacing=90, speed=40):
    o = Image.new('L', (W, H), 0); d = ImageDraw.Draw(o)
    off = int(t * speed) % spacing
    for x in range(-spacing, W + spacing, spacing): d.line([(x + off, 0), (x + off, H)], fill=255, width=2)
    for y in range(-spacing, H + spacing, spacing): d.line([(0, y + off), (W, y + off)], fill=255, width=2)
    m = np.asarray(o, np.float32)[..., None] / 255 * alpha
    return img * (1 - m) + np.array(color, np.float32) * m

def particles(img, t, n=60, color=(255, 120, 160), seed=1, speed=60, size=3, alpha=0.6):
    r = np.random.default_rng(seed)
    xs = r.random(n) * W; ys = r.random(n) * H; sp = 0.5 + r.random(n); ph = r.random(n) * 6
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(n):
        y = (ys[i] - t * speed * sp[i]) % H; x = xs[i] + 20 * math.sin(t + ph[i])
        a = int(255 * alpha * (0.5 + 0.5 * math.sin(t * 2 + ph[i])))
        s = size * sp[i]
        d.ellipse([x - s, y - s, x + s, y + s], fill=color + (a,))
    pil = Image.alpha_composite(pil.convert('RGBA'), ov).convert('RGB')
    return np.asarray(pil).astype(np.float32)

def grain(img, t, amt=10):
    g = _grain[int(t * FPS) % len(_grain)]
    g = np.asarray(Image.fromarray(g).resize((W, H), Image.NEAREST)).astype(np.float32)[..., None]
    return img + (g - 128) / 128 * amt

def vignette(img, s=0.55):
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip(1 - s * np.clip(r - 0.55, 0, None) ** 1.5, 0, 1)[..., None]
    return img * v
_vig = None
def vignette_fast(img):
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _vig = np.clip(1 - 0.6 * np.clip(r - 0.55, 0, None) ** 1.5, 0, 1)[..., None].astype(np.float32)
    return img * _vig

# ---------- compositing ----------
def to_pil(img): return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
def to_np(pil): return np.asarray(pil.convert('RGB')).astype(np.float32)

def card(im, radius=26, border=0, border_col=(255, 255, 255), shadow=True):
    """Return RGBA card with rounded corners (+ optional border)."""
    im = im.convert('RGBA'); w, h = im.size
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
    if border:
        d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius, outline=border_col + (255,), width=border)
    return im

def place(base_pil, layer_rgba, cx, cy, scale=1.0, rot=0.0, alpha=1.0, shadow=0.5, shadow_off=(0, 18), shadow_blur=22):
    """Paste RGBA layer centred at (cx,cy) with scale/rotation/alpha (+ soft drop shadow)."""
    if alpha <= 0.003 or scale <= 0.003: return base_pil
    lw, lh = layer_rgba.size
    L = layer_rgba.resize((max(1, int(lw * scale)), max(1, int(lh * scale))), Image.BICUBIC)
    if rot: L = L.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = L.getchannel('A').point(lambda v: int(v * alpha)); L.putalpha(a)
    x = int(cx - L.width / 2); y = int(cy - L.height / 2)
    if shadow > 0:
        sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sa = L.getchannel('A').point(lambda v: int(v * shadow))
        sh.putalpha(sa); sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
        base_pil.alpha_composite(sh, (x + shadow_off[0], y + shadow_off[1])) if base_pil.mode == 'RGBA' else base_pil.paste(sh, (x + shadow_off[0], y + shadow_off[1]), sh)
    if base_pil.mode == 'RGBA':
        base_pil.alpha_composite(L, (x, y)) if 0 <= x and 0 <= y and x + L.width <= base_pil.width and y + L.height <= base_pil.height else base_pil.paste(L, (x, y), L)
    else:
        base_pil.paste(L, (x, y), L)
    return base_pil

def text_layer(txt, size, path=FONT_ANTON, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), pad=20, shadow=True):
    f = font(path, size)
    d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    bb = d0.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def pill(txt, size=40, bg=(255, 40, 80), fg=(255, 255, 255), path=FONT_INTER_XB, padx=34, pady=18):
    f = font(path, size); d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    bb = d0.textbbox((0, 0), txt, font=f); w = bb[2] - bb[0] + padx * 2; h = bb[3] - bb[1] + pady * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg + (255,))
    d.text((padx - bb[0], pady - bb[1]), txt, font=f, fill=fg)
    return im

def pop(t, t0, dur=0.35):
    """scale for a 'pop in' starting at t0"""
    x = lin(t, t0, t0 + dur)
    return back_out(x, 2.2) if x > 0 else 0.0

# ---------- chroma key ----------
def key_green(fr_rgb):
    a = fr_rgb.astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dom = g - np.maximum(r, b)
    alpha = np.clip(1 - (dom - 35) / 60, 0, 1)        # dom<35 opaque, dom>95 transparent
    g2 = np.minimum(g, np.maximum(r, b) + 12)          # despill
    a[..., 1] = np.where(dom > 10, g2, g)
    rgba = np.dstack([a, alpha * 255]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    al = im.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(al)
    return im

class Clip:
    """Decoded video frames (RGB numpy) with random access by time."""
    def __init__(self, path, w=None, h=None, t_in=0.0, t_out=None):
        import json
        info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'json', path], capture_output=True, text=True).stdout
        s = json.loads(info)['streams'][0]; self.w, self.h = w or s['width'], h or s['height']
        vf = f'fps={FPS},scale={self.w}:{self.h}:flags=lanczos'
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(t_in), '-i', path] + (['-t', str(t_out - t_in)] if t_out else []) + ['-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True).stdout
        n = len(raw) // (self.w * self.h * 3)
        self.frames = np.frombuffer(raw[:n * self.w * self.h * 3], np.uint8).reshape(n, self.h, self.w, 3)
        self.dur = n / FPS
    def at(self, t, loop=False):
        i = int(t * FPS)
        if loop: i %= len(self.frames)
        return self.frames[max(0, min(len(self.frames) - 1, i))]

# ---------- effects ----------
def rgb_split(img, amt):
    s = int(amt)
    if s < 1: return img
    o = img.copy()
    o[:, s:, 0] = img[:, :-s, 0]; o[:, :-s, 2] = img[:, s:, 2]
    return o

def glitch_slices(img, t, strength, seed=0):
    if strength <= 0.01: return img
    r = np.random.default_rng(int(t * FPS) + seed); o = img.copy()
    for _ in range(int(6 + 18 * strength)):
        y = r.integers(0, H - 40); h = r.integers(8, 90); dx = int((r.random() - 0.5) * 220 * strength)
        o[y:y + h] = np.roll(img[y:y + h], dx, axis=1)
    o = rgb_split(o, 18 * strength)
    lines = (np.arange(H) % 4 == 0)[:, None, None]
    return np.where(lines, o * (1 - 0.25 * strength), o)

def desaturate(img, k):
    g = img.mean(2, keepdims=True); return g + (img - g) * (1 - k)

def camera(img, zoom=1.0, cx=0.5, cy=0.5, rot=0.0, shake=0.0, t=0.0):
    zoom = max(1.0, zoom)
    if zoom == 1.0 and rot == 0 and shake == 0: return img
    pil = to_pil(img)
    if shake:
        cx += shake * 0.004 * math.sin(t * 37); cy += shake * 0.004 * math.cos(t * 29)
    w, h = W / zoom, H / zoom
    x0 = clamp(cx * W - w / 2, 0, W - w); y0 = clamp(cy * H - h / 2, 0, H - h)
    if rot: pil = pil.rotate(rot, resample=Image.BICUBIC)
    pil = pil.resize((W, H), Image.BICUBIC, box=(x0, y0, min(W, x0 + w), min(H, y0 + h)))
    return to_np(pil)

def flash(img, k): return img * (1 - k) + 255 * k
