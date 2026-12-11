"""Nawara 'Dream' ad v2 - follows Nawara_Dream_Ad_Script_v1:
logo -> S1 S2 S3 S4 -> D1..D10 -> S13 -> end card.
Real clips are used for S1-S4, D1, S13. D2-D10 are motion-graphic stand-ins
(no AI video available here) with the real bottle photo + Arabic notes on top."""
import glob, math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

U = "/root/.claude/uploads/c73aed51-6c00-5add-9e8d-c5a68654b1dc"
IMGS = "/tmp/claude-0/s/426492720693/scratchpad/imgs"
WORK = "/tmp/claude-0/s/426492720693/scratchpad/work4"
OUT = "/home/user/GL-TB-Analysis/nawara_ad"
os.makedirs(WORK, exist_ok=True)
W, H, FPS = 1080, 1920, 24

CLIP1 = f"{U}/84db6d0f-gemini_generated_video_d5a8cea7.mp4"   # enter shop -> holds bottle  (S1, S13)
CLIP2 = f"{U}/fddda2eb-gemini_generated_video_f26b42e3.mp4"   # browsing                    (S2)
CLIP3 = f"{U}/32c634b1-gemini_generated_video_8850092a.mp4"   # spray on wrist              (S3)
CLIP4 = f"{U}/996add43-gemini_generated_video_fdb2d060.mp4"   # smells, eyes closed         (S4)
CLIP5 = f"{U}/71b58d93-gemini_generated_video_811a1341.mp4"   # mango orchard               (D1)

CREAM = (244, 240, 228)
INK = (84, 76, 58)
GOLD = (196, 160, 98)
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
AR = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

DREAM_SEC = 3.6
# idx, brand, name, 3 notes (from the script)
DREAMS = [
    ("01", "Paco Rabanne", "Fame", ["مانجا", "ياسمين", "فانيليا"]),
    ("02", "Laverne", "Blue Elixir", ["زعفران", "قرفة", "عنبر"]),
    ("03", "Laverne", "Sense Forever", ["خوخ", "زهر البرتقال", "ورد"]),
    ("04", "Laverne", "Blue Bakhur", ["شاي أسود", "ميموزا", "بخور"]),
    ("05", "Arabiyat Prestige", "Marwa", ["ليمون", "زنجبيل", "نيرولي"]),
    ("06", "Mugler", "Alien Eau Extraordinaire", ["نيرولي", "زهرة التياري", "عنبر أبيض"]),
    ("07", "Asdaaf", "Ameerat Al Arab Privé Rose", ["فراولة", "ورد", "ياسمين"]),
    ("08", "Lattafa", "Ameerat Al Arab", ["ياسمين", "كراميل", "فانيليا"]),
    ("09", "Amouage", "Guidance 46", ["كمثرى", "لبان", "ماء ورد"]),
    ("10", "Paco Rabanne", "Olympéa Legend", ["برقوق", "فانيليا", "زهر النخيل"]),
]

# themes for the synthetic dreams: top, bottom, glow, hills, particle recipe
THEMES = {
    "02": dict(top=(6, 14, 46), bot=(176, 92, 24), glow=(255, 170, 60, 0.55), gpos=(0.5, 0.95),
               hills=[(0.74, 70, (40, 22, 18)), (0.86, 50, (22, 12, 12))],
               parts=[("dot", (255, 190, 90), 26, 8, 22), ("stick", (150, 90, 45), 14, 26, 34),
                      ("strand", (255, 110, 30), 10, 22, 40), ("ring", (255, 200, 90), 8, 40, 70)]),
    "03": dict(top=(255, 222, 212), bot=(246, 164, 170), glow=(255, 240, 220, 0.6), gpos=(0.5, 0.3),
               hills=[(0.9, 40, (232, 150, 160))],
               parts=[("petal", (255, 245, 240), 30, 28, 52), ("petal", (255, 170, 185), 22, 30, 56),
                      ("fruit", (255, 170, 120), 7, 46, 70), ("fruit", (200, 40, 80), 8, 26, 40)]),
    "04": dict(top=(16, 66, 78), bot=(204, 176, 96), glow=(255, 230, 150, 0.5), gpos=(0.7, 0.35),
               hills=[(0.62, 90, (30, 92, 92)), (0.76, 70, (22, 70, 72)), (0.9, 50, (14, 48, 52))],
               parts=[("smoke", (240, 235, 220), 12, 160, 260), ("dot", (255, 214, 40), 30, 10, 22),
                      ("petal", (30, 40, 28), 14, 24, 44)]),
    "05": dict(top=(146, 204, 236), bot=(252, 236, 176), glow=(255, 250, 220, 0.7), gpos=(0.8, 0.2),
               hills=[(0.8, 60, (70, 150, 190)), (0.92, 40, (240, 225, 150))],
               parts=[("ring", (255, 214, 60), 10, 70, 110), ("ring", (255, 150, 40), 6, 70, 100),
                      ("petal", (255, 255, 255), 20, 24, 44), ("stick", (200, 140, 70), 10, 26, 40),
                      ("dot", (255, 255, 255), 18, 8, 16)]),
    "06": dict(top=(255, 232, 176), bot=(116, 198, 200), glow=(255, 246, 210, 0.9), gpos=(0.5, 0.52),
               hills=[(0.62, 12, (150, 215, 215)), (0.8, 18, (96, 182, 186))],
               parts=[("petal", (255, 255, 250), 26, 30, 56), ("dot", (255, 225, 120), 40, 6, 16),
                      ("smoke", (255, 250, 230), 8, 200, 300)]),
    "07": dict(top=(255, 194, 208), bot=(190, 62, 108), glow=(255, 220, 200, 0.55), gpos=(0.5, 0.25),
               hills=[(0.88, 50, (170, 50, 92))],
               parts=[("petal", (240, 90, 130), 34, 36, 66), ("petal", (255, 170, 190), 26, 30, 56),
                      ("fruit", (214, 40, 60), 8, 44, 62), ("fruit", (110, 40, 110), 8, 36, 50),
                      ("petal", (255, 255, 255), 10, 22, 36)]),
    "08": dict(top=(58, 8, 24), bot=(176, 66, 30), glow=(255, 190, 90, 0.5), gpos=(0.5, 0.6),
               hills=[(0.86, 40, (30, 4, 12))],
               parts=[("dot", (255, 196, 80), 24, 10, 24), ("fruit", (230, 160, 40), 9, 30, 46),
                      ("petal", (140, 80, 190), 12, 24, 44), ("dot", (255, 225, 140), 30, 14, 34),
                      ("petal", (255, 250, 240), 10, 22, 40)]),
    "09": dict(top=(252, 206, 150), bot=(192, 92, 72), glow=(255, 235, 190, 0.7), gpos=(0.5, 0.3),
               hills=[(0.66, 110, (150, 70, 60)), (0.82, 80, (110, 46, 46)), (0.94, 40, (78, 32, 36))],
               parts=[("smoke", (255, 248, 235), 12, 170, 280), ("fruit", (150, 110, 60), 7, 26, 38),
                      ("dot", (255, 255, 255), 24, 6, 14), ("petal", (255, 180, 110), 16, 24, 40),
                      ("strand", (255, 120, 30), 6, 22, 36)]),
    "10": dict(top=(255, 176, 96), bot=(20, 156, 164), glow=(255, 214, 120, 0.8), gpos=(0.5, 0.45),
               hills=[(0.6, 60, (230, 140, 70)), (0.74, 50, (190, 100, 50)), (0.86, 30, (22, 150, 156))],
               parts=[("fruit", (70, 20, 60), 8, 40, 56), ("petal", (255, 250, 245), 14, 28, 50),
                      ("dot", (255, 224, 140), 40, 6, 16), ("petal", (255, 200, 120), 8, 28, 48)]),
}

# ---------------------------------------------------------------- helpers
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))

def spaced(draw, center, text, font, fill, spacing):
    widths = [draw.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = center[0] - total / 2
    for c, w in zip(text, widths):
        draw.text((x, center[1]), c, font=font, fill=fill)
        x += w + spacing

def shadowed(layer, strength=0.85, blur=5):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(layer.getchannel("A").point(lambda v: int(v * strength)).filter(ImageFilter.GaussianBlur(blur)))
    sh.alpha_composite(layer)
    return sh

def with_alpha(layer, a):
    if a >= 0.999:
        return layer
    out = layer.copy()
    out.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    return out

# ---------------------------------------------------------------- particles
def sprite(kind, color, size):
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    if kind == "dot":
        for r in range(c, 0, -1):
            a = int(255 * (1 - r / c) ** 1.6)
            d.ellipse((c - r, c - r, c + r, c + r), fill=color + (a,))
    elif kind == "petal":
        w, h = int(S * 0.30), int(S * 0.46)
        d.ellipse((c - w, c - h, c + w, c + h), fill=color + (235,))
        d.ellipse((c - w // 3, c - h // 2, c + w // 3, c + h // 3),
                  fill=tuple(min(255, v + 25) for v in color) + (150,))
    elif kind == "stick":
        w, h = int(S * 0.07), int(S * 0.42)
        d.rounded_rectangle((c - w, c - h, c + w, c + h), w, fill=color + (255,))
    elif kind == "strand":
        w, h = max(2, int(S * 0.02)), int(S * 0.46)
        d.rounded_rectangle((c - w, c - h, c + w, c + h), w, fill=color + (255,))
    elif kind == "ring":
        r = int(S * 0.44)
        d.ellipse((c - r, c - r, c + r, c + r), fill=color + (255,))
        r2 = int(r * 0.86)
        d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=tuple(min(255, v + 40) for v in color) + (255,))
        for k in range(8):
            a = k * math.pi / 4
            d.line((c, c, c + r2 * math.cos(a), c + r2 * math.sin(a)), fill=color + (255,), width=max(2, S // 60))
    elif kind == "fruit":
        r = int(S * 0.40)
        d.ellipse((c - r, c - r, c + r, c + r), fill=color + (255,))
        hr = r // 3
        d.ellipse((c - r // 2, c - r // 2, c - r // 2 + hr, c - r // 2 + hr),
                  fill=tuple(min(255, v + 90) for v in color) + (200,))
    elif kind == "smoke":
        r = int(S * 0.24)
        d.ellipse((c - r, c - r, c + r, c + r), fill=color + (70,))
        im = im.filter(ImageFilter.GaussianBlur(S * 0.07))
    im = im.resize((size, size), Image.LANCZOS)
    if kind in ("petal", "fruit"):
        im = im.filter(ImageFilter.GaussianBlur(0.6))
    return im

class Particles:
    def __init__(self, recipe, seed, up=False, scale=1.0):
        rnd = random.Random(seed)
        self.items = []
        for kind, color, n, smin, smax in recipe:
            for _ in range(n):
                size = int(rnd.randint(smin, smax) * scale)
                self.items.append(dict(
                    spr=sprite(kind, color, max(8, size)), kind=kind,
                    x=rnd.uniform(-0.05, 1.05) * W, y=rnd.uniform(0, 1) * (H + 400),
                    vy=(-1 if up else 1) * rnd.uniform(110, 330) * (0.5 if kind == "smoke" else 1),
                    sway=rnd.uniform(20, 120), sf=rnd.uniform(0.3, 1.2), ph=rnd.uniform(0, 6.28),
                    rot=rnd.uniform(0, 360), rv=rnd.uniform(-90, 90) if kind not in ("dot", "smoke") else 0))
        self.up = up

    def draw(self, base, t):
        for p in self.items:
            y = (p["y"] + p["vy"] * t) % (H + 400) - 200
            x = p["x"] + p["sway"] * math.sin(p["sf"] * t * 2 + p["ph"])
            s = p["spr"]
            if p["rv"]:
                s = s.rotate(p["rot"] + p["rv"] * t, resample=Image.BICUBIC, expand=True)
            base.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)

# ---------------------------------------------------------------- dream backgrounds
def make_bg(theme, seed):
    bw, bh = W + 140, H + 140
    top, bot = theme["top"], theme["bot"]
    col = np.zeros((bh, 1, 3), dtype=np.float32)
    ys = np.linspace(0, 1, bh)[:, None] ** 1.1
    for i in range(3):
        col[:, 0, i] = top[i] + (bot[i] - top[i]) * ys[:, 0]
    arr = np.repeat(col, bw, axis=1)
    im = Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")
    g = theme["glow"]
    gl = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    gx, gy = int(theme["gpos"][0] * bw), int(theme["gpos"][1] * bh)
    ImageDraw.Draw(gl).ellipse((gx - 520, gy - 520, gx + 520, gy + 520), fill=tuple(g[:3]) + (int(255 * g[3]),))
    gl = gl.filter(ImageFilter.GaussianBlur(190))
    im = Image.alpha_composite(im, gl)
    rnd = random.Random(seed)
    for base_y, amp, colr in theme["hills"]:
        pts = [(0, bh)]
        f1, f2 = rnd.uniform(0.002, 0.004), rnd.uniform(0.006, 0.011)
        p1, p2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
        for x in range(0, bw + 20, 20):
            y = base_y * bh + amp * math.sin(x * f1 + p1) + amp * 0.35 * math.sin(x * f2 + p2)
            pts.append((x, y))
        pts.append((bw, bh))
        layer = Image.new("RGBA", (bw, bh), tuple(colr) + (0,))
        ImageDraw.Draw(layer).polygon(pts, fill=tuple(colr) + (255,))
        layer = layer.filter(ImageFilter.GaussianBlur(2))
        im = Image.alpha_composite(im, layer)
    # soft bokeh
    bk = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(bk)
    for _ in range(26):
        r = rnd.randint(30, 110)
        x, y = rnd.randint(0, bw), rnd.randint(0, int(bh * 0.8))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(14, 34)))
    bk = bk.filter(ImageFilter.GaussianBlur(10))
    return Image.alpha_composite(im, bk).convert("RGB")

# ---------------------------------------------------------------- product overlay
CARD_W, CARD_H = 340, 370

def make_card(path):
    im = Image.open(path).convert("RGB")
    cw, ch = CARD_W, CARD_H
    s = ch / im.height if im.height / im.width > 1.4 else cw / im.width
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    card = Image.new("RGB", (cw, ch), (255, 255, 255))
    card.paste(im, ((cw - im.width) // 2, (ch - im.height) // 2))
    m = Image.new("L", (cw * 2, ch * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, cw * 2 - 1, ch * 2 - 1), 52, fill=255)
    m = m.resize((cw, ch), Image.LANCZOS)
    pad = 90
    layer = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    glow = Image.new("L", layer.size, 0)
    glow.paste(m.point(lambda v: int(v * 0.55)), (pad, pad))
    glow = glow.filter(ImageFilter.GaussianBlur(34))
    layer.paste((255, 226, 160, 255), (0, 0), glow)           # warm halo around the card
    layer.alpha_composite(Image.merge("RGBA", (*card.split(), m)), (pad, pad))
    return layer, pad

def wrap_name(draw, name, max_w, start=56):
    fs = start
    while fs > 34:
        f = ImageFont.truetype(SERIF, fs)
        words, lines, cur = name.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=f) <= max_w:
                cur = t
            else:
                lines.append(cur); cur = w
        lines.append(cur)
        if len(lines) <= 2 and all(draw.textlength(l, font=f) <= max_w for l in lines):
            return f, lines
        fs -= 2
    return ImageFont.truetype(SERIF, 34), [name]

class Overlay:
    CX = 745           # centre of the text block
    def __init__(self, idx, brand, name, notes):
        path = glob.glob(f"{IMGS}/{idx} *.jpg")[0]
        self.card, self.pad = make_card(path)
        # scrim
        sc = np.zeros((H, 1, 4), dtype=np.uint8)
        y0 = 1080
        a = np.clip((np.arange(H) - y0) / (H - y0), 0, 1) ** 1.2 * 215
        sc[:, 0, 3] = a.astype("uint8")
        self.scrim = Image.fromarray(np.repeat(sc, W, axis=1), "RGBA")
        # text
        d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        t = Image.new("RGBA", (620, 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(t)
        spaced(d, (310, 0), brand.upper(), ImageFont.truetype(SANS, 25), (246, 226, 180), 6)
        f, lines = wrap_name(d, name, 600)
        y = 46
        for ln in lines:
            d.text((310, y), ln, font=f, fill=(255, 255, 255), anchor="mt")
            y += f.size + 6
        self.title = shadowed(t)
        self.title_h = y
        fa = ImageFont.truetype(AR, 52)
        self.notes = []
        for n in notes:
            L = Image.new("RGBA", (620, 84), (0, 0, 0, 0))
            dd = ImageDraw.Draw(L)
            dd.text((310, 6), n, font=fa, fill=(255, 236, 178), anchor="mt", direction="rtl", language="ar")
            wd = dd.textlength(n, font=fa, direction="rtl", language="ar")
            dd.line((310 - wd / 2 - 10, 76, 310 + wd / 2 + 10, 76), fill=(255, 226, 150, 150), width=2)
            self.notes.append(shadowed(L))

    def apply(self, frame, t):
        """frame: RGB PIL image -> RGBA with overlay composited"""
        f = frame.convert("RGBA")
        f.alpha_composite(self.scrim)
        a = ease((t - 0.1) / 0.5)
        bob = 9 * math.sin(t * 2.2)
        cx, cy = 40 - self.pad, 1210 - self.pad + int((1 - a) * 50 + bob)
        f.alpha_composite(with_alpha(self.card, a), (cx, cy))
        f.alpha_composite(with_alpha(self.title, ease((t - 0.3) / 0.5)), (self.CX - 310, 1232))
        ny = 1232 + int(self.title_h) + 24
        for i, n in enumerate(self.notes):
            ts = 0.9 + i * 0.75
            p = ease((t - ts) / 0.45)
            if p <= 0:
                continue
            over = 1 + 0.10 * math.sin(min(1, (t - ts) / 0.45) * math.pi)   # little pop
            nn = n if abs(over - 1) < 0.002 else n.resize((int(n.width * over), int(n.height * over)), Image.LANCZOS)
            f.alpha_composite(with_alpha(nn, p), (self.CX - nn.width // 2, ny + i * 84 + int((1 - p) * 28) - (nn.height - n.height) // 2))
        return f.convert("RGB")

# ---------------------------------------------------------------- frame sources
def clip_frames(src, ss, dur):
    n = round(dur * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", src, "-t", str(dur + 0.2),
                          "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    k = 0
    last = None
    while k < n:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            if last is None:
                raise RuntimeError("no frames")
            buf = last
        last = buf
        yield Image.frombytes("RGB", (W, H), buf)
        k += 1
    p.stdout.close(); p.kill()

def dream_frames(idx, dur):
    th = THEMES[idx]
    bg = make_bg(th, int(idx))
    ps = Particles(th["parts"], int(idx) * 7, up=False)
    n = round(dur * FPS)
    for k in range(n):
        t = k / FPS
        ox = int(70 + 55 * math.sin(t * 0.5)); oy = int(70 + 40 * (t / dur))
        fr = bg.crop((ox, oy, ox + W, oy + H))
        ps.draw(fr, t)
        yield fr

def logo_assets():
    logo = Image.open(f"{U}/ffd87582-image.jpg").convert("RGB")
    crop = logo.crop((120, 640, 960, 1190))
    arr = np.asarray(crop)
    border = np.concatenate([arr[:6].reshape(-1, 3), arr[-6:].reshape(-1, 3),
                             arr[:, :6].reshape(-1, 3), arr[:, -6:].reshape(-1, 3)])
    bg = tuple(int(v) for v in np.median(border, axis=0))
    s = 940 / crop.width
    crop = crop.resize((round(crop.width * s), round(crop.height * s)), Image.LANCZOS)
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).rectangle((26, 26, crop.width - 27, crop.height - 27), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(16))
    return crop, mask, bg

def logo_frames(dur, cta=False, glint=True):
    crop, mask, bg = logo_assets()
    base = Image.new("RGB", (W, H), bg)
    ly = 560 if cta else 700
    base.paste(crop, ((W - crop.width) // 2, ly), mask)
    if cta:
        d = ImageDraw.Draw(base)
        fa = ImageFont.truetype(AR, 58)
        d.text((W / 2, 1240), "للطلب ابعتلنا رسالة على الصفحة", font=fa, fill=INK, anchor="mt",
               direction="rtl", language="ar")
        d.line((W / 2 - 60, 1345, W / 2 + 60, 1345), fill=GOLD, width=3)
        spaced(d, (W / 2, 1385), "NAWARA  BAGS & FRAGRANCES", ImageFont.truetype(SANS, 30), INK, 8)
    # stroke mask for glint (only where logo ink is)
    barr = np.asarray(base).astype(np.int16)
    ink = np.clip((np.array(bg, dtype=np.int16).sum() - barr.sum(2)) / 90.0, 0, 1)
    ink = np.asarray(Image.fromarray((ink * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
    yy, xx = np.mgrid[0:H, 0:W]
    n = round(dur * FPS)
    for k in range(n):
        t = k / (n - 1)
        a = ease(t / 0.22)
        fr = base
        if glint:
            pos = -300 + (W + 700) * ease((t - 0.18) / 0.55)
            band = np.exp(-(((xx + yy * 0.45) - pos) / 75.0) ** 2)
            add = (band * ink * 190)[..., None] * np.array([1.0, 0.92, 0.62])[None, None, :]
            fa = np.clip(barr + add, 0, 255).astype("uint8")
            fr = Image.fromarray(fa, "RGB")
        z = 1.0 + 0.025 * ease(t)
        if z > 1.0005:
            fr = fr.resize((round(W * z), round(H * z)), Image.BILINEAR)
            ox, oy = (fr.width - W) // 2, (fr.height - H) // 2
            fr = fr.crop((ox, oy, ox + W, oy + H))
        yield Image.blend(Image.new("RGB", (W, H), CREAM), fr, a)

def encode(frames, out, fn=None):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-pix_fmt", "yuv420p", "-crf", "15", "-preset", "fast", out], stdin=subprocess.PIPE)
    for k, f in enumerate(frames):
        if fn:
            f = fn(f, k / FPS)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()

# ---------------------------------------------------------------- music
def make_music(path, dur, drop, bpm=104):
    sr = 44100
    N = int(sr * dur)
    L = np.zeros(N); R = np.zeros(N)
    beat = 60.0 / bpm
    def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
    prog = [(45, [57, 60, 64]), (41, [53, 57, 60]), (48, [55, 60, 64]), (43, [55, 59, 62])]   # Am F C G
    def add(arr, start, sig, gain=1.0):
        i = int(start * sr)
        if i >= N: return
        j = min(N, i + len(sig))
        arr[i:j] += sig[:j - i] * gain
    def tone(freq, length, decay, harm=(1, .35, .12), attack=0.004):
        t = np.arange(int(length * sr)) / sr
        s = sum(h * np.sin(2 * np.pi * freq * (k + 1) * t) for k, h in enumerate(harm))
        return s * np.exp(-t * decay) * np.minimum(1, t / attack)
    rng = np.random.default_rng(3)
    nbars = int(dur / (4 * beat)) + 1
    for b in range(nbars):
        t0 = b * 4 * beat
        root, tri = prog[b % 4]
        # pad (soft, slow)
        for m in tri + [root + 12]:
            t = np.arange(int(4.4 * beat * sr)) / sr
            env = np.minimum(1, t / 0.8) * np.minimum(1, (4.4 * beat - t) / 0.8)
            s = (np.sin(2 * np.pi * mf(m) * t) + 0.3 * np.sin(2 * np.pi * mf(m) * 2.003 * t)) * env * 0.05
            add(L, t0, s); add(R, t0 + 0.012, s)
        # arpeggio
        pat = [0, 1, 2, 1, 2, 1, 2, 1]
        for i, pi_ in enumerate(pat):
            ts = t0 + i * beat / 2
            g = 0.10 if ts < drop else 0.15
            s = tone(mf(tri[pi_] + 12), 0.55, 6.0)
            add(L, ts, s, g * (1 if i % 2 == 0 else 0.8)); add(R, ts + 0.015, s, g * 0.8)
        if t0 + 4 * beat > drop:
            for q in range(4):
                ts = t0 + q * beat
                if ts < drop - 0.01: continue
                bs = tone(mf(root), 0.5, 5.0, harm=(1, .25))
                add(L, ts, bs, 0.30); add(R, ts, bs, 0.30)
                tk = np.arange(int(0.22 * sr)) / sr
                kick = np.sin(2 * np.pi * np.cumsum(45 + 95 * np.exp(-tk * 30)) / sr) * np.exp(-tk * 14)
                add(L, ts, kick, 0.55); add(R, ts, kick, 0.55)
                if q % 2 == 1:
                    cn = np.arange(int(0.16 * sr)) / sr
                    ns = rng.standard_normal(len(cn)); ns = np.diff(ns, prepend=0) * np.exp(-cn * 24)
                    add(L, ts, ns, 0.20); add(R, ts, ns, 0.20)
            for e in range(8):
                ts = t0 + e * beat / 2
                if ts < drop - 0.01: continue
                hn = np.arange(int(0.05 * sr)) / sr
                ns = np.diff(rng.standard_normal(len(hn)), prepend=0) * np.exp(-hn * 90)
                add(L, ts, ns, 0.10 if e % 2 else 0.05); add(R, ts, ns, 0.10 if e % 2 else 0.05)
    # riser into the drop
    rl = 2.2
    tt = np.arange(int(rl * sr)) / sr
    ns = np.diff(rng.standard_normal(len(tt)), prepend=0) * (tt / rl) ** 2.2
    add(L, drop - rl, ns, 0.16); add(R, drop - rl, ns, 0.16)
    # sparkle on every dream start would need timings; keep global shimmer instead
    out = np.stack([L, R], 1)
    t = np.arange(N) / sr
    out *= np.minimum(1, t / 0.4)[:, None] * np.minimum(1, (dur - t) / 1.6)[:, None]
    out = out / max(1e-6, np.abs(out).max()) * 0.85
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes())

# ---------------------------------------------------------------- main
# (clip, start, flip, zoom, anchor, reverse) ; anchor = where the zoom crop sits: c / t / b
RET_SPEC = [
    # R1 right shelf
    ((CLIP2, 0.5, False, 1.00, "c", False), (CLIP3, 4.6, False, 1.00, "c", False)),
    # R2 left shelf (mirrored)
    ((CLIP2, 6.0, True, 1.00, "c", False), (CLIP3, 0.5, True, 1.00, "c", False)),
    # R3 front display table (walks toward camera, punch-in)
    ((CLIP1, 0.3, False, 1.22, "c", False), (CLIP4, 2.2, False, 1.00, "c", False)),
    # R4 goes back into the shop (walk played backwards)
    ((CLIP1, 0.3, False, 1.00, "c", True), (CLIP3, 6.5, True, 1.10, "c", False)),
    # R5 high shelf (low-angle feel: crop top, mirrored)
    ((CLIP1, 4.2, True, 1.25, "t", False), (CLIP4, 3.0, True, 1.00, "c", False)),
    # R6 low shelf (crop bottom)
    ((CLIP2, 8.0, False, 1.35, "b", False), (CLIP3, 8.0, False, 1.00, "c", False)),
    # R7 glass cabinet (mirrored, closer)
    ((CLIP2, 2.5, True, 1.20, "c", False), (CLIP4, 1.0, True, 1.10, "c", False)),
    # R8 over the shoulder: right then left
    ((CLIP1, 5.6, False, 1.10, "c", False), (CLIP3, 3.0, True, 1.00, "c", False)),
    # R9 window (crop top, mirrored)
    ((CLIP2, 4.5, True, 1.30, "t", False), (CLIP4, 4.0, False, 1.00, "c", False)),
]
RET_PART = 0.85

def vary(gen, flip, zoom, anchor, rev):
    frames = list(gen) if rev else gen
    if rev:
        frames = frames[::-1]
    for f in frames:
        if flip:
            f = f.transpose(Image.FLIP_LEFT_RIGHT)
        if zoom > 1.001:
            big = f.resize((round(W * zoom), round(H * zoom)), Image.BICUBIC)
            ox = (big.width - W) // 2
            oy = {"c": (big.height - H) // 2, "t": 0, "b": big.height - H}[anchor]
            f = big.crop((ox, oy, ox + W, oy + H))
        yield f

def return_frames(i):
    for (c, ss, fl, z, an, rv) in RET_SPEC[i]:
        yield from vary(clip_frames(c, ss, RET_PART), fl, z, an, rv)

def sparkles_fn():
    ps = Particles([("dot", (255, 226, 140), 34, 10, 26)], 99, up=True)
    def fn(frame, t):
        fr = frame.copy(); ps.draw(fr, t)
        return fr
    return fn

def main():
    segs = []   # (name, path, dur, transition_in)
    def seg(name, frames, dur, fn=None):
        p = f"{WORK}/{name}.mp4"
        if not os.path.exists(p):
            encode(frames, p, fn)
        segs.append((name, p, dur))
        print("built", name, flush=True)

    seg("logo_in", logo_frames(1.7, cta=False), 1.7)
    seg("S1", clip_frames(CLIP1, 0.0, 2.5), 2.5)
    seg("S2", clip_frames(CLIP2, 3.2, 2.0), 2.0)
    seg("S3", clip_frames(CLIP3, 3.5, 2.5), 2.5)
    seg("S4", clip_frames(CLIP4, 5.2, 2.0), 2.0)
    for idx, brand, name, notes in DREAMS:
        ov = Overlay(idx, brand, name, notes)
        if idx == "01":
            src = clip_frames(CLIP5, 3.0, DREAM_SEC)
        else:
            src = dream_frames(idx, DREAM_SEC)
        if idx != "01":
            seg(f"R{int(idx)}", return_frames(int(idx) - 2), RET_PART * 2)
        seg(f"D{int(idx)}", src, DREAM_SEC, ov.apply)
    seg("S13", clip_frames(CLIP1, 7.5, 2.5), 2.5, sparkles_fn())
    seg("end", logo_frames(4.4, cta=True), 4.4)

    trans = {"S2": ("fade", .15), "S3": ("fade", .15), "S4": ("fade", .15), "S1": ("fade", .3),
             "D1": ("fadewhite", .55), "S13": ("fadewhite", .55), "end": ("fade", .45)}
    inputs = [p for _, p, _ in segs]
    fc = [f"[{i}:v]format=yuv420p,setsar=1[v{i}]" for i in range(len(inputs))]
    vprev, acc = "v0", segs[0][2]
    d1_start = None
    for i in range(1, len(segs)):
        name, _, dur = segs[i]
        tr, ov_ = trans.get(name, ("fadewhite", .25 if (name[0] == "R" or name[0] == "D") else .35))
        off = acc - ov_
        if name == "D1": d1_start = off
        fc.append(f"[{vprev}][v{i}]xfade=transition={tr}:duration={ov_}:offset={off:.3f}[x{i}]")
        vprev, acc = f"x{i}", off + dur
    total = acc
    print("total", total, "D1 at", d1_start)
    music = f"{WORK}/music.wav"
    make_music(music, total + 0.5, d1_start)
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for p in inputs: cmd += ["-i", p]
    cmd += ["-i", music, "-filter_complex", ";".join(fc) + f";[{len(inputs)}:a]aecho=0.8:0.55:90|170:0.22|0.12,loudnorm=I=-15:TP=-1.5:LRA=9,atrim=0:{total:.2f}[a]",
            "-map", f"[{vprev}]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            f"{OUT}/Nawara_Dream_Ad_v2.mp4"]
    subprocess.run(cmd, check=True)

main()
