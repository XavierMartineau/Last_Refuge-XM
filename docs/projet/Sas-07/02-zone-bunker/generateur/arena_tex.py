"""Textures procédurales de l'arène finale (camp militaire abandonné au coucher du soleil)."""
import numpy as np, math, cv2
from PIL import Image, ImageDraw, ImageFilter
import textures as TX
from textures import pnoise, to_img, normal_from_height, mr_img, lerp, col, fit_font, grunge, ANTON, DJB


def _rs(a, w, h): return cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)


def sky_golden(w=3072, h=1536, seed=301):
    """ciel de fin de journée doré, nuages, montagnes + silhouettes de sapins (u=.5 -> -X)"""
    v = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); u = np.ones((h, 1)) * np.linspace(0, 1, w)[None, :]
    elev = (0.5 - v) * math.pi
    def az(c, s): d = np.minimum(abs(u - c), 1 - abs(u - c)); return np.exp(-(d / s) ** 2)
    sun_u = .62; glow = az(sun_u, .16) * 1.0 + .25
    hz = np.where(elev >= 0, np.exp(-np.clip(elev, 0, None) / .35), np.exp(elev / .03))
    top = np.array([.36, .45, .58]); hor = np.array([.98, .82, .58])
    c = top + (hor - top) * hz[..., None] ** .7
    c = c + np.array([.25, .14, .02]) * (hz * glow)[..., None]
    n1 = _rs(pnoise(512, 2.1, seed), w, h // 2); n2 = _rs(pnoise(512, 1.3, seed + 1), w, h // 2)
    cl = np.zeros((h, w), np.float32); cl[:h // 2] = np.clip((n1 * .6 + n2 * .4 - .42) * 2.2, 0, 1)
    cl *= np.clip(1.3 - np.clip(elev, 0, None) / 1.3, 0, 1)
    shade = _rs(pnoise(512, 2.5, seed + 2), w, h // 2); sh = np.zeros((h, w), np.float32); sh[:h // 2] = shade
    cl_col = np.array([.98, .93, .86])[None, None, :] * (.75 + .25 * sh[..., None]) + np.array([.15, .06, -.05]) * (glow * hz)[..., None]
    c = lerp(c, cl_col, cl * .85)
    yy, xx = np.mgrid[0:h, 0:w]; sx, sy = int(sun_u * w), int(.43 * h)
    r2 = (xx - sx) ** 2 + (yy - sy) ** 2
    c += (np.exp(-r2 / (2 * 20.0 ** 2)) * 1.2 + np.exp(-r2 / (2 * 140.0 ** 2)) * .35)[..., None] * np.array([1.0, .9, .7])
    hp = h // 2
    rr = np.arange(h)[:, None]
    for k, (amp, base, colr, beta) in enumerate(((150, 40, (.42, .45, .52), 2.6), (90, 10, (.25, .27, .26), 2.4))):
        ridge = _rs(pnoise(1024, beta, seed + 5 + k)[0:1, :], w, 1)[0]
        ridge = hp - base - (ridge - ridge.min()) / (np.ptp(ridge) + 1e-6) * amp
        m = (rr > ridge[None, :]) & (rr < hp + 60)
        mc = np.array(colr) + np.array([.2, .12, .04]) * (glow * .3)[..., None] * (1 - k)
        c[m] = (c[m] * .25 + mc[m] * .75)
    im = to_img(np.clip(c, 0, 1)); d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for _ in range(900):                                                       # pine silhouettes on the horizon
        x = rng.uniform(0, w); hh = rng.uniform(14, 60); y0 = hp + rng.uniform(-6, 18); ww = hh * .32
        d.polygon([(x, y0 - hh), (x - ww, y0), (x + ww, y0)], fill=(28, 34, 26))
    a = np.asarray(im).astype(np.float32) / 255
    a = lerp(a, np.array([.16, .17, .13]), np.clip((v - .5) * 5, 0, 1) * (rr > hp + 20))
    return to_img(np.clip(a, 0, 1)).filter(ImageFilter.GaussianBlur(.6))


def dirt(n=1024, seed=311):
    h1 = pnoise(n, 2.0, seed); h2 = pnoise(n, .9, seed + 1); peb = (pnoise(n, .4, seed + 2) > .8).astype(np.float32)
    gr = np.clip((pnoise(n, 1.4, seed + 3) - .6) * 3, 0, 1)
    c = lerp(np.ones((n, n, 3)) * col(78, 56, 40), col(118, 88, 62), np.clip(h1 * 1.4 - .3, 0, 1))
    c = lerp(c, col(70, 80, 42), gr * .7); c = lerp(c, col(120, 112, 100), peb * .6)
    hgt = h1 * .6 + peb * .4 + gr * .2
    return to_img(c), mr_img(.93 - peb * .2, np.zeros((n, n))), normal_from_height(hgt, 6.0)


def ruined_plaster(n=1024, seed=321):
    """enduit blanc écaillé, briques apparentes, coulures, graffitis rouges"""
    h = pnoise(n, 2.2, seed); peel = np.clip((pnoise(n, 1.6, seed + 1) - .58) * 6, 0, 1)
    c = np.ones((n, n, 3)) * col(222, 216, 204) * (.9 + .1 * h[..., None])
    br = np.ones((n, n, 3)) * col(150, 82, 64)
    yy, xx = np.mgrid[0:n, 0:n]; mortar = ((yy % 32) < 3) | (((xx + (yy // 32) % 2 * 32) % 64) < 3)
    br[mortar] = col(170, 160, 150)
    c = lerp(c, br, peel)
    streak = np.clip(cv2.blur((pnoise(n, .8, seed + 2) > .8).astype(np.float32), (3, 90)) * 3, 0, 1)
    c = lerp(c, col(110, 100, 86), streak * .55)
    im = to_img(c); d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for _ in range(4):
        x, y = rng.uniform(80, n - 300), rng.uniform(300, n - 120)
        txt = rng.choice(['ZONE 0', 'X', 'HELP', 'NO ENTRY', '1999'])
        f = TX.font(ANTON, int(rng.uniform(50, 90))); d.text((x, y), txt, font=f, fill=(170, 30, 25))
    im = grunge(im, seed, .35, .35)
    return im, mr_img(.9 - peel * .05, np.zeros((n, n))), normal_from_height(h * .4 + peel * .6, 5.0)


def canvas_green(n=512, seed=331):
    w = TX.cloth(n, seed, (86, 128, 64))
    a = np.asarray(w).astype(np.float32) / 255
    dirt_ = np.clip(_rs(pnoise(256, 1.2, seed + 1), n, n) - .45, 0, 1) * 1.3
    a = lerp(a, np.array([.3, .3, .22]), dirt_ * .6)
    return to_img(a)


def planks(n=512, seed=341):
    a = np.zeros((n, n, 3)); rng = np.random.default_rng(seed)
    for k in range(8):
        y0, y1 = k * n // 8, (k + 1) * n // 8
        g = _rs(pnoise(256, 1.0, seed + k), n, y1 - y0); base = np.array([.42, .3, .2]) * rng.uniform(.75, 1.1)
        stripes = (np.sin(np.linspace(0, 60, n))[None, :] * .5 + .5) * .15
        a[y0:y1] = base * (.75 + .35 * g[..., None]) * (1 - stripes[..., None])
        a[y0:y0 + 3] *= .4
    return grunge(to_img(np.clip(a, 0, 1)), seed, .3, .35)


def chainlink(n=512):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = n // 16
    for k in range(-16, 34):
        d.line([(k * s, 0), (k * s + n, n)], fill=(120, 110, 96, 255), width=3)
        d.line([(k * s, n), (k * s + n, 0)], fill=(105, 95, 82, 255), width=3)
    return im


def barbed(w=1024, h=256, seed=351):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(-2, 22):
        cx = k * 52; d.ellipse([cx - 40, 30, cx + 40, h - 30], outline=(95, 85, 75, 255), width=4)
    for x in range(0, w, 26):
        d.line([(x, h // 2 - 8), (x + 10, h // 2 + 8)], fill=(80, 70, 60, 255), width=3)
    return im


def warning_sign(n=512, lines=('ZONE', 'INFECTEE')):
    im = Image.new('RGB', (n, n), (205, 40, 30)); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, n - 11, n - 11], outline=(235, 230, 220), width=14)
    for i, ln in enumerate(lines):
        f, b = fit_font(d, ln, ANTON, n - 80, n * .3); d.text((n / 2 - (b[2] + b[0]) / 2, n * (.22 + i * .34) - b[1]), ln, font=f, fill=(240, 236, 228))
    return grunge(im, 9, .4, .35)


def sky_ember(w=3072, h=1536, seed=341):
    """ciel original : crépuscule rouille enfumé, soleil voilé, colonnes de fumée noire, plaine sans montagnes (u=.5 -> -X)"""
    v = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); u = np.ones((h, 1)) * np.linspace(0, 1, w)[None, :]
    elev = (0.5 - v) * math.pi
    def az(c, s): d = np.minimum(abs(u - c), 1 - abs(u - c)); return np.exp(-(d / s) ** 2)
    sun_u = .30; glow = az(sun_u, .22) + .2
    hz = np.where(elev >= 0, np.exp(-np.clip(elev, 0, None) / .5), np.exp(elev / .03))
    top = np.array([.17, .12, .14]); hor = np.array([.86, .42, .2])
    c = top + (hor - top) * hz[..., None] ** .9 + np.array([.3, .1, .0]) * (hz * glow)[..., None]
    # couche de fumée/brume en bandes
    n1 = _rs(pnoise(512, 1.8, seed), w, h // 2); band = np.zeros((h, w), np.float32); band[:h // 2] = n1
    haze = np.clip((band - .35) * 1.6, 0, 1) * np.clip(1 - np.clip(elev, 0, None) / 1.0, 0, 1)
    c = lerp(c, np.array([.32, .2, .17]), haze * .6)
    yy, xx = np.mgrid[0:h, 0:w]; sx, sy = int(sun_u * w), int(.45 * h); r2 = (xx - sx) ** 2 + (yy - sy) ** 2
    c += (np.exp(-r2 / (2 * 26.0 ** 2)) * .8 + np.exp(-r2 / (2 * 220.0 ** 2)) * .3)[..., None] * np.array([1.0, .55, .25])
    # colonnes de fumée (incendies lointains)
    rng = np.random.default_rng(seed); hp = h // 2
    for _ in range(7):
        cx = rng.uniform(0, w); top_ = hp - rng.uniform(180, 420); drift = rng.uniform(-260, 260)
        t = np.clip((hp - yy) / (hp - top_ + 1e-6), 0, 1)
        px = cx + drift * t ** 1.6; wid = 12 + 140 * t ** 1.2
        d = np.minimum(abs(xx - px), w - abs(xx - px))
        m = np.exp(-(d / wid) ** 2) * (yy < hp + 4) * (yy > top_) * (1 - t ** 3)
        c = lerp(c, np.array([.08, .065, .065]), np.clip(m, 0, 1) * .85)
        fire = np.exp(-((xx - cx) ** 2) / 60.0 - ((yy - hp) ** 2) / 20.0)
        c += fire[..., None] * np.array([1.0, .45, .1]) * 1.2
    rr = np.arange(h)[:, None]
    ridge = hp - 6 - _rs(pnoise(1024, 2.8, seed + 4)[0:1, :], w, 1)[0] * 14             # horizon presque plat (plaine)
    c[(rr > ridge[None, :]) & (rr < hp + 40)] = np.array([.13, .09, .08])
    im = to_img(np.clip(c, 0, 1)); d_ = ImageDraw.Draw(im)
    for _ in range(140):                                                            # silhouettes d'arbres morts / poteaux
        x = rng.uniform(0, w); hh = rng.uniform(10, 46); y0 = hp - 4
        d_.line([(x, y0), (x + rng.uniform(-3, 3), y0 - hh)], fill=(22, 16, 15), width=2)
        for k in range(3): yb = y0 - hh * rng.uniform(.4, .9); d_.line([(x, yb), (x + rng.uniform(-14, 14), yb - rng.uniform(4, 12))], fill=(22, 16, 15), width=1)
    a = np.asarray(im).astype(np.float32) / 255
    a = lerp(a, np.array([.14, .1, .08]), np.clip((v - .5) * 5, 0, 1) * (rr > hp + 20))
    return to_img(np.clip(a, 0, 1)).filter(ImageFilter.GaussianBlur(.7))


def asphalt(n=1024, seed=351):
    """asphalte de piste fissuré + marquages usés"""
    h = pnoise(n, 2.4, seed); g = (np.random.default_rng(seed).random((n, n)) * .12)
    c = np.ones((n, n, 3)) * col(58, 56, 54) * (.85 + .2 * h[..., None] + g[..., None])
    cr = np.zeros((n, n), np.uint8); rng = np.random.default_rng(seed + 1)
    for _ in range(26):
        x, y = rng.uniform(0, n), rng.uniform(0, n); a = rng.uniform(0, 6.28)
        for k in range(40):
            a += rng.normal(0, .5); x2, y2 = x + math.cos(a) * 9, y + math.sin(a) * 9
            cv2.line(cr, (int(x), int(y)), (int(x2), int(y2)), 255, 1); x, y = x2, y2
    crf = cr.astype(np.float32) / 255
    c = lerp(c, col(22, 20, 19), crf * .9)
    patch = np.clip((pnoise(n, 1.1, seed + 2) - .62) * 5, 0, 1); c = lerp(c, col(90, 72, 52), patch * .7)
    return to_img(c), mr_img(.9 - crf * 0 + patch * .03, np.zeros((n, n))), normal_from_height(h * .3 - crf * .7, 4.0)


def hesco(n=512, seed=361):
    """gabion HESCO : toile beige + treillis métallique"""
    w = np.asarray(TX.cloth(n, seed, (170, 150, 112))).astype(np.float32) / 255
    yy, xx = np.mgrid[0:n, 0:n]; grid = ((xx % 64) < 3) | ((yy % 64) < 3)
    w[grid] = np.array([.42, .4, .36])
    dirt_ = np.clip(_rs(pnoise(256, 1.2, seed + 1), n, n) - .4, 0, 1) * 1.4
    w = lerp(w, np.array([.36, .28, .2]), np.clip(dirt_ + (1 - yy / n) * .0, 0, 1) * .6)
    return to_img(np.clip(w, 0, 1))
