"""Procedural textures for the communications bunker (Zone 10 – TRANS-COM) and the apocalyptic exterior."""
import numpy as np, math, cv2
from PIL import Image, ImageDraw, ImageFilter
import textures as TX
from textures import pnoise, to_img, normal_from_height, mr_img, lerp, col, fit_font, grunge, ANTON, MONO, DJB


def _rs(a, w, h): return cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)


# ------------------------------------------------------------------ sky (equirectangular, u=0.5 -> -X / west)
def sky_pano(w=3072, h=1536, seed=101):
    rng = np.random.default_rng(seed)
    v = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); u = np.ones((h, 1)) * np.linspace(0, 1, w)[None, :]
    elev = (0.5 - v) * math.pi                                     # +pi/2 top, 0 horizon
    # azimuth glow: strong in the west (u=.5), secondary at u=.3 and .78
    def az(c, s): d = np.minimum(abs(u - c), 1 - abs(u - c)); return np.exp(-(d / s) ** 2)
    glow = 1.0 * az(.5, .12) + .55 * az(.31, .07) + .4 * az(.78, .09) + .12
    hz = np.where(elev >= 0, np.exp(-np.clip(elev, 0, None) / .16), np.exp(elev / .025))   # near-horizon band
    top = np.array([.035, .04, .05]); mid = np.array([.16, .12, .11]); hot = np.array([.85, .32, .1])
    c = top + (mid - top) * np.exp(-np.clip(elev, 0, None) / .55)[..., None]
    c = c + (hot * .9)[None, None, :] * (hz * glow)[..., None]
    # clouds (periodic noise stretched horizontally), lit from below by the glow
    n1 = _rs(pnoise(512, 2.2, seed), w, h // 2); n2 = _rs(pnoise(512, 1.4, seed + 1), w, h // 2)
    cl = np.zeros((h, w), np.float32); cl[:h // 2] = np.clip((n1 * .7 + n2 * .3 - .38) * 2.4, 0, 1)
    cl *= np.clip(1.4 - np.clip(elev, 0, None) / 1.2, 0, 1)
    cl += np.clip(_rs(pnoise(512, 2.8, seed + 7), w, h) - .55, 0, 1) * 1.2 * (elev > 0)
    cl_col = np.array([.12, .105, .11])[None, None, :] + (np.array([.55, .2, .07]) * .8)[None, None, :] * (hz ** .5 * glow * .9)[..., None]
    c = lerp(c, cl_col, cl * .88)
    # distant mountains (ridge profile) and ruined city silhouettes
    hp = h // 2
    ridge = _rs(pnoise(1024, 2.8, seed + 3)[0:1, :], w, 1)[0]
    ridge = hp - 18 - (ridge - ridge.min()) / (np.ptp(ridge) + 1e-6) * 120
    rr = np.arange(h)[:, None]
    mtn = (rr > ridge[None, :]) & (rr < hp + 40)
    mcol = np.array([.09, .075, .075]) + np.array([.25, .1, .04]) * (glow * .35)[..., None]
    c[mtn] = mcol[mtn]
    im = to_img(np.clip(c, 0, 1)); d = ImageDraw.Draw(im)
    for cx, spread in ((.5, .17), (.31, .07), (.72, .06)):
        x = int((cx - spread) * w)
        while x < (cx + spread) * w:
            bw = int(rng.integers(10, 46)); bh = int(rng.integers(14, 95) * (1.2 - abs((x / w) - cx) / spread * .7))
            top_ = hp + 6 - bh; pts = [(x, hp + 40), (x, top_)]
            for k in range(1, 5):                                  # broken tops
                pts.append((x + bw * k / 5, top_ + int(rng.integers(-4, 22)) * (rng.random() < .55)))
            pts += [(x + bw, top_ + int(rng.integers(0, 30))), (x + bw, hp + 40)]
            d.polygon(pts, fill=(14, 11, 11))
            for _ in range(int(bw * bh / 160)):
                if rng.random() < .35:
                    wx = x + int(rng.integers(2, max(3, bw - 3))); wy = top_ + int(rng.integers(4, max(5, bh - 4)))
                    fc = (255, int(rng.integers(90, 170)), 30) if rng.random() < .25 else (60, 40, 28)
                    d.rectangle([wx, wy, wx + 2, wy + 2], fill=fc)
            x += bw + int(rng.integers(0, 10))
    # ground band below horizon
    a = np.asarray(im).astype(np.float32) / 255
    below = np.clip((v - .5) * 6, 0, 1)
    a = lerp(a, np.array([.05, .04, .035]), below * (rr > hp + 30))
    # fires + smoke plumes
    for fx in (.46, .53, .335, .7):
        px = int(fx * w); py = hp + 4
        yy, xx = np.mgrid[0:h, 0:w]
        g = np.exp(-(((xx - px) / 26.0) ** 2 + ((yy - py) / 14.0) ** 2))
        a += g[..., None] * np.array([1.0, .45, .1]) * .9
        sm = np.exp(-((xx - px - (py - yy) * .35) / (10 + (py - yy) * .35 + 1e-3)) ** 2) * ((yy < py) & (yy > py - 380))
        sm *= _rs(pnoise(256, 1.6, int(fx * 100)), w, h) * 1.3
        a = lerp(a, np.array([.07, .06, .06]), np.clip(sm, 0, .85))
    # pale sun/moon behind haze
    yy, xx = np.mgrid[0:h, 0:w]; sx, sy = int(.585 * w), int(.33 * h)
    disc = np.exp(-(((xx - sx) ** 2 + (yy - sy) ** 2) / (2 * 28.0 ** 2))); halo = np.exp(-(((xx - sx) ** 2 + (yy - sy) ** 2) / (2 * 150.0 ** 2)))
    a += (disc * .55 + halo * .12)[..., None] * np.array([1.0, .62, .38]) * (1 - cl[..., None] * .7)
    return to_img(np.clip(a, 0, 1)).filter(ImageFilter.GaussianBlur(.6))


# ------------------------------------------------------------------ rock / ash ground
def rock_tex(n=1024, seed=111):
    h1 = pnoise(n, 2.4, seed); h2 = pnoise(n, 1.2, seed + 1)
    strata = (np.sin(np.linspace(0, 40 * math.pi, n))[:, None] * .5 + .5) * .25
    hgt = h1 * .65 + h2 * .25 + strata * h1
    crack = np.clip(1 - np.abs(pnoise(n, 1.6, seed + 2) - .5) * 30, 0, 1)
    hgt -= crack * .25
    c = lerp(np.ones((n, n, 3)) * col(58, 54, 50), col(122, 112, 98), np.clip(hgt * 1.3 - .2, 0, 1))
    c = lerp(c, col(30, 27, 25), crack * .8)
    c = lerp(c, col(92, 70, 52), np.clip(pnoise(n, 1.0, seed + 3) * 1.6 - 1.0, 0, 1))   # iron stains
    rough = .85 + .1 * h2; nm = normal_from_height(hgt, 9.0)
    return to_img(c), mr_img(rough, np.zeros_like(rough)), nm


def ash_ground(n=1024, seed=121):
    h1 = pnoise(n, 2.0, seed); h2 = pnoise(n, 0.9, seed + 1)
    peb = (pnoise(n, 0.4, seed + 2) > .78).astype(np.float32)
    hgt = h1 * .7 + peb * .4
    c = lerp(np.ones((n, n, 3)) * col(46, 40, 35), col(88, 80, 72), np.clip(h1 * 1.4 - .3, 0, 1))
    c = lerp(c, col(120, 116, 108), np.clip(h2 * 2 - 1.2, 0, 1) * .6)                  # ash
    c = lerp(c, col(70, 66, 60), peb * .7)
    rough = .92 - peb * .2; nm = normal_from_height(hgt, 6.0)
    return to_img(c), mr_img(rough, np.zeros_like(rough)), nm


# ------------------------------------------------------------------ stencil plates atlas (4 x 2 cells)
STENCIL_CELLS = ['TRANS-COM', 'T-01', 'T-02', 'T-03', 'SAT-1', 'TOUR', 'STAY ALIVE', 'RADIO']
def _tower_icon(d, cx, cy, s, fill):
    w0, w1 = s * .42, s * .08
    d.polygon([(cx - w0, cy + s), (cx - w1, cy - s * .55), (cx + w1, cy - s * .55), (cx + w0, cy + s), (cx + w0 - s * .09, cy + s), (cx, cy - s * .35), (cx - w0 + s * .09, cy + s)], fill=fill)
    for k in range(4):
        y = cy - s * .35 + k * s * .33; hw = w1 + (w0 - w1) * (k + 1) / 4.5
        d.line([(cx - hw, y), (cx + hw, y + s * .3)], fill=fill, width=int(s * .045)); d.line([(cx + hw, y), (cx - hw, y + s * .3)], fill=fill, width=int(s * .045))
    d.ellipse([cx - s * .07, cy - s * .7, cx + s * .07, cy - s * .56], fill=fill)
    for k, r in enumerate((.25, .4, .55)):
        R = s * r; d.arc([cx - R, cy - s * .63 - R, cx + R, cy - s * .63 + R], 200, 340, fill=fill, width=int(s * .05))


def comms_plates(cw=512, ch=640, seed=131):
    W, H = cw * 4, ch * 2
    base, _, _ = TX.painted_metal(1024, seed, paint=(146, 138, 122), under=(70, 58, 46), chip=.8, rust_amt=.5, scratch=160)
    im = base.resize((W, H)); d = ImageDraw.Draw(im)
    ink = (28, 26, 24)
    for k, name in enumerate(STENCIL_CELLS):
        x0, y0 = (k % 4) * cw, (k // 4) * ch
        d.rectangle([x0 + 4, y0 + 4, x0 + cw - 5, y0 + ch - 5], outline=(70, 64, 56), width=8)
        for rx, ry in ((18, 18), (cw - 26, 18), (18, ch - 26), (cw - 26, ch - 26)): d.ellipse([x0 + rx, y0 + ry, x0 + rx + 9, y0 + ry + 9], fill=(60, 52, 44))
        if name == 'TRANS-COM':
            _tower_icon(d, x0 + cw / 2, y0 + 190, 120, ink)
            for i, ln in enumerate(('TRANS-', 'COM')):
                f, b = fit_font(d, ln, ANTON, cw - 70, 150); d.text((x0 + cw / 2 - (b[2] + b[0]) / 2, y0 + 330 + i * 150 - b[1]), ln, font=f, fill=ink)
        elif name in ('T-01', 'T-02', 'T-03', 'SAT-1'):
            f, b = fit_font(d, name, ANTON, cw - 70, 230); d.text((x0 + cw / 2 - (b[2] + b[0]) / 2, y0 + 70 - b[1]), name, font=f, fill=ink)
            for i in range(5):
                xa = x0 + 70 + i * 82; d.polygon([(xa, y0 + 560), (xa + 46, y0 + 560), (xa + 96, y0 + 420), (xa + 50, y0 + 420)], fill=ink)
        elif name == 'TOUR':
            _tower_icon(d, x0 + cw / 2, y0 + ch / 2 + 40, 230, ink)
        elif name == 'STAY ALIVE':
            for i, ln in enumerate(('STAY', 'ALIVE')):
                f, b = fit_font(d, ln, ANTON, cw - 60, 250); d.text((x0 + cw / 2 - (b[2] + b[0]) / 2, y0 + 50 + i * 280 - b[1]), ln, font=f, fill=(140, 22, 18))
            for _ in range(14):                               # drips
                xx = x0 + 60 + np.random.default_rng(_).random() * (cw - 120); yy = y0 + 280 + np.random.default_rng(_ + 50).random() * 300
                d.line([(xx, yy), (xx, yy + 20 + _ * 4)], fill=(120, 18, 14), width=5)
        else:
            _tower_icon(d, x0 + cw / 2, y0 + 210, 140, ink)
            f, b = fit_font(d, 'RADIO', ANTON, cw - 70, 170); d.text((x0 + cw / 2 - (b[2] + b[0]) / 2, y0 + 420 - b[1]), 'RADIO', font=f, fill=ink)
    im = grunge(im, seed, .45, .35)
    # rust streaks
    a = np.asarray(im).astype(np.float32) / 255
    sp = (pnoise(512, .7, seed + 9) > .86).astype(np.float32)
    k_ = np.zeros((121, 1), np.float32); k_[:61] = np.linspace(.2, 1, 61)[:, None]
    st = np.clip(cv2.filter2D(sp, -1, k_, borderType=cv2.BORDER_REFLECT), 0, 1)
    a = lerp(a, col(80, 46, 26), _rs(st, W, H) * .55)
    return to_img(a)


# ------------------------------------------------------------------ screens
def comms_status(w=768, h=512):
    im = Image.new('RGB', (w, h), (4, 14, 8)); d = ImageDraw.Draw(im)
    f, b = fit_font(d, 'COMMS STATUS', ANTON, w - 60, 70); d.text((w / 2 - (b[2] + b[0]) / 2, 24 - b[1]), 'COMMS STATUS', font=f, fill=(110, 255, 140))
    d.line([(30, 112), (w - 30, 112)], fill=(60, 160, 80), width=3)
    rows = [('SATELLITE', 'ONLINE'), ('RADIO', 'ONLINE'), ('UHF', 'ONLINE'), ('VHF', 'OFFLINE'), ('INTERNET', 'OFFLINE')]
    fm = TX.font(DJB, 44)
    for i, (k, s) in enumerate(rows):
        y = 135 + i * 72; cc = (90, 255, 120) if s == 'ONLINE' else (255, 60, 45)
        d.text((40, y), k, font=fm, fill=(120, 240, 140)); bb = d.textbbox((0, 0), s, font=fm); d.text((w - 40 - bb[2], y), s, font=fm, fill=cc)
        d.ellipse([w - 70 - bb[2] - 24, y + 16, w - 70 - bb[2], y + 40], fill=cc)
    a = np.asarray(im).astype(np.float32) / 255; a[::3] *= .8
    return to_img(a)


def world_red(w=1536, h=768, seed=141):
    a = pnoise(256, 3.2, 8); land = _rs((a > .55).astype(np.float32), w, h)
    land = cv2.GaussianBlur(land, (0, 0), 1.2)
    edge = np.clip(np.abs(cv2.Laplacian(land, cv2.CV_32F)) * 8, 0, 1)
    c = np.ones((h, w, 3)) * col(6, 10, 16)
    c = lerp(c, col(28, 34, 44), np.clip(land, 0, 1))
    c = lerp(c, col(255, 60, 40), edge * .8)
    im = to_img(c); d = ImageDraw.Draw(im)
    for x in range(0, w, 64): d.line([(x, 0), (x, h)], fill=(22, 30, 42))
    for y in range(0, h, 64): d.line([(0, y), (w, y)], fill=(22, 30, 42))
    rng = np.random.default_rng(seed); pts = []
    for _ in range(26):
        for t in range(50):
            x, y = int(rng.random() * w), int(rng.random() * h)
            if land[y, x] > .5: break
        pts.append((x, y))
    for i in range(14):
        p, q = pts[i], pts[(i * 7 + 3) % len(pts)]
        mx, my = (p[0] + q[0]) / 2, min(p[1], q[1]) - abs(p[0] - q[0]) * .25
        prev = p
        for t in np.linspace(0, 1, 24)[1:]:
            x = (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * mx + t * t * q[0]; y = (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * my + t * t * q[1]
            d.line([prev, (x, y)], fill=(255, 90, 60), width=2); prev = (x, y)
    a2 = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    for (x, y) in pts:
        r = rng.uniform(5, 13); g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)))
        a2 += g[..., None] * np.array([1.0, .25, .15])
    d2 = ImageDraw.Draw(im := to_img(np.clip(a2, 0, 1)))
    d2.text((20, 14), 'GLOBAL THREAT MAP  -  ZONES CONTAMINEES', font=TX.font(MONO, 26), fill=(255, 110, 90))
    a3 = np.asarray(im).astype(np.float32) / 255; a3[::3] *= .82
    return to_img(a3)


def strategic_map(w=1536, h=900, seed=151):
    m = TX.world_map(1024, 512, 8).resize((w - 120, h - 160))
    base, _, _ = TX.painted_metal(512, seed, paint=(120, 100, 70), under=(60, 50, 40), chip=.9, scratch=30)
    im = base.resize((w, h)); im.paste(m, (60, 80)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed); pins = [(int(rng.uniform(100, w - 100)), int(rng.uniform(120, h - 120))) for _ in range(16)]
    for i in range(12): d.line([pins[i], pins[(i * 5 + 2) % 16]], fill=(170, 20, 20), width=3)
    for (x, y) in pins: d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(200, 25, 20)); d.ellipse([x - 3, y - 4, x + 2, y + 1], fill=(255, 160, 150))
    for _ in range(9):
        x, y = int(rng.uniform(40, w - 220)), int(rng.uniform(40, h - 200)); ww, hh = int(rng.uniform(110, 170)), int(rng.uniform(80, 150))
        d.rectangle([x, y, x + ww, y + hh], fill=(222, 214, 190));
        for k in range(5): d.line([(x + 10, y + 18 + k * 20), (x + ww - 12 - int(rng.uniform(0, 40)), y + 18 + k * 20)], fill=(70, 70, 80), width=2)
        d.rectangle([x + ww // 2 - 14, y - 6, x + ww // 2 + 14, y + 6], fill=(205, 195, 140))
    d.rectangle([4, 4, w - 5, h - 5], outline=(60, 44, 30), width=14)
    return grunge(im, seed, .35, .3)


def pegboard_tools(w=1536, h=768, seed=161):
    b, _, _ = TX.painted_metal(512, seed, paint=(120, 98, 70), chip=0.9, scratch=30)
    im = b.resize((w, h)); d = ImageDraw.Draw(im)
    for x in range(14, w, 26):
        for y in range(14, h, 26): d.ellipse([x, y, x + 6, y + 6], fill=(30, 24, 18))
    rng = np.random.default_rng(seed); steel = (150, 152, 150); dark = (40, 40, 42); red = (150, 25, 20)
    x = 40
    while x < w - 60:                                         # wrenches row
        L = int(rng.uniform(150, 280)); ww = int(L * .09)
        d.rounded_rectangle([x, 60, x + ww, 60 + L], 6, fill=steel); d.ellipse([x - ww * .7, 40, x + ww * 1.7, 40 + ww * 2.4], fill=steel)
        d.ellipse([x - ww * .1, 46, x + ww * 1.1, 46 + ww * 1.2], fill=(90, 74, 54)); d.ellipse([x - ww * .4, 50 + L, x + ww * 1.4, 50 + L + ww * 1.8], fill=steel)
        x += ww + int(rng.uniform(28, 46))
    for k in range(7):                                        # hammers & screwdrivers
        x = 60 + k * 205; t = k % 3
        if t == 0:
            d.rectangle([x + 40, 400, x + 56, 640], fill=(110, 70, 36)); d.rectangle([x, 380, x + 100, 420], fill=dark)
        elif t == 1:
            d.rounded_rectangle([x + 30, 390, x + 62, 500], 10, fill=red); d.rectangle([x + 42, 500, x + 50, 680], fill=steel)
        else:
            d.polygon([(x, 400), (x + 120, 400), (x + 120, 430), (x + 30, 660), (x, 660)], fill=steel); d.rectangle([x + 120, 395, x + 170, 440], fill=(30, 30, 30))
    for k in range(5):                                        # pliers
        x = 1180 + (k % 3) * 110; y = 380 + (k // 3) * 200
        d.polygon([(x, y), (x + 20, y), (x + 50, y + 170), (x + 34, y + 175)], fill=red); d.polygon([(x + 60, y), (x + 80, y), (x + 46, y + 175), (x + 30, y + 170)], fill=red)
    return grunge(im, seed, .35, .3)


def red_cross(n=256):
    im = Image.new('RGB', (n, n), (214, 210, 200)); d = ImageDraw.Draw(im)
    d.rectangle([n * .38, n * .15, n * .62, n * .85], fill=(190, 20, 18)); d.rectangle([n * .15, n * .38, n * .85, n * .62], fill=(190, 20, 18))
    return grunge(im, 7, .3, .25)


# ------------------------------------------------------------------ v2 : stormy blue night sky with lightning
def sky_storm(w=3072, h=1536, seed=201):
    rng = np.random.default_rng(seed)
    v = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); u = np.ones((h, 1)) * np.linspace(0, 1, w)[None, :]
    elev = (0.5 - v) * math.pi
    def az(c, s): d = np.minimum(abs(u - c), 1 - abs(u - c)); return np.exp(-(d / s) ** 2)
    glow = .9 * az(.5, .16) + .45 * az(.3, .09) + .35 * az(.76, .1) + .25
    hz = np.where(elev >= 0, np.exp(-np.clip(elev, 0, None) / .22), np.exp(elev / .025))
    top = np.array([.03, .035, .06]); mid = np.array([.12, .13, .2]); hzc = np.array([.38, .42, .6])
    c = top + (mid - top) * np.exp(-np.clip(elev, 0, None) / .6)[..., None]
    c = c + hzc[None, None, :] * (hz * glow)[..., None] * .8
    n1 = _rs(pnoise(512, 2.0, seed), w, h // 2); n2 = _rs(pnoise(512, 1.3, seed + 1), w, h // 2); n3 = _rs(pnoise(512, 2.8, seed + 2), w, h // 2)
    cl = np.zeros((h, w), np.float32); cl[:h // 2] = np.clip((n1 * .6 + n2 * .4 - .35) * 2.6, 0, 1)
    lit = np.zeros((h, w), np.float32); lit[:h // 2] = np.clip((n3 * .6 + n1 * .4 - .42) * 2.6, 0, 1)
    cloud_dark = np.array([.07, .075, .11]); cloud_lit = np.array([.5, .55, .76])
    cc = cloud_dark[None, None, :] + (cloud_lit - cloud_dark)[None, None, :] * (lit * (.35 + .65 * glow))[..., None]
    c = lerp(c, cc, cl * .92)
    hp = h // 2
    ridge = _rs(pnoise(1024, 2.8, seed + 3)[0:1, :], w, 1)[0]; ridge = hp - 14 - (ridge - ridge.min()) / (np.ptp(ridge) + 1e-6) * 90
    rr = np.arange(h)[:, None]; mtn = (rr > ridge[None, :]) & (rr < hp + 40)
    c[mtn] = (np.array([.07, .075, .1]) + np.array([.1, .11, .16]) * (glow * .4)[..., None])[mtn]
    im = to_img(np.clip(c, 0, 1)); d = ImageDraw.Draw(im)
    # skyline : ruined towers, cranes, lit windows
    for cx, spread in ((.5, .22), (.3, .08), (.74, .08)):
        x = int((cx - spread) * w)
        while x < (cx + spread) * w:
            bw = int(rng.integers(10, 50)); bh = int(rng.integers(16, 110) * (1.25 - abs((x / w) - cx) / spread * .8))
            top_ = hp + 6 - bh; pts = [(x, hp + 40), (x, top_)]
            for k in range(1, 5): pts.append((x + bw * k / 5, top_ + int(rng.integers(-4, 22)) * (rng.random() < .55)))
            pts += [(x + bw, top_ + int(rng.integers(0, 30))), (x + bw, hp + 40)]
            d.polygon(pts, fill=(10, 11, 16))
            for _ in range(int(bw * bh / 120)):
                if rng.random() < .3:
                    wx = x + int(rng.integers(2, max(3, bw - 3))); wy = top_ + int(rng.integers(4, max(5, bh - 4)))
                    d.rectangle([wx, wy, wx + 2, wy + 2], fill=(255, 190, 110) if rng.random() < .3 else (70, 80, 110))
            if rng.random() < .08:                                    # lattice tower / crane
                d.line([(x + bw // 2, top_), (x + bw // 2, top_ - 70)], fill=(12, 13, 18), width=3)
                d.line([(x + bw // 2, top_ - 70), (x + bw // 2 + 60, top_ - 64)], fill=(12, 13, 18), width=2)
            x += bw + int(rng.integers(0, 10))
    a = np.asarray(im).astype(np.float32) / 255
    a = lerp(a, np.array([.03, .03, .045]), np.clip((v - .5) * 6, 0, 1) * (rr > hp + 30))
    # lightning bolts with glow
    L = Image.new('L', (w, h), 0); dl = ImageDraw.Draw(L)
    for bx in (.44, .6, .23):
        x, y = bx * w, h * .12 + rng.uniform(0, 60); pts = [(x, y)]
        while y < hp - 10:
            x += rng.normal(0, 14); y += rng.uniform(10, 26); pts.append((x, y))
            if rng.random() < .18:
                bx2, by2 = x, y
                for _ in range(int(rng.integers(3, 7))): bx2 += rng.normal(10, 14); by2 += rng.uniform(8, 20); dl.line([pts[-1], (bx2, by2)], fill=160, width=1)
        dl.line(pts, fill=255, width=2)
    Lf = np.asarray(L).astype(np.float32) / 255; G = cv2.GaussianBlur(Lf, (0, 0), 14)
    a += Lf[..., None] * np.array([.85, .9, 1.0]) + G[..., None] * np.array([.35, .4, .6]) * 1.6
    # small fires in the city
    yy, xx = np.mgrid[0:h, 0:w]
    for fx in (.47, .55, .32):
        px = int(fx * w); g = np.exp(-(((xx - px) / 18.0) ** 2 + ((yy - hp - 2) / 9.0) ** 2)); a += g[..., None] * np.array([1.0, .5, .15]) * .8
    return to_img(np.clip(a, 0, 1)).filter(ImageFilter.GaussianBlur(.5))


def wall_words(lines, w=1536, h=512, color=(200, 196, 184), seed=211):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lh = h / len(lines)
    for i, ln in enumerate(lines):
        f, b = fit_font(d, ln, DJB, w - 60, lh * .78)
        d.text((w / 2 - (b[2] + b[0]) / 2, i * lh + lh / 2 - (b[3] + b[1]) / 2), ln, font=f, fill=color + (235,))
    a = np.asarray(im).astype(np.float32)
    wear = _rs(pnoise(256, 1.0, seed), w, h); a[..., 3] *= np.clip(1.25 - 1.3 * wear, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def rain_glass(n=1024, seed=221):
    rng = np.random.default_rng(seed)
    a = np.zeros((n, n), np.float32)
    im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y, r = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(1.5, 5)
        d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=int(rng.uniform(120, 230)))
    for _ in range(70):
        x, y = rng.uniform(0, n), rng.uniform(0, n * .7); L = rng.uniform(60, 260); pts = [(x, y)]
        for k in range(12): x += rng.normal(0, 1.5); y += L / 12; pts.append((x, y))
        d.line(pts, fill=int(rng.uniform(90, 170)), width=int(rng.integers(2, 4)))
    a = np.asarray(im).astype(np.float32) / 255
    rgb = np.ones((n, n, 3)) * col(150, 165, 190)
    alpha = .16 + a * .45
    return Image.fromarray(np.dstack([rgb * 255, alpha * 255]).astype(np.uint8), 'RGBA')


def world_blue(w=1536, h=768):
    im = world_red(w, h); a = np.asarray(im).astype(np.float32) / 255
    b = a[..., [2, 1, 0]] * np.array([.7, 1.0, 1.0]); b[..., 2] = np.clip(b[..., 2] + a[..., 0] * .7, 0, 1); b[..., 1] = np.clip(b[..., 1] + a[..., 0] * .45, 0, 1)
    return to_img(np.clip(b, 0, 1))


def radiation_sign(n=512, text=True):
    im = Image.new('RGB', (n, n), (232, 190, 30)); d = ImageDraw.Draw(im)
    cx, cy = n / 2, n * (.42 if text else .5); R = n * (.3 if text else .4)
    for k in range(3):
        a0 = -90 + k * 120 - 30
        d.pieslice([cx - R, cy - R, cx + R, cy + R], a0, a0 + 60, fill=(20, 18, 14))
    d.ellipse([cx - R * .38, cy - R * .38, cx + R * .38, cy + R * .38], fill=(232, 190, 30))
    d.ellipse([cx - R * .26, cy - R * .26, cx + R * .26, cy + R * .26], fill=(20, 18, 14))
    if text:
        for i, ln in enumerate(('DANGER', 'RADIATION')):
            f, b = fit_font(d, ln, ANTON, n - 60, n * .1); d.text((n / 2 - (b[2] + b[0]) / 2, n * (.78 + i * .11) - b[1]), ln, font=f, fill=(20, 18, 14))
    d.rectangle([3, 3, n - 4, n - 4], outline=(20, 18, 14), width=10)
    return grunge(im, 41, .35, .3)


def red_cross_decal(n=512):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([n * .36, n * .08, n * .64, n * .92], fill=(178, 18, 16, 240)); d.rectangle([n * .08, n * .36, n * .92, n * .64], fill=(178, 18, 16, 240))
    a = np.asarray(im).astype(np.float32); wear = _rs(pnoise(256, 1.0, 5), n, n); a[..., 3] *= np.clip(1.25 - 1.2 * wear, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def steam_tex(w=512, h=1024, seed=231):
    n1 = _rs(pnoise(256, 1.8, seed), w, h); n2 = _rs(pnoise(256, 1.2, seed + 1), w, h)
    x = np.linspace(-1, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    env = np.exp(-(x / .55) ** 2) * np.clip(1.15 - y * .9, 0, 1) * np.clip(y * 6, 0, 1)
    a = np.clip((n1 * .65 + n2 * .35 - .25) * 1.6, 0, 1) * env
    rgb = np.ones((h, w, 3)) * 235
    return Image.fromarray(np.dstack([rgb, a * 200]).astype(np.uint8), 'RGBA')


def bio_screen(w=768, h=432):
    im = Image.new('RGB', (w, h), (4, 10, 14)); d = ImageDraw.Draw(im)
    for x in range(0, w, 32): d.line([(x, 0), (x, h)], fill=(10, 26, 32))
    for y in range(0, h, 32): d.line([(0, y), (w, y)], fill=(10, 26, 32))
    m = TX.biohazard_mask(260); bm = Image.fromarray((np.asarray(m) > 0).astype(np.uint8) * 255) if not isinstance(m, Image.Image) else m.convert('L')
    col_ = Image.new('RGB', bm.size, (230, 240, 245)); im.paste(col_, (w // 2 - bm.size[0] // 2, 40), bm)
    f, b = fit_font(d, 'CONTAMINATION DETECTEE', ANTON, w - 80, 44); d.text((w / 2 - (b[2] + b[0]) / 2, h - 82 - b[1]), 'CONTAMINATION DETECTEE', font=f, fill=(255, 70, 60))
    a = np.asarray(im).astype(np.float32) / 255; a[::3] *= .8
    return to_img(a)


def vitals_screen(w=512, h=288, seed=241):
    im = Image.new('RGB', (w, h), (2, 10, 8)); d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for row, (colr, amp) in enumerate((((60, 255, 120), 50), ((255, 220, 60), 22), ((80, 200, 255), 30))):
        y0 = 55 + row * 80; pts = []
        for x in range(10, w - 120, 3):
            ph = (x % 90) / 90; v = 0
            if row == 0: v = -amp if .3 < ph < .34 else (amp * .4 if .34 < ph < .38 else 0)
            else: v = amp * math.sin(x / (14 + row * 6)) * .6
            pts.append((x, y0 + v + rng.normal(0, 1)))
        d.line(pts, fill=colr, width=2)
        d.text((w - 105, y0 - 22), ['FC 112', 'SpO2 84', 'RESP 31'][row], font=TX.font(DJB, 22), fill=colr)
    a = np.asarray(im).astype(np.float32) / 255; a[::3] *= .8
    return to_img(a)
