"""Nawara 'Dream' ad as pure motion graphics (no live-action).
Re-uses helpers (themes, particles, backgrounds, logo, music) from build_ad_v2.py."""
import math, os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_src = open("/tmp/claude-0/s/426492720693/scratchpad/build_ad_v2.py").read()
_src = _src.rsplit("\nmain()", 1)[0]
exec(compile(_src, "build_ad_v2", "exec"))          # defines W,H,FPS,THEMES,Particles,make_bg,logo_frames,make_music,...

WORK = "/tmp/claude-0/s/426492720693/scratchpad/work_mg"
os.makedirs(WORK, exist_ok=True)

THEMES["01"] = dict(top=(255, 222, 140), bot=(236, 150, 56), glow=(255, 244, 200, 0.8), gpos=(0.5, 0.35),
                    hills=[(0.82, 60, (150, 110, 40)), (0.92, 40, (110, 80, 30))],
                    parts=[("fruit", (250, 170, 40), 9, 50, 80), ("petal", (255, 255, 255), 24, 26, 48),
                           ("smoke", (255, 248, 230), 8, 160, 260), ("dot", (255, 235, 150), 26, 8, 20)])

def back_out(t, c1=1.70158):
    t = max(0.0, min(1.0, t)) - 1
    return 1 + (c1 + 1) * t ** 3 + c1 * t ** 2

# ------------------------------------------------------------------ note icons
def _poly_leaf(d, cx, cy, ang, length, width, fill):
    pts = []
    for k in range(0, 21):
        u = k / 20
        r = math.sin(u * math.pi) * width
        pts.append((u * length, -r))
    for k in range(20, -1, -1):
        u = k / 20
        r = math.sin(u * math.pi) * width
        pts.append((u * length, r))
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], fill=fill)

def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)

def make_icon(kind, color, size=190):
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    green = (96, 150, 70)
    if kind in ("fruit", "peach", "plum", "mango", "pear", "lemon", "strawberry"):
        if kind == "mango":
            d.ellipse((c - 0.36 * S, c - 0.26 * S, c + 0.36 * S, c + 0.30 * S), fill=_shade(color, 0.85))
            d.ellipse((c - 0.34 * S, c - 0.28 * S, c + 0.30 * S, c + 0.26 * S), fill=color)
            d.ellipse((c - 0.30 * S, c - 0.22 * S, c - 0.05 * S, c - 0.05 * S), fill=_shade((255, 255, 255), 1) + (90,))
            _poly_leaf(d, c + 0.05 * S, c - 0.27 * S, -0.7, 0.30 * S, 0.06 * S, green)
        elif kind == "lemon":
            d.ellipse((c - 0.38 * S, c - 0.26 * S, c + 0.38 * S, c + 0.26 * S), fill=_shade(color, 0.85))
            d.ellipse((c - 0.36 * S, c - 0.27 * S, c + 0.34 * S, c + 0.24 * S), fill=color)
            d.polygon([(c + 0.38 * S, c), (c + 0.30 * S, c - 0.08 * S), (c + 0.30 * S, c + 0.08 * S)], fill=color)
            d.ellipse((c - 0.28 * S, c - 0.20 * S, c - 0.06 * S, c - 0.08 * S), fill=(255, 255, 255, 110))
            _poly_leaf(d, c - 0.05 * S, c - 0.26 * S, -0.9, 0.22 * S, 0.05 * S, green)
        elif kind == "pear":
            d.ellipse((c - 0.30 * S, c - 0.02 * S, c + 0.30 * S, c + 0.40 * S), fill=color)
            d.ellipse((c - 0.19 * S, c - 0.34 * S, c + 0.19 * S, c + 0.16 * S), fill=color)
            d.ellipse((c - 0.22 * S, c + 0.06 * S, c - 0.06 * S, c + 0.22 * S), fill=(255, 255, 255, 100))
            d.line((c, c - 0.34 * S, c + 0.04 * S, c - 0.44 * S), fill=(110, 80, 40), width=int(S * 0.025))
            _poly_leaf(d, c + 0.03 * S, c - 0.40 * S, -0.3, 0.22 * S, 0.05 * S, green)
        elif kind == "strawberry":
            d.polygon([(c - 0.34 * S, c - 0.18 * S), (c + 0.34 * S, c - 0.18 * S), (c, c + 0.42 * S)], fill=color)
            d.ellipse((c - 0.34 * S, c - 0.34 * S, c + 0.34 * S, c + 0.10 * S), fill=color)
            for (x, y) in [(-0.16, -0.10), (0.08, -0.14), (0.18, 0.0), (-0.06, 0.05), (0.04, 0.2), (-0.18, 0.06), (0.0, -0.22)]:
                d.ellipse((c + x * S - 0.018 * S, c + y * S - 0.026 * S, c + x * S + 0.018 * S, c + y * S + 0.026 * S), fill=(255, 226, 120))
            for a in range(5):
                _poly_leaf(d, c, c - 0.30 * S, -1.57 + (a - 2) * 0.55, 0.2 * S, 0.045 * S, green)
        else:
            r = 0.34 * S
            d.ellipse((c - r, c - r + 0.03 * S, c + r, c + r + 0.03 * S), fill=_shade(color, 0.82))
            d.ellipse((c - r, c - r, c + r - 0.02 * S, c + r - 0.04 * S), fill=color)
            if kind == "peach":
                d.arc((c - 0.16 * S, c - r, c + 0.16 * S, c + r * 0.9), 100, 260, fill=_shade(color, 0.7), width=int(S * 0.02))
            d.ellipse((c - 0.24 * S, c - 0.26 * S, c - 0.05 * S, c - 0.12 * S), fill=(255, 255, 255, 120))
            _poly_leaf(d, c + 0.02 * S, c - r, -0.6, 0.24 * S, 0.055 * S, green)
    elif kind in ("flower", "jasmine", "tiare", "mimosa", "rose"):
        if kind == "mimosa":
            d.line((c - 0.25 * S, c + 0.38 * S, c + 0.2 * S, c - 0.2 * S), fill=green, width=int(S * 0.025))
            rnd = random.Random(3)
            for _ in range(28):
                x, y = c + rnd.uniform(-0.28, 0.3) * S, c - 0.1 * S + rnd.uniform(-0.22, 0.18) * S
                r = rnd.uniform(0.028, 0.05) * S
                d.ellipse((x - r, y - r, x + r, y + r), fill=color)
        elif kind == "rose":
            for ring, (rad, pr, f) in enumerate([(0.22, 0.17, 0.82), (0.13, 0.13, 0.95), (0.05, 0.09, 1.1)]):
                for a_ in range(6 - ring):
                    ang = a_ * 2 * math.pi / (6 - ring) + ring * 0.6
                    x, y = c + rad * S * math.cos(ang), c + rad * S * math.sin(ang)
                    d.ellipse((x - pr * S, y - pr * S, x + pr * S, y + pr * S), fill=_shade(color, f), outline=_shade(color, 0.65), width=int(S * 0.008))
            d.ellipse((c - 0.05 * S, c - 0.05 * S, c + 0.05 * S, c + 0.05 * S), fill=_shade(color, 0.7))
        else:
            n = 6 if kind in ("jasmine", "tiare") else 5
            for a in range(n):
                ang = a * 2 * math.pi / n - math.pi / 2
                pl = 0.34 * S if kind != "jasmine" else 0.38 * S
                pw = 0.12 * S if kind != "jasmine" else 0.08 * S
                _poly_leaf(d, c, c, ang, pl, pw, color)
                _poly_leaf(d, c, c, ang, pl * 0.7, pw * 0.5, _shade(color, 0.93))
            d.ellipse((c - 0.06 * S, c - 0.06 * S, c + 0.06 * S, c + 0.06 * S), fill=(255, 196, 70))
    elif kind == "cinnamon":
        for dx, dy, ang in [(-0.06, 0.0, 0.5), (0.08, 0.05, 0.2)]:
            cx, cy = c + dx * S, c + dy * S
            L = 0.42 * S
            ca, sa = math.cos(ang), math.sin(ang)
            pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in [(-L, -0.07 * S), (L, -0.07 * S), (L, 0.07 * S), (-L, 0.07 * S)]]
            d.polygon(pts, fill=color)
            ex, ey = cx + L * ca, cy + L * sa
            d.ellipse((ex - 0.07 * S, ey - 0.07 * S, ex + 0.07 * S, ey + 0.07 * S), fill=_shade(color, 0.6))
            d.ellipse((ex - 0.035 * S, ey - 0.035 * S, ex + 0.035 * S, ey + 0.035 * S), fill=_shade(color, 1.2))
    elif kind == "saffron":
        for k in range(5):
            a = -1.2 + k * 0.3
            pts = []
            for u in np.linspace(0, 1, 16):
                pts.append((c + 0.02 * S * (k - 2) + math.sin(a) * u * 0.5 * S + 0.04 * S * math.sin(u * 5 + k),
                            c + 0.42 * S - math.cos(a) * u * 0.8 * S))
            d.line(pts, fill=(218, 52, 24), width=int(S * 0.028))
            ex, ey = pts[-1]
            d.ellipse((ex - 0.03 * S, ey - 0.03 * S, ex + 0.03 * S, ey + 0.03 * S), fill=(255, 150, 20))
    elif kind == "ginger":
        for (x, y, w, h) in [(-0.05, 0.05, 0.34, 0.16), (0.2, -0.05, 0.2, 0.12), (-0.25, -0.1, 0.18, 0.13), (0.0, 0.18, 0.22, 0.12)]:
            d.ellipse((c + (x - w) * S, c + (y - h) * S, c + (x + w) * S, c + (y + h) * S), fill=color)
        for y in (0.0, 0.1):
            d.arc((c - 0.2 * S, c + y * S - 0.05 * S, c + 0.1 * S, c + y * S + 0.08 * S), 190, 340, fill=_shade(color, 0.7), width=int(S * 0.012))
    elif kind == "smoke":
        for k, off in enumerate((-0.16, 0.0, 0.16)):
            pts = [(c + off * S + 0.07 * S * math.sin(u * 7 + k * 1.5) * (0.3 + u), c + 0.42 * S - u * 0.84 * S) for u in np.linspace(0, 1, 40)]
            for i in range(len(pts) - 1):
                w = int(S * (0.045 - 0.03 * i / 40))
                d.line((pts[i], pts[i + 1]), fill=color + (230 - k * 30,), width=max(2, w))
    elif kind == "tea":
        _poly_leaf(d, c - 0.32 * S, c + 0.1 * S, -0.55, 0.62 * S, 0.14 * S, color)
        _poly_leaf(d, c - 0.30 * S, c - 0.1 * S, 0.45, 0.58 * S, 0.12 * S, _shade(color, 1.25))
        d.line((c - 0.32 * S, c + 0.1 * S, c + 0.24 * S, c - 0.2 * S), fill=_shade(color, 0.6), width=int(S * 0.012))
    elif kind == "gem":
        pts = [(c + 0.36 * S * math.cos(a * math.pi / 3 + 0.5), c + 0.36 * S * math.sin(a * math.pi / 3 + 0.5)) for a in range(6)]
        d.polygon(pts, fill=color)
        inner = [(c + 0.18 * S * math.cos(a * math.pi / 3 + 0.5), c + 0.18 * S * math.sin(a * math.pi / 3 + 0.5)) for a in range(6)]
        d.polygon(inner, fill=_shade(color, 1.18))
        for p, q in zip(pts, inner):
            d.line((p, q), fill=_shade(color, 0.7), width=int(S * 0.012))
        d.polygon([inner[3], inner[4], inner[5]], fill=_shade(color, 0.85))
        d.polygon([inner[0], inner[1], inner[2]], fill=_shade(color, 1.3))
    elif kind == "drop":
        r = 0.27 * S
        cy = c + 0.1 * S
        d.ellipse((c - r, cy - r, c + r, cy + r), fill=color)
        d.polygon([(c - r * 0.95, cy - r * 0.35), (c + r * 0.95, cy - r * 0.35), (c, c - 0.42 * S)], fill=color)
        d.ellipse((c - 0.16 * S, cy - 0.12 * S, c - 0.04 * S, cy + 0.06 * S), fill=(255, 255, 255, 140))
    elif kind == "vanilla":
        pts = [(c - 0.34 * S + 0.68 * S * u, c + 0.34 * S - 0.68 * S * u + 0.07 * S * math.sin(2 * math.pi * u)) for u in np.linspace(0, 1, 40)]
        for i in range(len(pts) - 1):
            w = int(S * (0.075 - 0.03 * abs(i / 39 - 0.5)))
            d.line((pts[i], pts[i + 1]), fill=color, width=w)
        d.line((pts[3], pts[36]), fill=_shade(color, 1.6), width=int(S * 0.012))
        fx, fy = c + 0.16 * S, c + 0.2 * S
        for a_ in range(5):
            _poly_leaf(d, fx, fy, a_ * 1.2566, 0.17 * S, 0.06 * S, (255, 248, 226))
        d.ellipse((fx - 0.03 * S, fy - 0.03 * S, fx + 0.03 * S, fy + 0.03 * S), fill=(235, 190, 80))
    elif kind == "resin":
        for (x, y, r) in [(-0.14, 0.08, 0.2), (0.17, 0.0, 0.17), (0.02, -0.18, 0.15), (0.2, 0.2, 0.12)]:
            d.ellipse((c + (x - r) * S, c + (y - r) * S, c + (x + r) * S, c + (y + r) * S), fill=color)
            d.ellipse((c + (x - r * 0.7) * S, c + (y - r * 0.7) * S, c + (x - r * 0.1) * S, c + (y - r * 0.1) * S), fill=(255, 255, 255, 140))
    elif kind == "palm":
        for a in range(-3, 4):
            ang = -1.57 + a * 0.32
            _poly_leaf(d, c, c + 0.36 * S, ang, 0.62 * S, 0.07 * S, color if a % 2 == 0 else _shade(color, 1.18))
        d.line((c, c + 0.36 * S, c, c + 0.46 * S), fill=(120, 84, 40), width=int(S * 0.03))
    return im.resize((size, size), Image.LANCZOS)

NOTE_ICON = {
    "مانجا": ("mango", (255, 178, 36)), "ياسمين": ("jasmine", (255, 255, 255)), "فانيليا": ("vanilla", (92, 54, 30)),
    "زعفران": ("saffron", None), "قرفة": ("cinnamon", (176, 104, 50)), "عنبر": ("gem", (232, 148, 36)),
    "خوخ": ("peach", (255, 156, 108)), "زهر البرتقال": ("flower", (255, 246, 236)), "ورد": ("rose", (232, 84, 130)),
    "شاي أسود": ("tea", (66, 112, 60)), "ميموزا": ("mimosa", (255, 208, 30)), "بخور": ("smoke", (156, 134, 112)),
    "ليمون": ("lemon", (255, 220, 40)), "زنجبيل": ("ginger", (214, 168, 100)), "نيرولي": ("flower", (255, 250, 238)),
    "زهرة التياري": ("tiare", (255, 255, 252)), "عنبر أبيض": ("gem", (214, 222, 236)), "فراولة": ("strawberry", (226, 42, 62)),
    "كراميل": ("drop", (206, 128, 36)), "كمثرى": ("pear", (186, 204, 70)), "لبان": ("resin", (240, 214, 150)),
    "ماء ورد": ("drop", (244, 150, 180)), "برقوق": ("plum", (110, 40, 110)), "زهر النخيل": ("palm", (112, 156, 70)),
}
_icon_cache = {}
def icon_for(note):
    if note not in _icon_cache:
        k, col = NOTE_ICON[note]
        _icon_cache[note] = make_icon(k, col or (0, 0, 0))
    return _icon_cache[note]

# ------------------------------------------------------------------ shared scene pieces
CARD_CX, CARD_CY = 540, 640
BIG_W, BIG_H = 560, 610

def big_card(idx):
    global CARD_W, CARD_H
    CARD_W, CARD_H = BIG_W, BIG_H
    return make_card(glob.glob(f"{IMGS}/{idx} *.jpg")[0])      # (layer, pad)

def rays_image(size=1900, n=14, alpha=46):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    for k in range(n):
        a0 = k * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(c, c), (c + c * math.cos(a0), c + c * math.sin(a0)), (c + c * math.cos(a1), c + c * math.sin(a1))],
                  fill=(255, 255, 255, alpha))
    mask = Image.new("L", (size, size), 0)
    for r in range(int(c), 0, -4):
        ImageDraw.Draw(mask).ellipse((c - r, c - r, c + r, c + r), fill=int(255 * (1 - r / c) ** 0.8))
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(mask)).astype("uint8")))
    return im

RAYS = rays_image()

def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

class Scene:
    def __init__(self, idx, brand, name, notes):
        self.idx = idx
        th = THEMES[idx]
        self.bg = make_bg(th, int(idx))
        self.ps = Particles(th["parts"], int(idx) * 7)
        self.card, self.pad = big_card(idx)
        mid = tuple(int(th["top"][i] * 0.25 + th["bot"][i] * 0.75) for i in range(3))
        self.dark_bg = lum(mid) < 150
        tcol = (255, 255, 255) if self.dark_bg else (70, 52, 34)
        t = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(t)
        spaced(d, (W / 2, 0), brand.upper(), ImageFont.truetype(SANS, 30), tcol, 9)
        f, lines = wrap_name(d, name, 940, 72)
        y = 54
        for ln in lines:
            d.text((W / 2, y), ln, font=f, fill=tcol, anchor="mt")
            y += f.size + 6
        self.title = t if self.dark_bg else t
        if self.dark_bg:
            self.title = shadowed(t, 0.5, 6)
        # note pills
        self.notes = []
        fa = ImageFont.truetype(AR, 50)
        for n in notes:
            P = Image.new("RGBA", (300, 340), (0, 0, 0, 0))
            m = Image.new("L", (600, 680), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, 599, 679), 90, fill=255)
            m = m.resize((300, 340), Image.LANCZOS)
            card = Image.new("RGBA", (300, 340), (255, 255, 255, 232))
            P.paste(card, (0, 0), m)
            ic = icon_for(n)
            P.alpha_composite(ic, (55, 34))
            dd = ImageDraw.Draw(P)
            dd.text((150, 258), n, font=fa, fill=(84, 66, 44), anchor="mt", direction="rtl", language="ar")
            self.notes.append(P)
        sh = Image.new("RGBA", (360, 400), (0, 0, 0, 0))
        self.name_h = y

    def render(self, t, first=False, flash_in=0.0):
        th = THEMES[self.idx]
        ox = int(70 + 55 * math.sin(t * 0.5)); oy = int(70 + 30 * t / 3.6)
        fr = self.bg.crop((ox, oy, ox + W, oy + H))
        self.ps.draw(fr, t)
        f = fr.convert("RGBA")
        # sunburst + rings behind the card
        rr = RAYS.rotate(t * 12, resample=Image.BILINEAR)
        f.alpha_composite(rr, (CARD_CX - rr.width // 2, CARD_CY - rr.height // 2))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            r = 300 + ph * 520
            od.ellipse((CARD_CX - r, CARD_CY - r, CARD_CX + r, CARD_CY + r), outline=(255, 255, 255, int(120 * (1 - ph))), width=4)
        f.alpha_composite(ov)
        # card
        sc = 1.0
        if first:
            sc = 0.55 + 0.45 * back_out(t / 0.6)
        bob = 10 * math.sin(t * 2.2)
        cardim = self.card
        if abs(sc - 1) > 0.002:
            cardim = cardim.resize((int(cardim.width * sc), int(cardim.height * sc)), Image.LANCZOS)
        px, py = CARD_CX - cardim.width // 2, int(CARD_CY + bob) - cardim.height // 2
        f.alpha_composite(with_alpha(cardim, ease(t / 0.3) if first else 1.0), (px, py))
        # title
        a = ease((t - 0.1) / 0.45)
        if a > 0:
            f.alpha_composite(with_alpha(self.title, a), (0, 1010 + int((1 - a) * 30)))
        # notes
        ny = 1250
        for i, P in enumerate(self.notes):
            ts = 0.7 + i * 0.55
            p = (t - ts) / 0.5
            if p <= 0:
                continue
            s = max(0.05, back_out(p))
            Pn = P if abs(s - 1) < 0.01 else P.resize((max(2, int(P.width * s)), max(2, int(P.height * s))), Image.LANCZOS)
            cx = 60 + 150 + i * 330
            f.alpha_composite(with_alpha(Pn, min(1, p * 3)), (cx - Pn.width // 2, ny + 170 - Pn.height // 2))
            if 0 < p < 1.2:                                     # sparkle burst
                bd = ImageDraw.Draw(f)
                for k in range(10):
                    ang = k * math.pi / 5
                    rr_ = 60 + 190 * ease(p / 1.2)
                    al = int(255 * (1 - p / 1.2))
                    x, y = cx + rr_ * math.cos(ang), ny + 170 + rr_ * math.sin(ang)
                    s_ = 7 * (1 - p / 1.2) + 2
                    bd.ellipse((x - s_, y - s_, x + s_, y + s_), fill=(255, 236, 170, al))
        out = f.convert("RGB")
        if flash_in > 0:
            out = Image.blend(out, Image.new("RGB", (W, H), (255, 252, 240)), flash_in)
        return out

# ------------------------------------------------------------------ shelf return scene
def shelf_tile():
    tw, th_ = 1080, 440
    im = Image.new("RGB", (tw, th_), CREAM)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 392, tw, 410), fill=GOLD + (255,))
    d.rectangle((0, 410, tw, 440), fill=(222, 214, 192))
    rnd = random.Random(8)
    x = 40
    shapes = ["flask", "cyl", "round", "tall", "box"]
    while x < tw - 160:
        w = rnd.randint(90, 150); h = rnd.randint(150, 270)
        sh = rnd.choice(shapes)
        col = rnd.choice([(214, 178, 108), (196, 160, 98), (160, 148, 108), (226, 200, 150), (180, 160, 120)])
        y0 = 392 - h
        if sh == "round":
            d.ellipse((x, 392 - w, x + w, 392), fill=col + (210,), outline=_shade(col, 0.8) + (255,), width=3)
            d.rectangle((x + w * 0.38, 392 - w - 28, x + w * 0.62, 392 - w + 4), fill=_shade(col, 0.7) + (255,))
        else:
            d.rounded_rectangle((x, y0, x + w, 392), 16 if sh != "tall" else 30, fill=col + (205,), outline=_shade(col, 0.8) + (255,), width=3)
            d.rounded_rectangle((x + w * 0.3, y0 - 34, x + w * 0.7, y0 + 4), 8, fill=_shade(col, 0.7) + (255,))
            d.rectangle((x + w * 0.2, y0 + h * 0.3, x + w * 0.8, y0 + h * 0.6), fill=(255, 255, 255, 120))
        x += w + rnd.randint(30, 70)
    return im

TILE = shelf_tile()
SHELF = Image.new("RGB", (3 * 1080, 6 * 440))
for ix in range(3):
    for iy in range(6):
        SHELF.paste(TILE, (ix * 1080, iy * 440))

# (type, start xyz, end xyz, card start offset dx, dy, scale)
RETURNS = [
    dict(kind="right", p0=(0, 200, 1.0), p1=(950, 200, 1.0), c0=(1000, 0, 0.7)),
    dict(kind="left", p0=(950, 200, 1.0), p1=(0, 200, 1.0), c0=(-1000, 0, 0.7)),
    dict(kind="front", p0=(540, 200, 1.0), p1=(540, 200, 1.7), c0=(0, 0, 0.18)),
    dict(kind="back", p0=(540, 200, 1.7), p1=(540, 200, 1.0), c0=(0, -120, 0.12)),
    dict(kind="up", p0=(500, 700, 1.0), p1=(500, 40, 1.0), c0=(0, -1100, 0.7)),
    dict(kind="down", p0=(500, 40, 1.0), p1=(500, 700, 1.0), c0=(0, 1500, 0.7)),
    dict(kind="cabinet", p0=(100, 80, 1.15), p1=(700, 560, 1.15), c0=(-700, 700, 0.5)),
    dict(kind="choose", p0=(0, 200, 1.0), p1=(800, 200, 1.0), p2=(300, 200, 1.0), c0=(0, 1300, 0.6)),
    dict(kind="window", p0=(500, 200, 1.0), p1=(500, 200, 1.4), c0=(0, 0, 0.3)),
]

def shelf_view(x, y, z):
    cw, ch = W / z, H / z
    x = max(0, min(x, SHELF.width - cw - 1)); y = max(0, min(y, SHELF.height - ch - 1))
    return SHELF.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, H), Image.BILINEAR)

def return_frames_mg(i, next_scene, dur=1.2):
    spec = RETURNS[i]
    card = next_scene.card
    n = round(dur * FPS)
    rnd = random.Random(i)
    for k in range(n):
        t = k / (n - 1)
        pan = ease(t / 0.8)
        if spec["kind"] == "choose":
            if pan < 0.5:
                a, b, u = spec["p0"], spec["p1"], ease(pan / 0.5)
            else:
                a, b, u = spec["p1"], spec["p2"], ease((pan - 0.5) / 0.5)
        else:
            a, b, u = spec["p0"], spec["p1"], pan
        x, y, z = (a[j] + (b[j] - a[j]) * u for j in range(3))
        fr = shelf_view(x, y, z).convert("RGBA")
        if spec["kind"] == "window":                                # sunlight from the window
            lg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            r = int(250 + 900 * t)
            ImageDraw.Draw(lg).ellipse((120 - r, 200 - r, 120 + r, 200 + r), fill=(255, 236, 170, int(150 * ease(t))))
            fr.alpha_composite(lg.filter(ImageFilter.GaussianBlur(60)))
        # next perfume card flies in (arrives at the exact spot where the next scene starts it)
        e = ease((t - 0.15) / 0.65)
        dx, dy, s0 = spec["c0"]
        cx = CARD_CX + dx * (1 - e)
        cy = CARD_CY + dy * (1 - e)
        s = s0 + (1 - s0) * e
        cim = card.resize((max(2, int(card.width * s)), max(2, int(card.height * s))), Image.LANCZOS)
        fr.alpha_composite(cim, (int(cx - cim.width / 2), int(cy - cim.height / 2)))
        # spray burst when the card lands
        if t > 0.7:
            sp = (t - 0.7) / 0.3
            bd = ImageDraw.Draw(fr)
            for q in range(24):
                ang = q * 2 * math.pi / 24 + 0.2
                rr_ = 140 + 520 * ease(sp)
                al = int(240 * (1 - sp))
                xx, yy = CARD_CX + rr_ * math.cos(ang), CARD_CY - 200 + rr_ * math.sin(ang)
                s_ = 9 * (1 - sp) + 2
                bd.ellipse((xx - s_, yy - s_, xx + s_, yy + s_), fill=(255, 226, 150, al))
        out = fr.convert("RGB")
        fl = ease((t - 0.82) / 0.18)                                # fade to white mist
        if fl > 0:
            out = Image.blend(out, Image.new("RGB", (W, H), (255, 252, 240)), fl)
        yield out

# ------------------------------------------------------------------ hook scene
def hook_frames(dur=3.0):
    n = round(dur * FPS)
    f1 = ImageFont.truetype(AR, 190)
    f2 = ImageFont.truetype(AR, 62)
    for k in range(n):
        t = k / (n - 1)
        fr = shelf_view(300 + 200 * t, 100, 1.0).convert("RGBA")
        veil = Image.new("RGBA", (W, H), CREAM + (222,))
        fr.alpha_composite(veil)
        txt = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
        d = ImageDraw.Draw(txt)
        d.text((W / 2, 80), "حلم العطر", font=f1, fill=INK + (255,), anchor="mt", direction="rtl", language="ar")
        a = ease(t / 0.25)
        s = 0.8 + 0.2 * back_out(t / 0.35)
        txt = txt.resize((int(W * s), int(700 * s)), Image.LANCZOS)
        fr.alpha_composite(with_alpha(txt, a), (W // 2 - txt.width // 2, 640 - int((s - 1) * 200)))
        d2 = ImageDraw.Draw(fr)
        lw = int(300 * ease((t - 0.25) / 0.3))
        d2.line((W / 2 - lw, 1010, W / 2 + lw, 1010), fill=GOLD + (255,), width=5)
        sub = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
        ImageDraw.Draw(sub).text((W / 2, 20), "10 عطور  ·  10 أحلام", font=f2, fill=GOLD + (255,), anchor="mt", direction="rtl", language="ar")
        fr.alpha_composite(with_alpha(sub, ease((t - 0.45) / 0.3)), (0, 1050 + int((1 - ease((t - 0.45) / 0.3)) * 30)))
        yield fr.convert("RGB")

# ------------------------------------------------------------------ assemble
def main():
    xf = 6                                                   # frames of cross-fade between segments
    out_v = f"{WORK}/video.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                          "-preset", "fast", out_v], stdin=subprocess.PIPE)
    state = {"last": None, "n": 0}
    marks = {}
    def push(frame, fade=0):
        if fade and state["last"] is not None:
            frame = Image.blend(state["last"], frame, fade)
        state["last"] = frame
        p.stdin.write(frame.tobytes()); state["n"] += 1
    def segment(gen, name=None, fadein=xf):
        if name: marks[name] = state["n"] / FPS
        for k, fr in enumerate(gen):
            push(fr, (k + 1) / (fadein + 1) if k < fadein else 0)

    segment(logo_frames(1.7, cta=False), "logo", fadein=0)
    segment(hook_frames(3.0), "hook")
    scenes = [Scene(idx, b, n, notes) for idx, b, n, notes in DREAMS]
    for i, sc in enumerate(scenes):
        if i > 0:
            segment(return_frames_mg(i - 1, sc), f"R{i}", fadein=0)
        n = round(3.6 * FPS)
        def gen(sc=sc, first=(i == 0)):
            for k in range(n):
                t = k / FPS
                yield sc.render(t, first=first, flash_in=(1 - ease(t / 0.25)) if (not first) else 0.0)
        segment(gen(), f"D{i+1}", fadein=(xf if i == 0 else 0))
        print("scene", i + 1, flush=True)
    segment(logo_frames(4.4, cta=True), "end", fadein=10)
    p.stdin.close(); p.wait()
    total = state["n"] / FPS
    print("total", total, marks["D1"])
    music = f"{WORK}/music.wav"
    make_music(music, total + 0.5, marks["D1"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out_v, "-i", music, "-filter_complex",
                    f"[1:a]aecho=0.8:0.55:90|170:0.22|0.12,loudnorm=I=-15:TP=-1.5:LRA=9,alimiter=limit=0.89,atrim=0:{total:.2f}[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", f"{OUT}/Nawara_MotionGraphics_Ad.mp4"], check=True)

main()
