"""Pixel-art effect sheets: claw slash, hit spark, halo burst (skill)."""
import math
from PIL import Image
from ran64 import ell, ring, stroke, rect

C = dict(white='#ffffff', pink='#ff9ccb', pink_d='#ee6fb0', gold='#f7c93e', gold_l='#fff1a8', gold_d='#c98a1a')


def _img(size, buf):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    for (x, y), col in buf.items():
        if 0 <= x < size and 0 <= y < size:
            c = C[col]
            img.putpixel((int(x), int(y)), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return img


def _arc(cx, cy, r, t, a0, a1):
    """Crescent: a ring thickest mid-sweep, limited to the angles a0..a1 (degrees, clockwise from up)."""
    out = set()
    for (x, y) in ring(cx, cy, r, r, t + 1):
        a = math.degrees(math.atan2(x - cx, -(y - cy)))
        if a0 <= a <= a1:
            k = (a - a0) / max(a1 - a0, 1)
            if math.hypot(x - cx, y - cy) >= r - 1 - t * math.sin(math.pi * k):
                out.add((x, y))
    return out


def slash():
    """Three claw arcs sweeping down in front of the attacker. 4 frames, 48x48."""
    frames = []
    for i, (a0, a1, t) in enumerate([(-10, 60, 2.5), (10, 125, 4.0), (60, 150, 2.5), (110, 160, 1.2)]):
        buf = {}
        for k, r in enumerate((20, 15, 10)):
            arc = _arc(8, 26, r, t - k * 0.5, a0, a1)
            inner = _arc(8, 26, r, max(t - k * 0.5 - 1.5, 0.6), a0 + 8, a1 - 8)
            for p in arc:
                buf[p] = 'pink_d' if i == 3 else 'pink'
            if i < 3:
                for p in inner:
                    buf[p] = 'white'
        if i >= 2:  # trailing sparkles
            for (x, y) in [(34, 30), (30, 38), (38, 22), (26, 42)][: 2 + (i - 2) * 2]:
                buf[(x, y)] = 'white'; buf[(x + 1, y)] = 'pink'
        frames.append(_img(48, buf))
    return frames


def spark():
    """Hit spark: a four-point star that opens and breaks apart. 4 frames, 32x32."""
    frames = []
    for i, (r, core) in enumerate([(4, 2.5), (9, 3.5), (13, 2.0), (15, 0)]):
        buf = {}
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            start = 0 if i < 2 else r - 5
            for p in stroke((16 + dx * start, 16 + dy * start), (16 + dx * r, 16 + dy * r), 1.2 if i < 2 else 0.6, 0.5):
                buf[p] = 'gold' if i < 3 else 'gold_d'
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            d = r * 0.6
            buf[(round(16 + dx * d), round(16 + dy * d))] = 'gold_l'
        if core:
            for p in ell(16, 16, core, core):
                buf[p] = 'white'
        frames.append(_img(32, buf))
    return frames


def burst():
    """Skill: a spiked halo ring expanding outward. 6 frames, 64x64."""
    frames = []
    for i in range(6):
        r = 6 + i * 5
        t = [3, 3, 2.5, 2, 1.5, 1][i]
        buf = {}
        for p in ring(32, 32, r, r * 0.45, t):
            buf[p] = 'gold' if i < 5 else 'gold_d'
        for p in ring(32, 31, r, r * 0.45, 1):
            if p in buf and i < 4:
                buf[p] = 'gold_l'
        for k in range(8):
            a = math.pi * 2 * k / 8 + i * 0.2
            x0, y0 = 32 + math.cos(a) * r, 32 + math.sin(a) * r * 0.45
            x1, y1 = 32 + math.cos(a) * (r + 5), 32 + math.sin(a) * (r * 0.45 + 4)
            for p in stroke((x0, y0), (x1, y1), 0.6):
                buf[p] = 'gold_l' if i < 4 else 'gold'
        if i < 2:
            for p in ell(32, 32, 4 - i * 2, 2):
                buf[p] = 'white'
        frames.append(_img(64, buf))
    return frames


def rise():
    """Rising strike: the claw arcs mirrored so they sweep upward. 4 frames, 48x48."""
    return [fr.transpose(Image.FLIP_TOP_BOTTOM) for fr in slash()]


def thrust():
    """Thrust: three speed lines shooting forward with a bright tip. 4 frames, 48x48."""
    frames = []
    for i, (x0, x1, t) in enumerate([(2, 22, 1.4), (10, 40, 1.8), (26, 46, 1.2), (38, 47, 0.6)]):
        buf = {}
        for k, y in enumerate((18, 24, 30)):
            off = 0 if k == 1 else -6
            for p in stroke((x0 + off, y), (x1 + off, y), 0.6, t if k == 1 else t * 0.7):
                buf[p] = 'pink_d' if i == 3 else 'pink'
            if i < 3:
                for p in stroke((x0 + off + (x1 - x0) * 0.5, y), (x1 + off, y), 0.5, max(t - 0.8, 0.5)):
                    buf[p] = 'white'
        if i in (1, 2):
            for (x, y) in [(x1 + 1, 21), (x1 - 2, 27), (x1 - 6, 15), (x1 - 8, 33)]:
                buf[(x, y)] = 'white'
        frames.append(_img(48, buf))
    return frames


SHEETS = dict(slash=slash, rise=rise, thrust=thrust, spark=spark, burst=burst)
