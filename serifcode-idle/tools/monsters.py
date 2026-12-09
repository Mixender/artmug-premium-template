"""Monster sheets in the reference style: no outlines, flat two-tone colours. All face left."""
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


def slime():
    """오타 슬라임: squashes and stretches."""
    A, B, H = '#7fd9a3', '#4fae7c', '#d6f7e2'
    out = []
    for rx, ry in [(9, 7), (10, 6), (9, 7), (8, 8)]:
        buf = {}
        body = ell(12, 22 - ry, rx, ry) & rect(0, 0, 23, 22)
        _put(buf, body, A)
        _tone(buf, body - shift(body, 0, -3), A, B)
        _put(buf, rect(13, 22 - ry * 2 + 2, 14, 22 - ry * 2 + 3), H)
        ey = 22 - ry
        _put(buf, rect(6, ey - 1, 7, ey + 1) | rect(11, ey - 1, 12, ey + 1), INK)
        _put(buf, rect(8, ey + 3, 10, ey + 3), INK)
        out.append(_img(24, buf))
    return out


def beetle():
    """bug 딱정벌레: scuttles on alternating legs."""
    A, B, D = '#a08be8', '#6f5cc0', '#4a3d8a'
    out = []
    for f in range(4):
        buf = {}
        bob = f % 2
        for k, lx in enumerate((8, 12, 16)):
            down = 21 if (k + f) % 2 == 0 else 19
            _put(buf, stroke((lx, 16), (lx + (1 if (k + f) % 2 else -1), down), 0.5), D)
        shell = ell(13.5, 13 + bob, 7.5, 6)
        _put(buf, shell, A)
        _tone(buf, shell - shift(shell, 0, -3), A, B)
        _put(buf, stroke((13, 7 + bob), (13, 18 + bob), 0.5), B)
        _put(buf, rect(16, 9 + bob, 17, 10 + bob), '#d9d0ff')
        _put(buf, ell(6, 15 + bob, 3.2, 3.2), D)
        _put(buf, {(4, 14 + bob), (5, 14 + bob)}, '#ffffff')
        _put(buf, stroke((5, 12 + bob), (2, 8 + bob + f % 2), 0.5) | stroke((7, 12 + bob), (6, 7 + bob), 0.5), D)
        _put(buf, {(2, 17 + bob), (3, 18 + bob)}, D)
        out.append(_img(24, buf))
    return out


def glitch():
    """NaN 글리치 블록: rows of the block slip sideways."""
    A, B, H = '#63d2d6', '#3a9aa8', '#ff6fb0'
    out = []
    for f in range(4):
        buf = {}
        for y in range(6, 21):
            slip = {0: 0, 1: (2 if y in (9, 10) else 0), 2: (-2 if y in (15, 16) else 0), 3: (1 if y in (12,) else 0)}[f]
            for x in range(5, 19):
                buf[(x + slip, y)] = B if (x > 15 or y > 18) else A
        _put(buf, rect(7, 10, 8, 12) | rect(12, 10, 13, 12), INK)
        _put(buf, {(7, 16), (8, 15), (9, 16), (10, 15), (11, 16), (12, 15), (13, 16)}, INK)
        for (x, y) in [[(20, 7), (3, 18)], [(21, 12), (2, 9)], [(20, 17), (3, 13)], [(21, 9), (2, 20)]][f]:
            buf[(x, y)] = H
            buf[(x + (1 if x > 12 else -1), y)] = A
        out.append(_img(24, buf))
    return out


def ghost():
    """404 유령: floats with a rippling hem."""
    A, B = '#e6e3ff', '#a9a4dc'
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, -2, -1][f]
        body = (ell(12, 11 + bob, 7.5, 7.5) | rect(5, 11 + bob, 19, 19 + bob))
        _put(buf, body, A)
        _tone(buf, rect(15, 0, 23, 23), A, B)
        for x in range(5, 20):                                   # hem teeth
            if (x + f) % 4 < 2:
                buf[(x, 20 + bob)] = B if x > 14 else A
                buf[(x, 21 + bob)] = B if x > 14 else A
        _put(buf, ell(8, 11 + bob, 1.6, 2.2) | ell(13, 11 + bob, 1.6, 2.2), INK)
        _put(buf, ell(10.5, 16 + bob, 1.5, 1.2), INK)
        _put(buf, stroke((4, 14 + bob), (2, 12 + bob - f % 2), 0.6), A)   # little arm
        out.append(_img(24, buf))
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


NORMAL = dict(slime=slime, beetle=beetle, glitch=glitch, ghost=ghost)

if __name__ == '__main__':
    import sys
    prev = Image.new('RGBA', (24 * 4 * 2 + 44 * 4, 24 * 2 + 44), (126, 132, 150, 255))
    for k, make in enumerate(NORMAL.values()):
        for i, fr in enumerate(make()):
            prev.alpha_composite(fr, ((k % 2) * 96 + i * 24, (k // 2) * 24))
    for i, fr in enumerate(boss()):
        prev.alpha_composite(fr, (192 + i * 44, 0))
    prev.resize((prev.width * 4, prev.height * 4), Image.NEAREST).save(sys.argv[1])
