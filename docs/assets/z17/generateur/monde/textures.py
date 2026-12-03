"""Procedural PBR textures + signage for the Z-17 main hall."""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
DJB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def font(path, size): return ImageFont.truetype(path, size)

def pnoise(n, beta=2.0, seed=0, m=None):
    """periodic (tileable) 1/f noise in [0,1]"""
    rng = np.random.default_rng(seed); m = m or n
    w = rng.standard_normal((n, m))
    fy = np.fft.fftfreq(n)[:, None]; fx = np.fft.fftfreq(m)[None, :]
    f = np.sqrt(fx ** 2 + fy ** 2); f[0, 0] = 1
    F = np.fft.fft2(w) / f ** (beta / 2); F[0, 0] = 0
    r = np.real(np.fft.ifft2(F)); r = (r - r.min()) / (r.max() - r.min())
    return r

def to_img(a):
    return Image.fromarray(np.clip(a * 255 if a.max() <= 1.001 else a, 0, 255).astype(np.uint8))

def normal_from_height(h, strength=4.0):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return to_img(n * .5 + .5)

def mr_img(rough, metal):
    z = np.zeros_like(rough)
    return to_img(np.dstack([z, np.clip(rough, 0, 1), np.clip(metal, 0, 1)]))

def lerp(a, b, t): return a + (b - a) * t[..., None]
def col(*c): return np.array(c, float) / 255

def streaks(n, spots, length, seed):
    k = np.zeros((2 * length + 1, 1)); k[:length + 1] = np.linspace(0.2, 1, length + 1)[:, None]
    s = cv2.filter2D(spots.astype(np.float32), -1, k, borderType=cv2.BORDER_WRAP)
    s *= 0.6 + 0.8 * pnoise(n, 1.0, seed)
    return np.clip(s, 0, 1)

# ------------------------------------------------------------------ materials
def wall_plates(n=1024, seed=1):
    """4m x 4m tile of riveted steel/concrete plates, grime, rust drips"""
    rng = np.random.default_rng(seed)
    low = pnoise(n, 3.0, seed); mid = pnoise(n, 2.0, seed + 1); fine = pnoise(n, 1.0, seed + 2)
    h = 0.5 + 0.08 * mid + 0.04 * fine
    base = lerp(col(98, 96, 92) * np.ones((n, n, 3)), col(78, 70, 62), low)
    cols = [0, 512]; rows = [0, 341, 683]
    tint = np.ones((n, n))
    for i, x in enumerate(cols):
        for j, y in enumerate(rows):
            x1 = cols[i + 1] if i + 1 < len(cols) else n; y1 = rows[j + 1] if j + 1 < len(rows) else n
            tint[y:y1, x:x1] = 0.85 + 0.25 * rng.random()
    base *= tint[..., None]
    seam = np.zeros((n, n), np.float32); riv = np.zeros((n, n), np.float32)
    for x in cols: seam[:, max(x - 2, 0):x + 3] = 1; seam[:, (x - 2) % n] = 1
    for y in rows: seam[max(y - 2, 0):y + 3, :] = 1
    for x in cols:
        for y in range(10, n, 42):
            for dx in (-12, 12): cv2.circle(riv, ((x + dx) % n, y), 5, 1, -1)
    for y in rows:
        for x in range(10, n, 42):
            for dy in (-12, 12): cv2.circle(riv, (x, (y + dy) % n), 5, 1, -1)
    riv = cv2.GaussianBlur(riv, (5, 5), 1.2)
    h = h - 0.35 * seam + 0.25 * riv
    # rust drips from rivets / random spots
    spots = ((riv > 0.6) & (rng.random((n, n)) > 0.985)).astype(np.float32)
    spots += (pnoise(n, 1.2, seed + 5) > 0.82) * (rng.random((n, n)) > 0.97)
    rust = streaks(n, spots, 140, seed + 6)
    rust = np.clip(rust * 2.0 + (pnoise(n, 2.2, seed + 7) > 0.78) * 0.6 * pnoise(n, 1, seed + 8), 0, 1)
    grime = np.clip((pnoise(n, 2.4, seed + 9) - 0.45) * 2.5, 0, 1)
    # vertical grime gradient per plate row bottom
    yy = np.linspace(0, 1, n)[:, None] * np.ones((1, n))
    drip = streaks(n, (rng.random((n, n)) > 0.99985).astype(np.float32), 220, seed + 10)
    c = base * (1 - 0.45 * grime[..., None]) * (0.85 + 0.3 * fine[..., None])
    c = lerp(c, col(105, 52, 24) * (0.6 + 0.6 * fine[..., None]), np.clip(rust, 0, 0.85))
    c *= (1 - 0.5 * np.clip(drip * 1.5, 0, 1))[..., None]
    c *= (1 - 0.6 * seam)[..., None]
    c = lerp(c, c * 1.25, riv * 0.6)
    rough = 0.72 + 0.15 * fine - 0.25 * riv * 0 + 0.1 * rust
    metal = 0.35 * (1 - rust) * (1 - grime * 0.5)
    return to_img(c), mr_img(rough, metal), normal_from_height(h, 6)

def floor_concrete(n=1024, seed=11):
    rng = np.random.default_rng(seed)
    low = pnoise(n, 3.2, seed); mid = pnoise(n, 2.0, seed + 1); fine = pnoise(n, 0.8, seed + 2)
    c = lerp(col(70, 68, 64) * np.ones((n, n, 3)), col(48, 46, 44), low)
    c *= (0.85 + 0.3 * mid[..., None]) * (0.9 + 0.2 * fine[..., None])
    h = 0.5 + 0.05 * fine
    seam = np.zeros((n, n), np.float32)
    for x in (0, 512): seam[:, (x - 2) % n] = 1; seam[:, x:x + 3] = 1; seam[(x - 2) % n, :] = 1; seam[x:x + 3, :] = 1
    # cracks
    cr = np.zeros((n, n), np.float32)
    for _ in range(9):
        p = rng.random(2) * n; a = rng.random() * 6.28
        for _ in range(int(rng.integers(40, 160))):
            a += rng.normal(0, 0.35); q = p + 4 * np.array([math.cos(a), math.sin(a)])
            cv2.line(cr, tuple(int(v) % n for v in p), tuple(int(v) % n for v in q), 1, 1); p = q
    stains = np.clip((pnoise(n, 2.6, seed + 4) - 0.6) * 2, 0, 1) * .6
    oil = np.clip((pnoise(n, 2.8, seed + 12) - 0.7) * 4, 0, 1)
    c *= (1 - 0.35 * stains - 0.4 * oil)[..., None]
    c *= (1 - 0.6 * seam - 0.5 * cr)[..., None]
    rust = np.clip((pnoise(n, 2.0, seed + 13) - 0.75) * 3, 0, 1) * fine
    c = lerp(c, col(90, 50, 30), rust * 0.6)
    h = h - 0.3 * seam - 0.3 * cr
    puddle = np.zeros((n, n), np.float32)          # puddles are separate decals now (no tiling repetition)
    c *= (1 - 0.35 * puddle)[..., None]
    rough = (0.62 + 0.18 * fine) * (1 - puddle) + 0.06 * puddle
    rough = np.minimum(rough, 0.75 - 0.35 * oil)
    h = h * (1 - puddle) + 0.52 * puddle
    return to_img(c), mr_img(rough, 0.02 * np.ones_like(rough)), normal_from_height(h, 5)

def painted_metal(n=512, seed=21, paint=(62, 64, 66), under=(40, 36, 32), chip=0.75, rust_amt=0.3, scratch=120):
    rng = np.random.default_rng(seed)
    low = pnoise(n, 2.6, seed); fine = pnoise(n, 1.0, seed + 1)
    c = col(*paint) * (0.82 + 0.3 * low[..., None]) * (0.92 + 0.15 * fine[..., None])
    chips = np.clip((pnoise(n, 1.6, seed + 2) - chip) * 8, 0, 1)
    sc = np.zeros((n, n), np.float32)
    for _ in range(scratch):
        p = rng.random(2) * n; a = rng.random() * 6.28; L = rng.random() * 60 + 10
        q = p + L * np.array([math.cos(a), math.sin(a)])
        cv2.line(sc, tuple(p.astype(int)), tuple(q.astype(int)), float(rng.random() * .7 + .3), 1)
    rust = np.clip((pnoise(n, 2.0, seed + 3) - (1 - rust_amt * 0.5)) * 5, 0, 1) * chips.clip(0.3, 1)
    c = lerp(c, col(*under), chips)
    c = lerp(c, col(160, 160, 155), sc * 0.5)
    c = lerp(c, col(110, 55, 25) * (0.6 + 0.5 * fine[..., None]), rust)
    grime = np.clip((pnoise(n, 2.2, seed + 4) - 0.5) * 2, 0, 1)
    c *= (1 - 0.35 * grime)[..., None]
    rough = 0.5 + 0.2 * fine + 0.3 * rust - 0.15 * sc
    metal = 0.2 + 0.6 * chips + 0.3 * sc - 0.3 * rust
    h = 0.5 - 0.1 * chips + 0.05 * fine + 0.1 * rust * fine
    return to_img(c), mr_img(rough, metal), normal_from_height(h, 3)

def rust_tex(n=512, seed=31):
    a = pnoise(n, 1.8, seed); b = pnoise(n, 0.9, seed + 1); d = pnoise(n, 2.6, seed + 2)
    c = lerp(col(120, 60, 28) * np.ones((n, n, 3)), col(55, 30, 20), a)
    c = lerp(c, col(45, 44, 42), np.clip((d - 0.6) * 3, 0, 1))
    c *= (0.8 + 0.4 * b[..., None])
    return to_img(c), mr_img(0.85 + 0.1 * b, 0.25 * d), normal_from_height(a * 0.6 + b * 0.4, 4)

def grating(n=512, seed=41):
    """0.5 m tile, alpha cutout holes"""
    c, mr, nm = painted_metal(n, seed, paint=(58, 58, 56), chip=0.7)
    a = np.ones((n, n), np.float32)
    p = 32; hw = 11
    yy, xx = np.mgrid[0:n, 0:n]
    holes = ((xx % p) > (p - 2 * hw) // 2) & ((xx % p) < (p + 2 * hw) // 2) & ((yy % (p // 2)) > 3) & ((yy % (p // 2)) < 13)
    a[holes] = 0
    rgba = np.dstack([np.asarray(c), (a * 255).astype(np.uint8)])
    h = np.where(holes, 0.0, 0.6).astype(np.float32)
    return Image.fromarray(rgba, 'RGBA'), mr, normal_from_height(cv2.GaussianBlur(h, (3, 3), 1), 3)

def hazard(n=512, seed=51, period=128):
    yy, xx = np.mgrid[0:n, 0:n]
    s = ((xx + yy) // (period // 2)) % 2
    c = np.where(s[..., None] == 0, col(214, 170, 30), col(22, 22, 20))
    wear = np.clip((pnoise(n, 1.5, seed) - 0.7) * 6, 0, 1)
    c = lerp(c, col(70, 65, 60), wear)
    grime = pnoise(n, 2.4, seed + 1)
    c *= (0.65 + 0.4 * grime[..., None])
    rough = 0.6 + 0.3 * wear
    return to_img(c), mr_img(rough, 0.2 * wear)

def cloth(n=256, seed=61, base=(150, 145, 130), blood=0.0):
    a = pnoise(n, 1.2, seed); b = pnoise(n, 2.5, seed + 1)
    yy, xx = np.mgrid[0:n, 0:n]
    weave = 0.04 * np.sin(xx * 1.6) * np.sin(yy * 1.6)
    c = col(*base) * (0.8 + 0.25 * a[..., None] + weave[..., None]) * (0.75 + 0.3 * b[..., None])
    if blood:
        bl = np.clip((pnoise(n, 2.6, seed + 2) - (1 - blood)) * 6, 0, 1)
        c = lerp(c, col(90, 10, 8), bl)
    return to_img(c)

def leather(n=256, seed=71):
    a = pnoise(n, 0.7, seed); b = pnoise(n, 2.2, seed + 1)
    c = col(38, 30, 26) * (0.7 + 0.5 * a[..., None]) * (0.7 + 0.5 * b[..., None])
    return to_img(c), mr_img(0.45 + 0.35 * b, 0 * a), normal_from_height(a, 2)

# ------------------------------------------------------------------ symbols / signs
def biohazard_mask(size, ss=3):
    N = size * ss
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N - 0.5
    yy = -yy
    m = np.zeros((N, N), bool)
    angs = [math.pi / 2, math.pi / 2 + 2 * math.pi / 3, math.pi / 2 + 4 * math.pi / 3]
    def circ(cx, cy, r): return (xx - cx) ** 2 + (yy - cy) ** 2 < r ** 2
    for a in angs: m |= circ(0.20 * math.cos(a), 0.20 * math.sin(a), 0.235)
    for a in angs: m &= ~circ(0.285 * math.cos(a), 0.285 * math.sin(a), 0.165)
    rr = np.sqrt(xx ** 2 + yy ** 2)
    ring = (rr > 0.15) & (rr < 0.19)
    for a in angs: ring &= ~circ(0.285 * math.cos(a), 0.285 * math.sin(a), 0.19)
    m |= ring
    m &= ~(rr < 0.055)
    for a in angs:
        ca, sa = math.cos(a), math.sin(a); t = xx * ca + yy * sa; d = np.abs(-xx * sa + yy * ca)
        m &= ~((d < 0.012) & (t > 0) & (t < 0.13))
    m = m.astype(np.float32)
    return cv2.resize(m, (size, size), interpolation=cv2.INTER_AREA)

def paste_mask(img, mask, xy, color):
    """composite a float mask with solid color onto RGBA/RGB PIL image"""
    layer = Image.new('RGBA', mask.shape[::-1], tuple(color) + (255,))
    layer.putalpha(Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8)))
    img.alpha_composite(layer, xy) if img.mode == 'RGBA' else img.paste(layer, xy, layer)

def fit_font(draw, text, path, max_w, max_h):
    s = int(max_h)
    while s > 8:
        f = font(path, s); b = draw.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= max_w and b[3] - b[1] <= max_h: return f, b
        s -= 2
    f = font(path, 8); return f, draw.textbbox((0, 0), text, font=f)

def grunge(img, seed, amount=0.35, dark=0.3):
    a = np.asarray(img).astype(np.float32) / 255
    n = img.size
    g = cv2.resize(pnoise(256, 2.0, seed), n)
    sp = cv2.resize(pnoise(256, 0.8, seed + 1), n)
    a[..., :3] *= (1 - dark * g[..., None]) * (1 - amount * 0.4 * (sp[..., None] > 0.8))
    return Image.fromarray((a * 255).astype(np.uint8), img.mode)

def zone_sign(num, text, w=1024, h=256, seed=0):
    im = Image.new('RGB', (w, h), (14, 14, 13)); d = ImageDraw.Draw(im)
    Y = (236, 190, 30)
    d.rectangle([6, 6, w - 7, h - 7], outline=Y, width=8)
    x0 = 24
    if num is not None:
        d.rounded_rectangle([28, 40, 28 + 150, h - 40], radius=18, fill=Y)
        f, b = fit_font(d, str(num), ANTON, 120, h - 110)
        d.text((28 + 75 - (b[2] + b[0]) / 2, h / 2 - (b[3] + b[1]) / 2), str(num), font=f, fill=(15, 15, 15))
        x0 = 200
    lines = text.split('\n')
    lh = (h - 60) / len(lines)
    for i, ln in enumerate(lines):
        f, b = fit_font(d, ln, ANTON, w - x0 - 40, lh * (0.82 if len(lines) == 1 else 0.9))
        d.text((x0 - b[0], 30 + i * lh + (lh - (b[3] - b[1])) / 2 - b[1]), ln, font=f, fill=Y)
    return grunge(im, seed + 300, 0.3, 0.25)

def exit_sign(w=512, h=192):
    im = Image.new('RGB', (w, h), (40, 4, 4)); d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w - 5, h - 5], outline=(255, 40, 30), width=6)
    f, b = fit_font(d, 'EXIT', ANTON, w - 80, h - 50)
    d.text((w / 2 - (b[2] + b[0]) / 2, h / 2 - (b[3] + b[1]) / 2), 'EXIT', font=f, fill=(255, 60, 45))
    return im

def stencil_wall(w=2048, h=1024, seed=5):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bio = biohazard_mask(700)
    paste_mask(im, bio, (40, 150), (18, 18, 18))
    lines = ['COMPLEXE', 'MILITAIRE', 'DE RECHERCHE', 'Z-17']
    y = 90
    for i, ln in enumerate(lines):
        f = font(ANTON, 190 if i < 3 else 250)
        d.text((800, y), ln, font=f, fill=(18, 18, 18, 255)); y += (205 if i < 3 else 0)
    a = np.asarray(im).astype(np.float32)
    wear = cv2.resize(pnoise(512, 1.4, seed), (w, h)); spl = cv2.resize(pnoise(512, 2.5, seed + 1), (w, h))
    a[..., 3] *= np.clip(0.95 - 0.9 * (wear > 0.72) - 0.3 * spl, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def banner(w=768, h=1024, seed=7):
    im = Image.new('RGB', (w, h), (150, 22, 18)); d = ImageDraw.Draw(im)
    d.rectangle([0, int(h * .78), w, h], fill=(220, 175, 30))
    for i in range(-10, 20):
        x = i * 70; d.polygon([(x, h), (x + 35, h), (x + 35 + 50, h - 50), (x + 50, h - 50)], fill=(20, 20, 20))
    d.rectangle([0, h - 50, w, h - 46], fill=(20, 20, 20))
    for i, ln in enumerate(['QUARANTAINE', 'ZONE ROUGE']):
        f, b = fit_font(d, ln, ANTON, w - 90, 130)
        d.text((w / 2 - (b[2] + b[0]) / 2, 50 + i * 150 - b[1]), ln, font=f, fill=(235, 225, 210))
    paste_mask(im, biohazard_mask(330), (w // 2 - 165, 340), (15, 12, 12))
    f, b = fit_font(d, 'BIOHAZARD', ANTON, w - 120, 110)
    d.text((w / 2 - (b[2] + b[0]) / 2, h * .78 + 25 - b[1]), 'BIOHAZARD', font=f, fill=(20, 18, 16))
    a = np.asarray(im).astype(np.float32) / 255
    xx = np.linspace(0, 1, w)[None, :]
    folds = 0.85 + 0.15 * np.sin(xx * 22 + np.sin(xx * 5) * 2)
    a *= folds[..., None]
    g = cv2.resize(pnoise(256, 2.2, seed), (w, h)); a *= (0.7 + 0.35 * g[..., None])
    bl = cv2.resize(np.clip((pnoise(256, 2.0, seed + 3) - 0.75) * 5, 0, 1), (w, h))
    a = a * (1 - 0.5 * bl[..., None]) + np.array([0.3, 0.02, 0.02]) * 0.5 * bl[..., None]
    return to_img(a)

def floor_decal(n=1024, seed=9, lines=('Z-17', 'HALL PRINCIPAL')):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    paste_mask(im, biohazard_mask(440), (n // 2 - 220, 20), (222, 176, 30))
    f, b = fit_font(d, lines[0], ANTON, n * 0.7, 230)
    d.text((n / 2 - (b[2] + b[0]) / 2, 470 - b[1]), lines[0], font=f, fill=(215, 212, 205, 255))
    f, b = fit_font(d, lines[1], ANTON, n * 0.95, 150)
    d.text((n / 2 - (b[2] + b[0]) / 2, 740 - b[1]), lines[1], font=f, fill=(215, 212, 205, 255))
    a = np.asarray(im).astype(np.float32)
    wear = cv2.resize(pnoise(512, 1.2, seed), (n, n)); g = cv2.resize(pnoise(512, 2.4, seed + 1), (n, n))
    a[..., 3] *= np.clip(0.9 - 1.2 * (wear > 0.66) * wear - 0.35 * g, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def stencil_text(text, w=512, h=256, color=(210, 200, 170), seed=3):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f, b = fit_font(d, text, ANTON, w - 40, h - 40)
    d.text((w / 2 - (b[2] + b[0]) / 2, h / 2 - (b[3] + b[1]) / 2), text, font=f, fill=color + (230,))
    a = np.asarray(im).astype(np.float32)
    wear = cv2.resize(pnoise(256, 1.0, seed), (w, h)); a[..., 3] *= np.clip(1.2 - 1.4 * wear, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def dash_line(w=256, h=32):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 4, w * 0.6, h - 4], fill=(225, 180, 30, 255))
    a = np.asarray(im).astype(np.float32)
    wear = cv2.resize(pnoise(128, 1.0, 4), (w, h)); a[..., 3] *= np.clip(1.1 - 1.3 * wear, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def danger_sign(n=256):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(n / 2, 12), (n - 10, n - 18), (10, n - 18)], fill=(230, 185, 30), outline=(15, 15, 15))
    d.polygon([(n / 2, 34), (n - 34, n - 32), (34, n - 32)], outline=(15, 15, 15), width=8)
    d.polygon([(n / 2 + 8, 80), (n / 2 - 22, 160), (n / 2 + 2, 160), (n / 2 - 10, 215), (n / 2 + 26, 135), (n / 2 + 2, 135)], fill=(15, 15, 15))
    return im

# ------------------------------------------------------------------ screens
def scanlines(a, k=0.18):
    a = a.copy(); a[::3] *= (1 - k); return a

def iso_map(d, ox, oy, s):
    """draw an isometric complex map with PIL"""
    def P(x, y, z): return (ox + (x - y) * s * 0.87, oy + (x + y) * s * 0.5 - z * s)
    rooms = [(0, 0, 4, 3, (95, 100, 105)), (4, 0, 3, 3, (120, 70, 70)), (7, 0, 3, 3, (120, 70, 70)), (0, 3, 3, 4, (90, 105, 95)),
             (3, 3, 4, 2, (70, 72, 78)), (7, 3, 3, 4, (100, 95, 70)), (0, 7, 4, 3, (95, 95, 110)), (4, 5, 3, 5, (80, 82, 86)),
             (7, 7, 3, 3, (150, 60, 55)), (10, 2, 2, 6, (75, 80, 90))]
    for x, y, w, h, c in sorted(rooms, key=lambda r: r[0] + r[1]):
        z = 0.9
        top = [P(x, y, z), P(x + w, y, z), P(x + w, y + h, z), P(x, y + h, z)]
        d.polygon([P(x, y + h, 0), P(x + w, y + h, 0), P(x + w, y + h, z), P(x, y + h, z)], fill=tuple(int(v * .55) for v in c))
        d.polygon([P(x + w, y, 0), P(x + w, y + h, 0), P(x + w, y + h, z), P(x + w, y, z)], fill=tuple(int(v * .4) for v in c))
        d.polygon(top, fill=c, outline=(20, 22, 24))
        for i in range(1, int(w)):
            d.line([P(x + i, y, z), P(x + i, y + h, z)], fill=tuple(int(v * .8) for v in c), width=1)
    path = [(1.5, 1.5), (5.5, 1.5), (5.5, 6), (8.5, 6), (8.5, 8.5), (11, 8.5), (11, 4)]
    pts = [P(x, y, 0.92) for x, y in path]
    d.line(pts, fill=(255, 190, 40), width=7, joint='curve')
    d.line([P(2, 5, .92), P(5.5, 5, .92)], fill=(255, 190, 40), width=5)

def map_screen(w=2048, h=860):
    im = Image.new('RGB', (w, h), (10, 14, 16)); d = ImageDraw.Draw(im)
    for x in range(0, w, 48): d.line([(x, 0), (x, h)], fill=(18, 28, 30))
    for y in range(0, h, 48): d.line([(0, y), (w, y)], fill=(18, 28, 30))
    d.text((50, 30), 'PLAN DU COMPLEXE Z-17', font=font(ANTON, 86), fill=(235, 235, 230))
    for i in range(6): d.text((50, 170 + i * 30), f'SECT-{i + 1:02d}  ' + '■' * (i % 4 + 2), font=font(MONO, 20), fill=(90, 170, 150))
    iso_map(d, 660, 190, 60)
    px = 1420
    d.rectangle([px, 30, w - 30, h - 30], fill=(8, 10, 12), outline=(80, 80, 70), width=3)
    zones = ['Poste de commande (haut)', 'Bloc de cellules n°1', 'Bloc de cellules n°2', '2e poste de commande', 'Armurerie / Casiers',
             'Local électrique', 'Salle radio / Transmissions', 'Infirmerie / Confinement', 'Sas technique / Ventilation', 'Sortie finale (Vault)']
    f = font(DJB, 34); fn = font(ANTON, 34)
    for i, z in enumerate(zones):
        y = 60 + i * 76
        d.rectangle([px + 25, y, px + 75, y + 50], outline=(236, 190, 30), width=3)
        b = d.textbbox((0, 0), str(i + 1), font=fn)
        d.text((px + 50 - (b[2] + b[0]) / 2, y + 25 - (b[3] + b[1]) / 2), str(i + 1), font=fn, fill=(236, 190, 30))
        d.text((px + 95, y + 6), z, font=f, fill=(225, 225, 220))
    d.polygon([(1290, 700), (1360, 820), (1220, 820)], fill=(236, 190, 30)); d.text((1280, 735), '!', font=font(ANTON, 70), fill=(10, 10, 10))
    for i in range(14): d.polygon([(60 + i * 40, h - 30), (80 + i * 40, h - 30), (100 + i * 40, h - 70), (80 + i * 40, h - 70)], fill=(200, 160, 30))
    a = np.asarray(im).astype(np.float32) / 255
    a = scanlines(a, 0.12)
    yy, xx = np.mgrid[0:h, 0:w]; vig = 1 - 0.35 * (((xx / w - .5) * 2) ** 2 + ((yy / h - .5) * 2) ** 2) / 2
    return to_img(a * vig[..., None])

def cctv_feed(s, seed):
    rng = np.random.default_rng(seed)
    im = Image.new('L', (s, s), 20); d = ImageDraw.Draw(im)
    vx, vy = s * (0.35 + 0.3 * rng.random()), s * (0.4 + 0.15 * rng.random())
    k = 0.18 + 0.1 * rng.random()
    x0, y0, x1, y1 = vx - s * k, vy - s * k * .8, vx + s * k, vy + s * k * .8
    d.polygon([(0, s), (s, s), (x1, y1), (x0, y1)], fill=int(70 + 40 * rng.random()))
    d.polygon([(0, 0), (s, 0), (x1, y0), (x0, y0)], fill=35)
    d.polygon([(0, 0), (x0, y0), (x0, y1), (0, s)], fill=int(55 + 30 * rng.random()))
    d.polygon([(s, 0), (x1, y0), (x1, y1), (s, s)], fill=int(50 + 30 * rng.random()))
    d.rectangle([x0, y0, x1, y1], fill=int(15 + 40 * rng.random()))
    for t in np.linspace(0.1, 0.9, 5):
        lx = vx + (s / 2 - vx) * (1 - t) ** 2 * 0; f = t ** 1.8
        cx = vx; cy = y0 - (y0) * f
        wl = (s * 0.5 - s * k) * f + s * k * .3
        d.rectangle([cx - wl * .3, cy - 2 - 6 * f, cx + wl * .3, cy + 2 + 3 * f], fill=210)
    if rng.random() < 0.5:
        for i in range(12):
            t = i / 12; xa = x0 + (x1 - x0) * t
            d.line([(xa, y0), ((xa - vx) * 3 + vx, s)], fill=10, width=2)
    if rng.random() < 0.4:
        bx = vx + (rng.random() - .5) * s * .4; d.ellipse([bx - 6, y1 - 30, bx + 6, y1 - 18], fill=12); d.rectangle([bx - 7, y1 - 18, bx + 7, y1 + 8], fill=12)
    a = np.asarray(im).astype(np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 0.9) + rng.normal(0, 0.06, a.shape)
    rgb = np.dstack([a * 0.78, a * 0.9, a * 1.05])
    rgb = scanlines(rgb, 0.22)
    out = to_img(np.clip(rgb, 0, 1)); d = ImageDraw.Draw(out)
    d.text((8, 6), f'CAM {seed % 40:02d}', font=font(MONO, 18), fill=(230, 230, 230))
    d.text((s - 64, 6), 'REC', font=font(MONO, 18), fill=(255, 60, 60)); d.ellipse([s - 82, 10, s - 70, 22], fill=(255, 40, 40))
    d.text((8, s - 26), f'23:{seed * 7 % 60:02d}:{seed * 13 % 60:02d}', font=font(MONO, 16), fill=(200, 200, 200))
    return out

def cctv_atlas(n=1024, g=4):
    im = Image.new('RGB', (n, n)); s = n // g
    for i in range(g * g):
        f = cctv_feed(s, i + 3)
        if i in (5, 14):
            a = np.random.default_rng(i).random((s, s)); f = to_img(np.dstack([a * .7] * 3)); ImageDraw.Draw(f).text((s / 2 - 60, s / 2 - 12), 'NO SIGNAL', font=font(MONO, 22), fill=(255, 255, 255))
        im.paste(f, ((i % g) * s, (i // g) * s))
    return im

def console_screen(kind, s=256, seed=0):
    rng = np.random.default_rng(seed)
    G = (60, 255, 120); im = Image.new('RGB', (s, s), (2, 18, 8)); d = ImageDraw.Draw(im)
    if kind == 'radar':
        c = s / 2
        for r in range(20, int(c), 26): d.ellipse([c - r, c - r, c + r, c + r], outline=(20, 120, 50), width=2)
        d.line([(0, c), (s, c)], fill=(20, 120, 50)); d.line([(c, 0), (c, s)], fill=(20, 120, 50))
        a = rng.random() * 6.28
        for k in range(40):
            aa = a - k * 0.02; d.line([(c, c), (c + math.cos(aa) * c, c + math.sin(aa) * c)], fill=(30, int(255 - k * 5), 90))
        for _ in range(6):
            r = rng.random() * c * .9; aa = rng.random() * 6.28; x, y = c + math.cos(aa) * r, c + math.sin(aa) * r
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(180, 255, 180))
    elif kind == 'wave':
        for y in range(0, s, 32): d.line([(0, y), (s, y)], fill=(10, 60, 25))
        pts = [(x, s / 2 + math.sin(x * .09) * 40 * math.sin(x * .013 + seed) + rng.normal(0, 4)) for x in range(0, s, 3)]
        d.line(pts, fill=G, width=3)
        d.text((8, 8), 'SIGNAL  142.750 MHz', font=font(MONO, 15), fill=G)
    elif kind == 'grid':
        for x in range(0, s, 20): d.line([(x, 0), (x, s)], fill=(10, 70, 30))
        for y in range(0, s, 20): d.line([(0, y), (s, y)], fill=(10, 70, 30))
        for _ in range(5):
            x, y = rng.random(2) * s; d.rectangle([x, y, x + 40, y + 25], outline=G, width=2)
        d.text((8, s - 24), 'SECTEUR B-04', font=font(MONO, 15), fill=G)
    elif kind == 'text':
        im = Image.new('RGB', (s, s), (4, 12, 22)); d = ImageDraw.Draw(im)
        L = ['> STATUS SYSTEME', '  ENERGIE ....  42%', '  CELLULES ... VERR.', '  VENTIL. .... OFF', '  VAULT ...... VERR.', '> ACCES: NIVEAU 4', '> ALERTE BIOHAZARD', '_']
        for i, l in enumerate(L): d.text((10, 12 + i * 28), l, font=font(MONO, 17), fill=(120, 200, 255) if i != 6 else (255, 80, 70))
    elif kind == 'bars':
        for i in range(8):
            v = rng.random() * .8 + .1; d.rectangle([14 + i * 29, s - 20 - v * (s - 60), 34 + i * 29, s - 20], fill=G if v < .75 else (255, 180, 40))
        d.text((8, 8), 'CHARGE RESEAU', font=font(MONO, 15), fill=G)
    elif kind == 'denied':
        im = Image.new('RGB', (s, s), (30, 4, 4)); d = ImageDraw.Draw(im)
        d.rectangle([10, 80, s - 10, 170], outline=(255, 50, 40), width=4)
        f, b = fit_font(d, 'ACCES REFUSE', ANTON, s - 40, 60); d.text((s / 2 - (b[2] + b[0]) / 2, 125 - (b[3] + b[1]) / 2), 'ACCES REFUSE', font=f, fill=(255, 60, 50))
    elif kind == 'amber':
        im = Image.new('RGB', (s, s), (20, 12, 2)); d = ImageDraw.Draw(im)
        for i in range(9): d.text((10, 10 + i * 26), ''.join(rng.choice(list('0123456789ABCDEF')) for _ in range(14)), font=font(MONO, 17), fill=(255, 170, 40))
    elif kind == 'map':
        im = Image.new('RGB', (s, s), (4, 14, 24)); d = ImageDraw.Draw(im); iso_map(d, s * .45, s * .12, 13)
    a = np.asarray(im).astype(np.float32) / 255
    a = scanlines(cv2.GaussianBlur(a, (0, 0), 0.6), 0.25)
    yy, xx = np.mgrid[0:s, 0:s]; vig = 1 - 0.5 * (((xx / s - .5) * 2) ** 4 + ((yy / s - .5) * 2) ** 4)
    return to_img(a * vig[..., None])

CONSOLE_KINDS = ['radar', 'wave', 'grid', 'text', 'bars', 'map', 'amber', 'denied']
def console_atlas():
    im = Image.new('RGB', (1024, 512))
    for i, k in enumerate(CONSOLE_KINDS): im.paste(console_screen(k, 256, i + 1), ((i % 4) * 256, (i // 4) * 256))
    return im

def button_panel(w=512, h=256, seed=3):
    rng = np.random.default_rng(seed)
    base, mr, nm = painted_metal(512, seed + 90, paint=(52, 54, 56), chip=0.85, scratch=60)
    base = np.asarray(base.resize((w, h))).copy()
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    em = Image.new('RGB', (w, h), (0, 0, 0)); de = ImageDraw.Draw(em)
    cols = [(220, 40, 30), (40, 210, 70), (240, 170, 30), (230, 230, 220), (60, 140, 255)]
    for gx in range(3):
        for r in range(3):
            for c in range(4):
                x = 20 + gx * 165 + c * 34; y = 22 + r * 34
                cc = cols[rng.integers(len(cols))]; on = rng.random() < .55
                d.rectangle([x, y, x + 24, y + 24], fill=tuple(int(v * (1 if on else .35)) for v in cc), outline=(20, 20, 20), width=2)
                if on: de.rectangle([x + 2, y + 2, x + 22, y + 22], fill=cc)
    for i in range(4):
        cx = 60 + i * 120; cy = 185
        d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=(210, 205, 190), outline=(20, 20, 20), width=4)
        for k in range(9):
            a = math.pi * (0.8 + k * 0.175); d.line([(cx + math.cos(a) * 28, cy + math.sin(a) * 28), (cx + math.cos(a) * 34, cy + math.sin(a) * 34)], fill=(20, 20, 20), width=2)
        a = math.pi * (0.85 + rng.random() * 1.3); d.line([(cx, cy), (cx + math.cos(a) * 30, cy + math.sin(a) * 30)], fill=(200, 20, 20), width=3)
        de.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(40, 36, 28))
    for i in range(10):
        x = 22 + i * 48; on = rng.random() < .6; cc = cols[rng.integers(3)]
        d.ellipse([x, 128, x + 14, 142], fill=cc if on else (40, 40, 40))
        if on: de.ellipse([x, 128, x + 14, 142], fill=cc)
    return im, em, mr.resize((w, h)), nm.resize((w, h))

def breaker_cabinet(w=256, h=512, seed=4):
    rng = np.random.default_rng(seed)
    b, _, _ = painted_metal(512, seed + 70, paint=(96, 100, 98), chip=0.8, scratch=50)
    im = b.resize((w, h)); d = ImageDraw.Draw(im); em = Image.new('RGB', (w, h)); de = ImageDraw.Draw(em)
    d.rectangle([6, 6, w - 7, h - 7], outline=(30, 30, 30), width=4)
    for r in range(8):
        for c in range(6):
            x = 22 + c * 36; y = 40 + r * 44
            d.rectangle([x, y, x + 22, y + 34], fill=(25, 25, 25)); up = rng.random() < .7
            d.rectangle([x + 6, y + (4 if up else 18), x + 16, y + (16 if up else 30)], fill=(200, 200, 190))
    for i in range(6):
        x = 28 + i * 36; on = rng.random() < .6; cc = (50, 255, 80) if on else (255, 40, 30)
        d.ellipse([x, 420, x + 16, 436], fill=cc); de.ellipse([x, 420, x + 16, 436], fill=cc)
    d.polygon([(w / 2, 445), (w / 2 + 28, 495), (w / 2 - 28, 495)], fill=(230, 185, 30))
    return im, em

def server_rack(w=256, h=512, seed=5):
    rng = np.random.default_rng(seed)
    im = Image.new('RGB', (w, h), (18, 19, 21)); d = ImageDraw.Draw(im); em = Image.new('RGB', (w, h)); de = ImageDraw.Draw(em)
    for y in range(10, h - 10, 26):
        d.rectangle([12, y, w - 12, y + 22], fill=(36, 38, 42), outline=(10, 10, 10))
        for k in range(int(rng.integers(2, 9))):
            x = 20 + k * 14; cc = [(60, 140, 255), (50, 255, 90), (255, 170, 40)][int(rng.integers(3))]
            if rng.random() < .7: d.rectangle([x, y + 8, x + 5, y + 13], fill=cc); de.rectangle([x, y + 8, x + 5, y + 13], fill=cc)
        for k in range(10): d.line([(150 + k * 8, y + 4), (150 + k * 8, y + 18)], fill=(20, 20, 20), width=3)
    return im, em

def world_map(w=1024, h=512, seed=8):
    a = pnoise(256, 3.2, seed); land = cv2.resize((a > 0.55).astype(np.float32), (w, h))
    c = np.ones((h, w, 3)) * col(196, 180, 140)
    c = lerp(c, col(120, 130, 95), land)
    im = to_img(c); d = ImageDraw.Draw(im)
    for x in range(0, w, 64): d.line([(x, 0), (x, h)], fill=(150, 135, 100))
    for y in range(0, h, 64): d.line([(0, y), (w, y)], fill=(150, 135, 100))
    for _ in range(12):
        x, y = np.random.default_rng(_).random(2) * (w, h); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(170, 20, 20))
    return grunge(im, seed, 0.3, 0.4)

def pegboard_guns(w=1024, h=512, seed=9):
    b, _, _ = painted_metal(512, seed + 40, paint=(70, 68, 60), chip=0.85, scratch=30)
    im = b.resize((w, h)); d = ImageDraw.Draw(im)
    for x in range(10, w, 24):
        for y in range(10, h, 24): d.ellipse([x, y, x + 5, y + 5], fill=(25, 25, 22))
    for i in range(4):
        y = 60 + i * 110; x = 60 + (i % 2) * 40
        d.polygon([(x, y), (x + 520, y), (x + 520, y + 18), (x + 330, y + 22), (x + 300, y + 70), (x + 270, y + 70), (x + 280, y + 26), (x + 180, y + 30), (x + 140, y + 60), (x + 60, y + 60), (x + 70, y + 26), (x, y + 30)], fill=(20, 20, 20))
        d.rectangle([x + 520, y + 4, x + 640, y + 12], fill=(22, 22, 22))
        d.rectangle([x + 200, y + 22, x + 240, y + 80], fill=(24, 24, 22))
    return im

def vault_panel(w=256, h=384):
    im = Image.new('RGB', (w, h), (40, 42, 44)); d = ImageDraw.Draw(im); em = Image.new('RGB', (w, h)); de = ImageDraw.Draw(em)
    d.rectangle([20, 20, w - 20, 130], fill=(10, 30, 12)); de.rectangle([20, 20, w - 20, 130], fill=(10, 30, 12))
    for t, y, c in (('DEVERROUILLAGE', 30, (80, 255, 120)), ('VAULT', 60, (80, 255, 120)), ('VERROUILLE', 92, (255, 70, 50))):
        f, b = fit_font(d, t, ANTON, w - 60, 28); d.text((w / 2 - (b[2] + b[0]) / 2, y), t, font=f, fill=c); de.text((w / 2 - (b[2] + b[0]) / 2, y), t, font=f, fill=c)
    keys = '123456789*0#'
    for i, k in enumerate(keys):
        x = 40 + (i % 3) * 62; y = 150 + (i // 3) * 52
        d.rounded_rectangle([x, y, x + 50, y + 42], 6, fill=(170, 170, 165)); d.text((x + 17, y + 8), k, font=font(DJB, 24), fill=(20, 20, 20))
    return im, em

def glass_tex(n=256, seed=12):
    a = pnoise(n, 1.8, seed); b = pnoise(n, 0.8, seed + 1)
    c = np.ones((n, n, 3)) * col(150, 170, 175) * (0.8 + 0.3 * a[..., None])
    alpha = 0.18 + 0.25 * np.clip((a - 0.6) * 3, 0, 1) + 0.05 * b
    return Image.fromarray(np.dstack([(c * 255).astype(np.uint8), (alpha * 255).astype(np.uint8)]), 'RGBA'), mr_img(0.08 + 0.3 * (a > .65), 0 * a)

def skylight(n=512):
    yy, xx = np.mgrid[0:n, 0:n] / n
    c = np.ones((n, n, 3)) * col(175, 205, 230) * (0.85 + 0.15 * np.sin(xx * 3.1)[..., None])
    dirt = pnoise(n, 2.0, 77); c *= (0.8 + 0.25 * dirt[..., None])
    return to_img(c)

def strip_curtain(w=512, h=512):
    a = np.zeros((h, w, 4), np.float32)
    for i in range(0, w, 32):
        a[:, i:i + 30, :3] = (0.75, 0.8, 0.85); a[:, i:i + 30, 3] = 0.35
        a[:, i:i + 2, 3] = 0.6
    return Image.fromarray((a * 255).astype(np.uint8), 'RGBA')

def hazmat(n=256, seed=13):
    a = pnoise(n, 1.5, seed); c = col(220, 180, 30) * (0.75 + 0.35 * a[..., None]) * np.ones((n, n, 3))
    return to_img(c)


def puddle_decal(n=512, seed=0):
    """single irregular water puddle: merged soft ellipses, smooth edge"""
    rng = np.random.default_rng(seed)
    yy, xx = (np.mgrid[0:n, 0:n] + .5) / n - .5
    f = np.zeros((n, n))
    for _ in range(rng.integers(4, 8)):
        cx, cy = rng.normal(0, .1, 2); a_ = rng.random() * np.pi; sx_, sy_ = .06 + rng.random() * .12, .04 + rng.random() * .07
        u = (xx - cx) * np.cos(a_) + (yy - cy) * np.sin(a_); v = -(xx - cx) * np.sin(a_) + (yy - cy) * np.cos(a_)
        f += np.exp(-(u / sx_) ** 2 - (v / sy_) ** 2)
    f += .35 * (pnoise(n, 3.4, seed + 50) - .5)
    f *= np.clip(1.6 - np.sqrt(xx ** 2 + yy ** 2) * 3.2, 0, 1)
    m = cv2.GaussianBlur(np.clip((f - .45) * 5, 0, 1).astype(np.float32), (0, 0), 3)
    inner = cv2.GaussianBlur(np.clip((f - .9) * 3, 0, 1).astype(np.float32), (0, 0), 4)
    c = lerp(np.ones((n, n, 3)) * col(30, 32, 34), col(12, 13, 15), inner)
    a = m * (.55 + .3 * inner)
    return Image.fromarray(np.dstack([(c * 255).astype(np.uint8), (np.clip(a, 0, 1) * 255).astype(np.uint8)]), 'RGBA')
