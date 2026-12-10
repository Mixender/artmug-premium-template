"""Monster sheets. Outlined, softly shaded style: a dark tinted outline, a light body with one soft shade,
small bright eyes with slit pupils. No pure black or white. All face left."""
import math
from PIL import Image
from ran64 import ell, ring, stroke, poly, rect, shift

INK = '#2b2433'


def _img(size, buf):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    for (x, y), c in buf.items():
        if 0 <= x < size and 0 <= y < size:
            img.putpixel((int(x), int(y)), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return img


def _put(buf, pix, c):
    for p in pix:
        buf[p] = c


def _tone(buf, pix, base, c):
    for p in pix:
        if buf.get(p) == base:
            buf[p] = c


W = '#ffffff'
S = 32   # normal monsters are 32x32, drawn at 2x in the game like the heroes


def vol(buf, shape, pal):
    """Fill a shape as a lit volume. pal = (highlight, base, shade, deep); light comes from the upper left."""
    hi, base, sh, deep = pal
    _put(buf, shape, base)
    _put(buf, shape - shift(shape, -2, -3), sh)
    _put(buf, shape - shift(shape, -1, -1), deep)
    _put(buf, shape - shift(shape, 1, 2), hi)


def _lighten(c, k=0.5):
    return '#' + ''.join('%02x' % round(int(c[i:i + 2], 16) + (255 - int(c[i:i + 2], 16)) * k) for i in (1, 3, 5))


GLOW = '#f2c230'   # default eye colour when a monster has no accent of its own


def glare(buf, x, y, col, s=1, brow=True):
    """Small bright eye with a dark slit pupil, cat-like. A short brow line keeps the scowl. s mirrors the brow."""
    if col == W:
        col = GLOW
    _put(buf, rect(x, y, x + 2, y + 2), col)
    _put(buf, rect(x + 1, y, x + 1, y + 2), INK)
    if brow:
        _put(buf, stroke((x - 1, y - 2 + (0 if s > 0 else 1)), (x + 3, y - 2 + (1 if s > 0 else 0)), 0.5), INK)


def _darken(c, k=0.35):
    return '#' + ''.join('%02x' % round(int(c[i:i + 2], 16) * (1 - k)) for i in (1, 3, 5))


def styled(make, pal, line=None, soften=True):
    """Repaint a monster in the outlined, softly shaded style: a dark tinted outline around the whole
    silhouette (never pure black), a light body with one soft shade and a small highlight, and inner
    lines in the outline colour. pal = (highlight, base, shade, deep)."""
    hi, base, sh, deep = pal
    line = line or _darken(deep, 0.4)
    table = {INK: line, W: hi}
    if soften:
        table[deep] = sh                  # the darkest body tone merges into the shade so volumes stay soft
    rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    table = {rgb(k): rgb(v) for k, v in table.items()}
    edge = rgb(line)
    out = []
    for fr in make():
        fr = fr.copy(); px = fr.load(); w, h = fr.size
        solid = {(x, y) for y in range(h) for x in range(w) if px[x, y][3]}
        for (x, y) in solid:
            if px[x, y] in table:
                px[x, y] = table[px[x, y]]
        for (x, y) in solid:              # outline: every empty pixel that touches the body
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (x + dx, y + dy)
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in solid:
                    px[p] = edge
        out.append(fr)
    return out


def flat(make, pal, extra=()):
    return styled(make, pal)


def flat_boss(make, base, line):
    return styled(make, (_lighten(base, 0.55), base, base, line), line=_darken(line, 0.3), soften=False)


def fangs(buf, x0, x1, y, h=2, col=INK):
    """Open mouth with a row of teeth."""
    _put(buf, rect(x0, y, x1, y + h), col)
    for x in range(x0, x1 + 1, 2):
        buf[(x, y)] = W
    for x in range(x0 + 1, x1 + 1, 4):
        buf[(x, y + h)] = W


def slime(pal=('#d6f7e2', '#7fd9a3', '#4fae7c', '#2f7d58'), core='#2f7d58', drip=False):
    """Slime: a wobbling dome with a dark nucleus, bubbles and a toothy grin. `drip` adds a spiked crown."""
    out = []
    for f, (rx, ry) in enumerate([(12, 9), (13, 8), (12, 9), (11, 10)]):
        buf = {}
        cy = 30 - ry
        body = (ell(16, cy, rx, ry) & rect(0, 0, 31, 30)) | rect(16 - rx - 1, 29, 16 + rx + 1, 30) | ell(16 - rx, 29, 2.5, 1.5) | ell(16 + rx - 1, 29, 3, 1.5)
        if drip:
            top = cy - ry
            for sx, h in ((9, 3), (13, 6), (17, 7), (21, 5), (24, 2)):
                body |= poly([(sx - 2, top + 5), (sx, top - h + (f % 2)), (sx + 2, top + 5)])
        vol(buf, body, pal)
        nuc = ell(20, cy + 2, 3.5, 3)                                  # nucleus seen through the jelly
        _put(buf, nuc, core); buf[(19, cy + 1)] = pal[0]
        for bx, by in ((24, cy - 2 - f % 2), (22, cy + 6), (12, cy - ry + 3)):   # bubbles
            buf[(bx, by)] = pal[0]
        _put(buf, rect(9, cy - ry + 3, 11, cy - ry + 3) | rect(8, cy - ry + 4, 8, cy - ry + 5), W)   # gloss
        glare(buf, 6, cy - 2, W, 1); glare(buf, 12, cy - 2, W, -1)
        fangs(buf, 6, 14, cy + 3, 1 + f % 2)
        _put(buf, {(5, cy + 6 + f % 2), (5, cy + 7 + f % 2)}, pal[0])    # drool
        out.append(_img(S, buf))
    return out


def beetle(pal=('#d9d0ff', '#a08be8', '#6f5cc0', '#4a3d8a'), eye='#ffd166', horn=True, spots=False):
    """Beetle: armoured wing cases, jointed legs and either a forked horn or a spotted shell."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        bob = f % 2
        for k, lx in enumerate((12, 18, 24)):                           # jointed legs, alternating
            up = (k + f) % 2
            knee = (lx - 2, 26 - up)
            _put(buf, stroke((lx, 22), knee, 0.6) | stroke(knee, (lx - 3 + up * 2, 30 - up), 0.5), deep)
        shell = ell(20, 17 + bob, 10, 8)
        vol(buf, shell, pal)
        _put(buf, stroke((20, 9 + bob), (20, 25 + bob), 0.5), deep)      # wing-case seam
        for rx_ in (4, 7):
            _put(buf, {(x, y) for (x, y) in ring(20, 17 + bob, rx_, 7, 0.9) if x > 21 and y > 12 + bob} & shell, sh)
        _put(buf, rect(14, 11 + bob, 16, 11 + bob) | rect(13, 12 + bob, 13, 13 + bob), W)
        if spots:
            for sx, sy in ((16, 14), (24, 13), (25, 19), (17, 20), (21, 23)):
                _put(buf, ell(sx, sy + bob, 1.6, 1.6) & shell, INK)
        thorax = ell(10, 19 + bob, 5.5, 5.5)
        vol(buf, thorax, (base, sh, deep, INK))
        head = ell(5, 21 + bob, 3.5, 3.5)
        _put(buf, head, deep)
        _put(buf, rect(4, 20 + bob, 5, 21 + bob), eye); buf[(4, 20 + bob)] = W
        _put(buf, stroke((3, 23 + bob), (1, 26 + bob - f % 2), 0.5) | stroke((5, 24 + bob), (4, 27 + bob), 0.5), INK)   # mandibles
        if horn:
            _put(buf, poly([(7, 18 + bob), (3, 8 + bob), (1, 8 + bob), (3, 13 + bob), (5, 19 + bob)]), sh)
            _put(buf, stroke((2, 9 + bob), (0, 6 + bob), 0.6) | stroke((3, 8 + bob), (5, 5 + bob), 0.6), sh)
            _put(buf, stroke((3, 9 + bob), (5, 16 + bob), 0.5), hi)
        else:
            _put(buf, stroke((5, 18 + bob), (2, 12 + bob - f % 2), 0.5) | stroke((7, 17 + bob), (7, 11 + bob), 0.5), deep)
            buf[(2, 11 + bob - f % 2)] = eye; buf[(7, 10 + bob)] = eye
        out.append(_img(S, buf))
    return out


def glitch(pal=('#c8f5f6', '#63d2d6', '#3a9aa8', '#226a78'), accent='#ff6fb0', hollow=False):
    """Glitch block: a hovering cube with lit top and side faces whose slices tear sideways, shedding fragments."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, 0, 1][f]
        _put(buf, poly([(6, 9), (10, 5), (26, 5), (22, 9)]), hi)                         # top face
        _put(buf, poly([(22, 9), (26, 5), (26, 22), (22, 26)]), sh)                      # side face
        _put(buf, rect(6, 9, 22, 26), base)
        for y in range(11, 26, 3):                                                       # scanlines
            _tone(buf, rect(6, y, 22, y), base, sh)
        _put(buf, rect(6, 26, 22, 26) | rect(22, 9, 22, 26), deep)
        if hollow:
            _put(buf, rect(9, 12, 19, 23), INK)
            _put(buf, rect(10, 15, 12, 17) | rect(15, 15, 17, 17), accent)
            buf[(10, 15)] = W; buf[(15, 15)] = W
            _put(buf, rect(11, 20, 12, 20) | rect(14, 20, 16, 20), accent)
        else:
            _put(buf, rect(9, 13, 11, 17) | rect(15, 13, 17, 17), INK)
            buf[(9, 13)] = accent; buf[(15, 13)] = accent
            _put(buf, {(8 + k, 21 + (k % 2)) for k in range(11)}, INK)
        bands = {0: [], 1: [((11, 13), 3)], 2: [((19, 21), -3), ((7, 8), 2)], 3: [((15, 16), 2)]}[f]
        moved = {}
        for (x, y), c in buf.items():
            dx = sum(d for (y0, y1), d in bands if y0 <= y <= y1)
            moved[(x + dx, y + bob)] = c
            if dx:                                                                       # colour fringe on torn slices
                moved.setdefault((x + dx + (2 if dx > 0 else -2), y + bob), accent if x % 2 else hi)
        buf = moved
        for k, (x, y) in enumerate([[(28, 9), (2, 20), (29, 18)], [(29, 14), (3, 10), (1, 24)], [(28, 21), (2, 15), (30, 7)], [(29, 11), (3, 24), (0, 13)]][f]):
            _put(buf, rect(x, y + bob, x + 1, y + 1 + bob), accent if k == 0 else base)
        _put(buf, rect(9, 29, 21, 29), '#1c1b2e')                                        # shadow under the hover
        out.append(_img(S, buf))
    return out


def ghost(pal=('#ffffff', '#e6e3ff', '#a9a4dc', '#6f6aa8'), glow='#7fe0ff', angry=False):
    """Ghost: a hooded shade with a tattered hem, a hollow glowing face and clawed arms reaching forward."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, -2, -1][f]
        body = ell(17, 13 + bob, 9, 9) | rect(8, 13 + bob, 26, 23 + bob)
        for x in range(8, 27):                                           # tattered hem
            body |= rect(x, 23 + bob, x, 24 + bob + ((x * 3 + f * 2) % 5))
        if angry:
            body |= poly([(10, 8 + bob), (8, 1 + bob), (14, 5 + bob)]) | poly([(20, 5 + bob), (26, 1 + bob), (24, 8 + bob)])
        vol(buf, body, pal)
        _put(buf, ell(14, 14 + bob, 6, 6.5), deep)                       # hollow of the hood
        _put(buf, ell(15, 15 + bob, 5, 5.5), INK)
        for ex in (11, 16):
            _put(buf, rect(ex, 13 + bob, ex + 1, 15 + bob), glow); buf[(ex, 13 + bob)] = W
        if angry:
            _put(buf, stroke((10, 11 + bob), (13, 12 + bob), 0.5) | stroke((18, 11 + bob), (15, 12 + bob), 0.5), glow)
        _put(buf, rect(12, 18 + bob, 16, 18 + bob + f % 2), glow if angry else deep)
        for ay, lift in ((17, f % 2), (20, (f + 1) % 2)):                # clawed arms
            _put(buf, stroke((8, ay + bob), (3, ay - 2 + bob - lift), 1.0, 0.7), base)
            _put(buf, {(1, ay - 3 + bob - lift), (2, ay - 1 + bob - lift), (1, ay - 1 + bob - lift)}, hi)
        for k in range(3):                                               # wisps trailing behind
            buf[(28 + k, 20 + bob + (k + f) % 3)] = sh
        out.append(_img(S, buf))
    return out


def bat(pal=('#9aa0e0', '#5a5f9e', '#3b3f73', '#24274d'), eye='#ffd166', ears=False):
    """Bat: scalloped membrane wings with finger bones, big ears, fangs and burning eyes."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, 0, 1][f]
        w = [-6, -1, 5, 0][f]
        for s in (1, -1):
            root = (16 + s * 3, 14 + bob)
            tip = (16 + s * 14, 9 + bob + w)
            pts = [root, tip, (16 + s * 12, 17 + bob + w * 0.6), (16 + s * 10, 13 + bob + w * 0.5), (16 + s * 8, 19 + bob + w * 0.3), (16 + s * 6, 15 + bob + w * 0.2), (16 + s * 4, 20 + bob)]
            _put(buf, poly(pts), sh if s < 0 else deep)
            for p in (tip, pts[3], pts[5]):                              # finger bones
                _put(buf, stroke(root, p, 0.5), base)
            buf[(round(tip[0]), round(tip[1]))] = hi
        body = ell(16, 17 + bob, 4.5, 5.5)
        vol(buf, body, pal)
        head = ell(16, 11 + bob, 4.5, 4)
        vol(buf, head, pal)
        eh = 7 if ears else 4
        for s in (-1, 1):
            _put(buf, poly([(16 + s * 2, 9 + bob), (16 + s * 5, 9 - eh + bob), (16 + s * 5, 11 + bob)]), base)
            buf[(16 + s * 4, 9 - eh + 3 + bob)] = eye if ears else sh
        _put(buf, rect(13, 10 + bob, 14, 11 + bob) | rect(17, 10 + bob, 18, 11 + bob), eye)
        buf[(13, 10 + bob)] = W; buf[(17, 10 + bob)] = W
        _put(buf, rect(14, 13 + bob, 18, 13 + bob), INK)
        buf[(14, 14 + bob)] = W; buf[(18, 14 + bob)] = W                  # fangs
        _put(buf, {(14, 23 + bob), (18, 23 + bob)}, deep)
        out.append(_img(S, buf))
    return out


def mushroom(pal=('#ff9aa8', '#e2586c', '#a83a52', '#6e2440'), stem=('#fff7e6', '#f3e6d0', '#c9b499'), tall=False, spore='#ffd166'):
    """Mushroom: spotted cap over dark gills, a scowling stem with stubby arms, spores drifting off."""
    out = []
    for f in range(4):
        buf = {}
        bob = [0, 1, 0, -1][f]
        top = 3 if tall else 7
        rim = top + (11 if tall else 8) + bob                              # y of the cap's underside
        st = ell(16, 22, 5.5, 7) | rect(11, 22, 21, 28)
        _put(buf, st, stem[1])
        _put(buf, st - shift(st, -2, 0), stem[2])
        _put(buf, st - shift(st, 1, 0), stem[0])
        _put(buf, rect(9 + f % 2, 28, 13 + f % 2, 30) | rect(18 - f % 2, 28, 22 - f % 2, 30), stem[2])
        _put(buf, stroke((11, 22), (7, 24 - f % 2), 0.7) | stroke((21, 22), (25, 24 - (f + 1) % 2), 0.7), stem[1])
        cap = ell(16, rim, 13, rim - top) & rect(0, 0, 31, rim)
        vol(buf, cap, pal)
        _put(buf, rect(4, rim, 28, rim), pal[3])                           # gills
        for x in range(5, 28, 2):
            buf[(x, rim + 1)] = pal[3] if x % 4 == 1 else stem[2]
        for sx, sy, r in ((8, rim - 3, 1.8), (15, top + 3, 2.6), (23, rim - 4, 2.0), (20, rim - 1, 1.2)):
            sp = ell(sx, sy + 0, r, r * 0.8) & cap
            _put(buf, sp, W); _put(buf, sp - shift(sp, -1, -1), '#e6dcd0')
        glare(buf, 12, 21, W, 1); glare(buf, 17, 21, W, -1)
        _put(buf, {(14, 26), (15, 25), (16, 25), (17, 26)}, INK)           # frown
        for k in range(3):                                                # spores
            buf[(3 + k * 12 + (f * 2) % 5, 2 + (k * 5 + f * 3) % 9)] = spore
        out.append(_img(S, buf))
    return out


def eye(pal=('#ffd3e2', '#f2a7c3', '#c9708f', '#8f4763'), iris=('#8fd3ff', '#3aa0d8', '#1f5f96'), slit=False):
    """Floating eyeball: bloodshot, with a ringed iris that tracks, a heavy lashed lid and trailing nerves."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, -2, -1][f]
        cy = 14 + bob
        for k, x in enumerate((10, 14, 18, 22)):                         # nerves
            sway = [1, 0, -1, 0][(f + k) % 4]
            _put(buf, stroke((x, cy + 8), (x + sway, cy + 12), 0.9, 0.6) | stroke((x + sway, cy + 12), (x - sway, 30), 0.5), sh if k % 2 else deep)
        ball = ell(16, cy, 10, 10)
        vol(buf, ball, (W, W, '#cfd3ea', '#9aa0c4'))
        if f == 3:                                                        # blink
            vol(buf, ball, pal)
            _put(buf, rect(7, cy, 24, cy), INK)
            for x in range(8, 24, 3):
                buf[(x, cy + 1)] = deep
        else:
            for vx, vy, tx_, ty in ((25, cy - 3, 20, cy - 1), (24, cy + 5, 20, cy + 3), (21, cy + 8, 18, cy + 6)):   # veins
                _put(buf, stroke((vx, vy), (tx_, ty), 0.5) & ball, '#e8505f')
            px_ = [11, 10, 11][f]
            _put(buf, ell(px_, cy, 5, 5) & ball, iris[2])
            _put(buf, ell(px_, cy, 4, 4) & ball, iris[1])
            _put(buf, ell(px_ - 1, cy - 1, 2.5, 2.5) & ball, iris[0])
            _put(buf, rect(px_ - 1, cy - 4, px_, cy + 4) if slit else ell(px_, cy, 2.2, 2.2), INK)
            _put(buf, rect(px_ + 1, cy - 3, px_ + 2, cy - 2), W)
            lid = ball & rect(0, 0, 31, cy - 5)
            vol(buf, lid, pal)
            _put(buf, ball & rect(0, cy - 4, 31, cy - 4), deep)
        for lx in (9, 13, 18, 22):                                       # lashes
            _put(buf, stroke((lx, cy - 9), (lx - 2, cy - 12), 0.5), deep)
        out.append(_img(S, buf))
    return out


def spike(pal=('#d5daf0', '#9aa3c7', '#676f96', '#3f4566'), tip=W, eye='#ff5f7a', n=8):
    """Spike ball: a rolling iron mine with shaded blades, rivets and a glowing visor."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        hop = [0, -2, 0, 0][f]
        c = (16, 17 + hop)
        for k in range(n):
            a = 2 * math.pi * (k + f / 4) / n
            p0 = (c[0] + math.cos(a - 0.28) * 7, c[1] + math.sin(a - 0.28) * 7)
            p1 = (c[0] + math.cos(a + 0.28) * 7, c[1] + math.sin(a + 0.28) * 7)
            t = (c[0] + math.cos(a) * 13.5, c[1] + math.sin(a) * 13.5)
            _put(buf, poly([p0, t, p1]) | stroke(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), t, 0.6), sh)
            _put(buf, stroke(p0, t, 0.5), hi if math.sin(a) < 0.3 else deep)
            buf[(round(t[0]), round(t[1]))] = tip
        body = ell(c[0], c[1], 8.5, 8.5)
        vol(buf, body, pal)
        for k in range(6):                                               # rivets
            a = 2 * math.pi * (k + f / 4) / 6
            buf[(round(c[0] + math.cos(a) * 6.5), round(c[1] + math.sin(a) * 6.5))] = hi
        _put(buf, rect(9, c[1] - 3, 20, c[1] + 1), INK)                   # visor
        _put(buf, {(10, c[1] - 2), (11, c[1] - 1), (12, c[1] - 1), (12, c[1]), (16, c[1] - 1), (17, c[1] - 1), (18, c[1] - 2), (16, c[1])}, eye)
        _put(buf, rect(11, c[1] + 4, 18, c[1] + 5), deep)                 # grille
        for x in range(12, 18, 2):
            buf[(x, c[1] + 4)] = hi
        out.append(_img(S, buf))
    return out


def crab(pal=('#ffd0a0', '#f29c50', '#bf6a2c', '#7d4016'), square=False):
    """Bracket crab: ridged shell, stalked eyes and oversized pincers shaped like { } or [ ] that snap."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        bob = f % 2
        snap = 1 if f in (1, 2) else 0
        for k, lx in enumerate((8, 11, 21, 24)):                         # legs
            s = -1 if lx < 16 else 1
            knee = (lx + s * 3, 24 - (k + f) % 2)
            _put(buf, stroke((lx, 23), knee, 0.6) | stroke(knee, (lx + s * 4, 30 - (k + f) % 2), 0.5), deep)
        shell = ell(16, 21 + bob, 10, 6.5)
        vol(buf, shell, pal)
        for r in (4, 7):                                                 # shell ridges
            _put(buf, {(x, y) for (x, y) in ring(16, 23 + bob, r + 2, r, 0.9) if y < 21 + bob} & shell, sh)
        for sx in (10, 16, 22):
            buf[(sx, 15 + bob + (0 if sx == 16 else 1))] = hi
        for s, cx in ((-1, 5), (1, 27)):                                 # pincers
            cy = 9 + bob - snap
            _put(buf, stroke((16 + s * 8, 18 + bob), (cx, cy + 5), 1.2, 0.9), sh)
            if square:
                claw = rect(cx - 3, cy - 5, cx + 3, cy + 4) - rect(cx - 1 - (s > 0) * 2, cy - 3 + snap, cx + 3 - (s > 0) * 2, cy + 2 - snap)
            else:
                claw = (ell(cx, cy, 4.5, 5) - ell(cx - s * 1.5, cy, 2.5, 3.2 - snap)) - rect(cx - 5 if s > 0 else cx, cy - 1 + snap, cx if s > 0 else cx + 5, cy + 1 - snap)
                claw |= {(cx + s * 5, cy), (cx + s * 5, cy - 1)}
            vol(buf, claw, pal)
        for ex in (12, 19):                                              # eye stalks
            _put(buf, rect(ex, 11 + bob, ex, 15 + bob), sh)
            _put(buf, rect(ex - 1, 8 + bob, ex + 1, 11 + bob), W)
            _put(buf, rect(ex - 1, 9 + bob, ex - 1, 10 + bob), INK)
        _put(buf, rect(13, 23 + bob, 18, 23 + bob), INK)
        buf[(14, 24 + bob)] = W; buf[(17, 24 + bob)] = W
        buf[(2 + f, 3 + (f * 3) % 4)] = hi                                 # bubble
        out.append(_img(S, buf))
    return out


def worm(pal=('#ffc3d6', '#f58fb0', '#c4617f', '#8a3d58'), accent='#ffd166', spiky=False):
    """Loop worm: armoured segments rippling in a wave behind a mandibled head."""
    hi, base, sh, deep = pal
    out = []
    for f in range(4):
        buf = {}
        for k in range(6, -1, -1):                                       # tail first, head last
            x = 7 + k * 3.6
            y = 23 + math.sin((k + f) * math.pi / 2) * 2.5
            r = 5.0 if k == 0 else 4.2 - k * 0.35
            seg = ell(x, y, r, r)
            vol(buf, seg, pal if k % 2 == 0 else (base, sh, deep, deep))
            if k:
                _put(buf, stroke((x - 1, y - r + 1), (x + 1, y - r + 1), 0.5), hi)   # plate glint
                if spiky:
                    _put(buf, poly([(x - 1, y - r), (x, y - r - 4), (x + 1, y - r)]), accent)
            else:
                _put(buf, rect(round(x) - 3, round(y) - 2, round(x) - 2, round(y)), accent)
                buf[(round(x) - 3, round(y) - 2)] = W
                _put(buf, stroke((x - 3, y + 2), (x - 7, y + 4 - f % 2), 0.6) | stroke((x - 2, y + 3), (x - 5, y + 7 - (f + 1) % 2), 0.6), accent)   # mandibles
                _put(buf, stroke((x - 1, y - 4), (x - 4, y - 9), 0.5) | stroke((x + 1, y - 4), (x + 1, y - 9), 0.5), deep)
                buf[(round(x) - 4, round(y) - 10)] = accent; buf[(round(x) + 1, round(y) - 10)] = accent
        out.append(_img(S, buf))
    return out


def boss():
    """보스: horned brute, heaving as it stands."""
    A, B, D, G, Gd = '#e2586c', '#a83a52', '#6e2440', '#f7c93e', '#c98a1a'
    out = []
    for f in range(4):
        buf = {}
        bob = [0, 1, 0, -1][f]
        _put(buf, rect(13, 39, 19, 42) | rect(27, 39, 33, 42), D)                       # feet
        _put(buf, poly([(11, 14 + bob), (6, 3 + bob), (16, 10 + bob)]), G)                # horns
        _put(buf, poly([(33, 10 + bob), (40, 2 + bob), (36, 14 + bob)]), Gd)
        _put(buf, poly([(11, 14 + bob), (8, 8 + bob), (13, 12 + bob)]), Gd)
        body = ell(23, 25 + bob, 16, 15 - bob * 0.5)
        _put(buf, body, A)
        _tone(buf, body - shift(body, -2, -5), A, B)
        _put(buf, ell(18, 14 + bob, 4, 2.5), '#f08a98')                                  # brow highlight
        arm = ell(6, 28 + bob * 2, 4, 5)                                                 # reaching claw
        _put(buf, arm, A); _tone(buf, arm - shift(arm, 0, -2), A, B)
        _put(buf, {(2, 31 + bob * 2), (4, 33 + bob * 2), (7, 33 + bob * 2)}, '#ffffff')
        _put(buf, ell(40, 29 + bob, 3.5, 5), B)
        for ex in (13, 24):                                                              # angry eyes
            _put(buf, rect(ex, 19 + bob, ex + 5, 23 + bob), '#ffffff')
            _put(buf, rect(ex + 1, 20 + bob, ex + 2, 23 + bob), INK)
            _put(buf, poly([(ex - 1, 17 + bob), (ex + 6, 19 + bob), (ex + 6, 20 + bob), (ex - 1, 19 + bob)]) if ex == 13 else
                 poly([(ex - 1, 19 + bob), (ex + 6, 17 + bob), (ex + 6, 19 + bob), (ex - 1, 20 + bob)]), D)
        open_ = 4 + (1 if f in (1, 2) else 0)
        _put(buf, rect(11, 28 + bob, 30, 28 + bob + open_), D)                            # mouth
        for x in range(11, 31):
            if (x - 11) % 4 < 2:
                buf[(x, 28 + bob)] = '#ffffff'; buf[(x, 29 + bob)] = '#ffffff'
            else:
                buf[(x, 28 + bob + open_)] = '#ffffff'
        out.append(_img(44, buf))
    return out


def boss_semicolon():
    """사라진 세미콜론: a huge floating semicolon, dot and comma drifting apart and together."""
    A, B, H = '#c9b8ff', '#8f7ad6', '#f1ecff'
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, -2, -1][f]
        gap = [0, 1, 2, 1][f]
        dot = ell(21, 11 + bob - gap, 8.5, 8.5)
        tail = ell(21, 29 + bob, 9.5, 8.5) | poly([(25, 33 + bob), (31, 30 + bob), (24, 42 + bob), (15, 43 + bob), (19, 36 + bob)])
        for shape in (dot, tail):
            _put(buf, shape, A)
            _tone(buf, shape - shift(shape, -2, -3), A, B)
        _put(buf, rect(16, 5 + bob - gap, 18, 6 + bob - gap), H)
        for ex in (14, 21):                                      # glaring eyes on the dot
            _put(buf, rect(ex, 10 + bob - gap, ex + 3, 13 + bob - gap), '#ffffff')
            _put(buf, rect(ex, 11 + bob - gap, ex + 1, 13 + bob - gap), INK)
        _put(buf, stroke((13, 8 + bob - gap), (18, 10 + bob - gap), 0.5) | stroke((26, 8 + bob - gap), (21, 10 + bob - gap), 0.5), INK)
        _put(buf, rect(14, 29 + bob, 24, 30 + bob + (f % 2)), INK)      # mouth on the comma
        for x in range(14, 25, 3):
            buf[(x, 29 + bob)] = '#ffffff'
        out.append(_img(44, buf))
    return out


def boss_loop():
    """무한 루프: a serpent biting its own tail, scales circling forever."""
    A, B, D = '#58c9a0', '#2f8a72', '#1d5a4c'
    out = []
    for f in range(4):
        buf = {}
        for (x, y) in ring(23, 23, 18, 16, 6):
            a = math.atan2(y - 23, x - 23)
            band = int((a / (2 * math.pi) * 12 + f * 0.5) % 2)
            buf[(x, y)] = A if band else B
        inner = ring(23, 23, 13.5, 11.5, 1.5)
        _tone(buf, inner, A, D); _tone(buf, inner, B, D)
        head = ell(7, 24, 7, 7.5)
        _put(buf, head, A)
        _tone(buf, head - shift(head, 0, -3), A, B)
        _put(buf, rect(3, 20, 7, 23), '#ffffff'); _put(buf, rect(3, 21, 4, 23), INK)
        _put(buf, stroke((2, 18), (8, 20), 0.5), INK)
        _put(buf, rect(4, 28, 12, 28 + (f % 2)), INK)             # jaw clamped on the tail
        buf[(5, 29 + f % 2)] = '#ffffff'; buf[(9, 29 + f % 2)] = '#ffffff'
        _put(buf, poly([(9, 16), (11, 11), (13, 17)]) | poly([(4, 17), (3, 12), (7, 16)]), D)   # crest
        out.append(_img(44, buf))
    return out


def boss_font():
    """깨진 폰트: a cracked slab-serif letter A whose rows keep slipping out of place."""
    A, B, H = '#f3e6d0', '#b9a888', '#ff6fb0'
    out = []
    letter = (poly([(22, 3), (40, 40), (31, 40), (28, 32), (16, 32), (13, 40), (4, 40)]) - poly([(22, 13), (26, 26), (18, 26)])) | rect(2, 40, 16, 42) | rect(28, 40, 42, 42) | rect(18, 2, 26, 4)
    for f in range(4):
        buf = {}
        for (x, y) in letter:
            slip = {0: 0, 1: (3 if 8 <= y <= 11 else 0), 2: (-3 if 34 <= y <= 37 else 0), 3: (2 if 18 <= y <= 20 else 0)}[f]
            buf[(x + slip, y)] = B if x > 24 + (y - 3) * 0.2 else A
        crack = [(22, 4), (20, 8), (23, 11), (21, 14)]
        for p0, p1 in zip(crack, crack[1:]):
            _put(buf, stroke(p0, p1, 0.5), INK)
        for ex in (16, 24):                                      # eyes on the crossbar
            _put(buf, rect(ex, 27, ex + 3, 30), INK)
            buf[(ex, 28)] = H
        _put(buf, {(19, 31), (20, 31), (21, 30), (22, 31), (23, 31)}, INK)
        for (x, y) in [[(41, 9), (3, 30)], [(43, 20), (2, 12)], [(40, 30), (1, 22)], [(42, 14), (3, 36)]][f]:
            buf[(x, y)] = H; buf[(x + 1, y)] = A
        out.append(_img(44, buf))
    return out


def boss_clock():
    """마감 전날: a furious alarm clock one minute to midnight, bells rattling."""
    A, B, F, Fd, G, Gd = '#e8505f', '#a8303f', '#f7efe0', '#cdbfa3', '#f7c93e', '#c98a1a'
    out = []
    for f in range(4):
        buf = {}
        sh = [-1, 1, -1, 1][f]                                   # shake
        _put(buf, rect(13 + sh, 38, 17 + sh, 42) | rect(27 + sh, 38, 31 + sh, 42), B)
        for bx, c in ((11, G), (33, Gd)):                        # bells
            bell = ell(bx + sh * 2, 8, 6, 4.5)
            _put(buf, bell, c)
        _put(buf, rect(21 + sh, 3, 23 + sh, 9), Gd)
        _put(buf, rect(19 + sh * 3, 2, 25 + sh * 3, 4), G)        # hammer
        body = ell(22 + sh, 25, 16, 15)
        _put(buf, body, A)
        _tone(buf, body - shift(body, -2, -4), A, B)
        face = ell(22 + sh, 25, 12, 11.5)
        _put(buf, face, F)
        _tone(buf, face - shift(face, -1, -3), F, Fd)
        c = (22 + sh, 26)
        ang = -math.pi / 2 - 0.12 + f * 0.03                     # minute hand creeping to twelve
        _put(buf, stroke(c, (c[0] + math.cos(ang) * 9, c[1] + math.sin(ang) * 9), 0.6), INK)
        _put(buf, stroke(c, (c[0] - 1, c[1] - 6), 0.9), B)
        for ex in (15 + sh, 25 + sh):
            _put(buf, rect(ex, 21, ex + 3, 23), INK)
            buf[(ex, 21)] = '#ffffff'
        _put(buf, stroke((13 + sh, 18), (19 + sh, 20), 0.5) | stroke((31 + sh, 18), (25 + sh, 20), 0.5), INK)
        _put(buf, {(16 + sh + k, 31 + (k % 2)) for k in range(12)}, INK)
        out.append(_img(44, buf))
    return out


def boss_merge():
    """병합 충돌: two halves that refuse to merge, heads snapping at each other across a jagged seam."""
    R, Rd, U, Ud = '#e8505f', '#a8303f', '#5b8fe8', '#3a62b0'
    out = []
    for f in range(4):
        buf = {}
        bob = [0, 1, 0, -1][f]
        _put(buf, rect(11, 39, 17, 42), Rd); _put(buf, rect(27, 39, 33, 42), Ud)
        body = ell(22, 28, 17, 12.5)
        for (x, y) in body:
            buf[(x, y)] = R if x < 22 + ((y // 3) % 2) * 2 - 1 else U
        _tone(buf, body - shift(body, 0, -4), R, Rd); _tone(buf, body - shift(body, 0, -4), U, Ud)
        for y in range(17, 41):                                  # jagged seam
            buf[(21 + ((y // 3) % 2) * 2, y)] = '#ffffff'
        for cx, c, d, b2, s in ((11, R, Rd, bob, 1), (33, U, Ud, -bob, -1)):
            head = ell(cx, 13 + b2, 8.5, 8)
            _put(buf, head, c)
            _tone(buf, head - shift(head, 0, -3), c, d)
            ex = cx + s * 2
            _put(buf, rect(ex - 1, 10 + b2, ex + 2, 13 + b2), '#ffffff')
            _put(buf, rect(ex + (1 if s > 0 else -1), 11 + b2, ex + (2 if s > 0 else 0), 13 + b2), INK)
            _put(buf, stroke((ex - 2 * s, 7 + b2), (ex + 3 * s, 9 + b2), 0.5), INK)
            for k in range(3):                                   # <<< and >>> marks
                mx = cx - 4 + k * 3
                _put(buf, {(mx + (1 if s > 0 else 0), 16 + b2), (mx + (0 if s > 0 else 1), 17 + b2), (mx + (1 if s > 0 else 0), 18 + b2)}, '#ffffff')
        out.append(_img(44, buf))
    return out


def mega_dragon():
    """커널 패닉 드래곤: the great boss met every 30 stages. A horned void dragon with spread wings, a burning
    core in its chest, glowing spines and a jaw that opens to breathe. 64x64, 6 frames, facing left."""
    body = ('#7a62c0', '#3f2d66', '#261a45', '#120c24')
    plate = ('#c9b8ff', '#8a6fd0', '#5a4696', '#3a2a66')
    horn = ('#fff1a8', '#f7c93e', '#c98a1a', '#7d5512')
    glow, glow_l, cy_ = '#ff4f9a', '#ffc3dd', '#7fe0ff'
    out = []
    for f in range(6):
        buf = {}
        t = f / 6
        br = math.sin(2 * math.pi * t)
        bob = round(br)
        w = round(math.sin(2 * math.pi * t - 0.6) * 6)                   # wing beat
        jaw = [1, 1, 3, 4, 3, 1][f]
        pulse = [0, 1, 2, 1, 0, 0][f]

        def wing(ox, oy, pal, bone):
            root = (40 + ox, 27 + oy + bob)
            tips = [(52 + ox, 3 + oy + w), (63 + ox, 12 + oy + w), (63 + ox, 30 + oy + w * 0.5)]
            pts = [root, tips[0], (54 + ox, 14 + oy + w * 0.8), tips[1], (57 + ox, 25 + oy + w * 0.6), tips[2], (52 + ox, 34 + oy + w * 0.3), (46 + ox, 37 + oy)]
            mem = poly(pts)
            _put(buf, mem, pal[2]); _put(buf, mem - shift(mem, 0, -3), pal[3])
            for tp in tips + [pts[6]]:
                _put(buf, stroke(root, tp, 1.0, 0.5), bone)
                buf[(round(tp[0]), round(tp[1]))] = glow
            for k in range(3):                                           # torn holes glowing through
                buf[(50 + ox + k * 3, 20 + oy + round(w * 0.6) + k * 2)] = glow if (k + f) % 2 else pal[3]

        wing(5, -3, ('#000', '#000', '#1c1436', '#0d0920'), '#2e2152')   # far wing
        # tail with spikes and a burning tip
        sway = round(math.sin(2 * math.pi * t + 1) * 3)
        tail = stroke((44, 50 + bob), (55, 56), 5, 3.2) | stroke((55, 56), (62, 46 + sway), 3.2, 1.2)
        vol(buf, tail, body)
        for k, (sx, sy) in enumerate(((50, 49), (56, 51), (60, 47 + sway))):
            _put(buf, poly([(sx - 2, sy + 1), (sx + 1, sy - 5), (sx + 2, sy + 1)]), glow)
        _put(buf, ell(62, 44 + sway, 2.5, 2.5), glow); buf[(62, 43 + sway)] = W
        # far arm reaching forward
        reach = round(br * 2)
        vol(buf, stroke((24, 40 + bob), (14, 43 + bob), 3, 2.4) | stroke((14, 43 + bob), (8, 49 + reach), 2.4, 2), (body[1], body[1], body[2], body[3]))
        for k in range(3):
            _put(buf, stroke((7 + k * 2, 50 + reach), (5 + k * 2, 54 + reach), 0.6), W)
        wing(0, 0, ('#000', '#000', '#4a3578', '#2e2152'), body[0])        # near wing
        # hind leg and torso
        leg = ell(43, 52 + bob, 7.5, 8) | rect(35, 58, 47, 61)
        vol(buf, leg, body)
        for cx in (35, 39, 43):
            _put(buf, rect(cx, 60, cx + 1, 61), W)
        torso = ell(34, 42 + bob, 13.5, 12.5)
        vol(buf, torso, body)
        belly = ell(27, 46 + bob, 7.5, 9.5) & torso
        vol(buf, belly, plate)
        for y in range(39, 56, 3):
            _tone(buf, rect(18, y + bob, 36, y + bob), plate[1], plate[2])
        # burning core
        cc = (27, 40 + bob)
        _put(buf, ell(cc[0], cc[1], 4.5 + pulse * 0.5, 4.5 + pulse * 0.5), glow)
        _put(buf, ell(cc[0], cc[1], 3, 3), glow_l); _put(buf, ell(cc[0], cc[1], 1.5, 1.5), W)
        for k in range(4):
            a = math.pi / 2 * k + t * 2 * math.pi
            buf[(round(cc[0] + math.cos(a) * (6 + pulse)), round(cc[1] + math.sin(a) * (6 + pulse)))] = glow_l
        # near foreleg
        fore = stroke((27, 48 + bob), (21, 55), 4, 3) | rect(14, 57, 24, 61)
        vol(buf, fore, body)
        for cx in (14, 17, 20):
            _put(buf, rect(cx, 60, cx, 62), W)
        # neck with glowing spines
        neck = stroke((30, 32 + bob), (20, 19 + bob), 7, 5)
        vol(buf, neck, body)
        _put(buf, stroke((27, 37 + bob), (17, 23 + bob), 2.2, 1.6) & neck, plate[1])
        for k in range(5):
            sx, sy = 33 - k * 3, 27 + bob - k * 4
            _put(buf, poly([(sx - 1, sy + 2), (sx + 4, sy - 4 - (k + f) % 2), (sx + 3, sy + 3)]), glow)
        for k in range(4):
            sx = 38 + k * 4
            _put(buf, poly([(sx - 2, 31 + bob + k), (sx + 1, 25 + bob + k - (k + f) % 2), (sx + 2, 32 + bob + k)]), glow)
        # head: skull, snout, hinged jaw
        hy = 14 + bob
        low = poly([(16, hy + 5), (3, hy + 6 + jaw), (4, hy + 8 + jaw), (15, hy + 9 + jaw // 2), (20, hy + 6)])
        vol(buf, low, body)
        if jaw > 1:                                                      # fire gathering in the throat
            _put(buf, poly([(15, hy + 5), (5, hy + 5), (6, hy + 5 + jaw), (15, hy + 6 + jaw // 2)]), glow)
            _put(buf, rect(9, hy + 5, 14, hy + 5 + jaw // 2), glow_l)
            if jaw > 2:
                _put(buf, rect(11, hy + 5, 13, hy + 6), W)
                for k in range(4):
                    buf[(1 + (k * 3 + f) % 5, hy + 6 + k)] = glow_l if k % 2 else glow
        skull = ell(16, hy, 8.5, 6.5) | poly([(13, hy - 4), (1, hy + 1), (1, hy + 4), (11, hy + 6), (18, hy + 5)])
        vol(buf, skull, body)
        for x in range(3, 15, 2):                                        # teeth
            buf[(x, hy + 5)] = W
            buf[(x + 1, hy + 5 + jaw)] = W
        buf[(2, hy + 1)] = INK; buf[(3, hy + 1)] = glow                    # nostril
        _put(buf, {(10, hy - 2), (11, hy - 2), (12, hy - 1), (13, hy - 1), (11, hy - 1)}, '#fff1a8')   # slanted burning eye
        buf[(12, hy - 2)] = W; _put(buf, {(14, hy - 2), (15, hy - 3), (16, hy - 3)}, glow)
        _put(buf, stroke((8, hy - 4), (14, hy - 3), 0.5), INK)
        for (x0, y0, x1, y1, pal_) in ((19, hy - 5, 33, hy - 13, horn), (16, hy - 6, 26, hy - 15, (horn[1], horn[2], horn[3], horn[3]))):   # swept horns
            hn = stroke((x0, y0), ((x0 + x1) / 2 + 1, (y0 + y1) / 2 - 2), 2.4, 1.7) | stroke(((x0 + x1) / 2 + 1, (y0 + y1) / 2 - 2), (x1, y1), 1.7, 0.6)
            vol(buf, hn, pal_)
        _put(buf, poly([(21, hy + 2), (27, hy + 1), (22, hy + 5)]) | poly([(20, hy - 1), (26, hy - 4), (23, hy + 1)]), body[1])     # cheek frills
        for k in range(7):                                               # rising glyph sparks
            x = (k * 23 + 5) % 60 + 2
            y = 60 - ((k * 11 + f * 7) % 56)
            if (x, y) not in buf:
                buf[(x, y)] = cy_ if k % 2 else glow
                if k % 3 == 0:
                    buf[(x + 1, y)] = cy_
        out.append(_img(64, buf))
    return out


MEGA = ('dragon', '커널 패닉 드래곤', lambda: styled(mega_dragon, ('#ffffff', '#000001', '#000002', '#000003'), line='#1a1030', soften=False))

# 보스 6종: 스테이지 순서대로 돌아가며 나옵니다.
BOSSES = [
    ('semicolon', '사라진 세미콜론', lambda: flat_boss(boss_semicolon, '#c9b8ff', _darken('#8f7ad6'))),
    ('loop', '무한 루프', lambda: flat_boss(boss_loop, '#58c9a0', '#1d5a4c')),
    ('font', '깨진 폰트', lambda: flat_boss(boss_font, '#f3e6d0', _darken('#b9a888'))),
    ('clock', '마감 전날', lambda: flat_boss(boss_clock, '#e8505f', _darken('#a8303f'))),
    ('merge', '병합 충돌', lambda: flat_boss(boss_merge, '#e8505f', _darken('#a8303f', 0.45))),
    ('ogre', '스파게티 오우거', lambda: flat_boss(boss, '#e2586c', '#6e2440')),
]

# 일반 몬스터 20종: 열 가지 몸에 두 가지 변종씩. 이 순서대로 스테이지에 등장합니다.
KINDS = [
    ('slime', '오타 슬라임', lambda: flat(lambda: slime(), ('#d6f7e2', '#7fd9a3', '#4fae7c', '#2f7d58'))),
    ('beetle', 'bug 딱정벌레', lambda: flat(lambda: beetle(), ('#d9d0ff', '#a08be8', '#6f5cc0', '#4a3d8a'))),
    ('glitch', 'NaN 글리치', lambda: flat(lambda: glitch(), ('#c8f5f6', '#63d2d6', '#3a9aa8', '#226a78'))),
    ('ghost', '404 유령', lambda: flat(lambda: ghost(), ('#ffffff', '#e6e3ff', '#a9a4dc', '#6f6aa8'))),
    ('bat', '캐시 박쥐', lambda: flat(lambda: bat(), ('#9aa0e0', '#5a5f9e', '#3b3f73', '#24274d'))),
    ('mushroom', '레거시 버섯', lambda: flat(lambda: mushroom(), ('#ff9aa8', '#e2586c', '#a83a52', '#6e2440'))),
    ('eye', '감시 눈알', lambda: flat(lambda: eye(), ('#ffd3e2', '#f2a7c3', '#c9708f', '#8f4763'))),
    ('spike', '린트 가시공', lambda: flat(lambda: spike(), ('#d5daf0', '#9aa3c7', '#676f96', '#3f4566'))),
    ('crab', '중괄호 게', lambda: flat(lambda: crab(), ('#ffd0a0', '#f29c50', '#bf6a2c', '#7d4016'))),
    ('worm', 'while 지렁이', lambda: flat(lambda: worm(), ('#ffc3d6', '#f58fb0', '#c4617f', '#8a3d58'))),
    ('slime-ink', '잉크 슬라임', lambda: flat(lambda: slime(('#c9d2ff', '#5b6fd6', '#3a4aa0', '#232e6e'), '#151a44', drip=True), ('#c9d2ff', '#5b6fd6', '#3a4aa0', '#232e6e'))),
    ('beetle-lady', '핫픽스 무당벌레', lambda: flat(lambda: beetle(('#ffb3b3', '#e8505f', '#b0303f', '#6e1826'), '#7fe0b0', horn=False, spots=True), ('#ffb3b3', '#e8505f', '#b0303f', '#6e1826'))),
    ('glitch-null', '널 포인터 블록', lambda: flat(lambda: glitch(('#e3c8ff', '#b06ff0', '#7a44b8', '#4c2880'), '#7fe0b0', hollow=True), ('#e3c8ff', '#b06ff0', '#7a44b8', '#4c2880'))),
    ('ghost-500', '500 원혼', lambda: flat(lambda: ghost(('#ffe1d6', '#ffb3a8', '#d9756b', '#96423c'), '#ff3b4e', angry=True), ('#ffe1d6', '#ffb3a8', '#d9756b', '#96423c'))),
    ('bat-leak', '메모리 누수 박쥐', lambda: flat(lambda: bat(('#a8f0c8', '#58b889', '#357a5a', '#1e4d38'), '#ff6b81', ears=True), ('#a8f0c8', '#58b889', '#357a5a', '#1e4d38'))),
    ('mushroom-spaghetti', '스파게티 버섯', lambda: flat(lambda: mushroom(('#ffe9a8', '#f2c14e', '#c08a2a', '#7d5512'), ('#ffffff', '#f7efe0', '#cdbfa3'), tall=True, spore='#ff9ccb'), ('#ffe9a8', '#f2c14e', '#c08a2a', '#7d5512'))),
    ('eye-deadlock', '데드락 눈알', lambda: flat(lambda: eye(('#cfc3ff', '#8d7bd6', '#5f4fa8', '#3a2f70'), ('#fff1a8', '#ffd166', '#c98a1a'), slit=True), ('#cfc3ff', '#8d7bd6', '#5f4fa8', '#3a2f70'))),
    ('spike-error', '컴파일 에러 가시공', lambda: flat(lambda: spike(('#ffb3b3', '#e8505f', '#a8303f', '#6e1826'), '#ffd166', '#ffd166', n=10), ('#ffb3b3', '#e8505f', '#a8303f', '#6e1826'))),
    ('crab-square', '대괄호 게', lambda: flat(lambda: crab(('#b8f2f5', '#4fc1c9', '#2f8a94', '#1a565e'), square=True), ('#b8f2f5', '#4fc1c9', '#2f8a94', '#1a565e'))),
    ('worm-for', 'for 지네', lambda: flat(lambda: worm(('#d6f7a8', '#9be06f', '#62a83f', '#3a6e22'), '#ff6b81', spiky=True), ('#d6f7a8', '#9be06f', '#62a83f', '#3a6e22'))),
]
import monsters3                      # detailed redraws of the bosses and the dragon
BOSSES, MEGA = monsters3.BOSSES, monsters3.MEGA
import monsters2                      # detailed redraws of the twenty normal monsters replace the simple ones above
KINDS = monsters2.KINDS
NORMAL = {key: make for key, _, make in KINDS}
NAMES = [name for _, name, _ in KINDS]

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2 and sys.argv[2] == 'mega':
        frames = mega_dragon()
        prev = Image.new('RGBA', (66 * 6, 66), (16, 20, 50, 255))
        for i, fr in enumerate(frames):
            prev.alpha_composite(fr, (i * 66, 1))
        prev.resize((prev.width * 4, prev.height * 4), Image.NEAREST).save(sys.argv[1]); sys.exit()
    if len(sys.argv) > 2:
        prev = Image.new('RGBA', (len(BOSSES) * 92, 90), (42, 41, 64, 255))
        for k, (_, _, make) in enumerate(BOSSES):
            frames = make()
            prev.alpha_composite(frames[0], (k * 92, 0)); prev.alpha_composite(frames[1], (k * 92 + 46, 0))
            prev.alpha_composite(frames[2], (k * 92, 46)); prev.alpha_composite(frames[3], (k * 92 + 46, 46))
        prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save(sys.argv[1]); sys.exit()
    prev = Image.new('RGBA', (10 * 68, 4 * 34), (42, 41, 64, 255))
    for k, make in enumerate(NORMAL.values()):
        frames = make()
        for i in (0, 1):
            prev.alpha_composite(frames[i * 2], ((k % 10) * 68 + i * 34, (k // 10) * 68 + 0))
            prev.alpha_composite(frames[i * 2 + 1], ((k % 10) * 68 + i * 34, (k // 10) * 68 + 34))
    prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save(sys.argv[1])
