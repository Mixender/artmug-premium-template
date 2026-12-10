"""Pixel-art effect sheets: claw slash, hit spark, halo burst (skill)."""
import math
from PIL import Image
from ran64 import ell, ring, stroke, rect

C = dict(white='#ffffff', pink='#ff9ccb', pink_d='#ee6fb0', gold='#f7c93e', gold_l='#fff1a8', gold_d='#c98a1a', red='#ff3b4e', red_d='#a8182e', red_l='#ffe1d6')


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
    """Claw swipe: three bold arcs tearing downward, leaving a fading trail and flying shards. 6 frames, 64x64."""
    sweeps = [(-45, 15, 3.0), (-25, 80, 5.5), (15, 135, 6.5), (65, 165, 5.0), (105, 172, 3.0), (140, 178, 1.4)]
    frames = []
    for i, (a0, a1, t) in enumerate(sweeps):
        buf = {}
        if i > 0:                                           # afterimage of the previous sweep
            p0, p1, pt = sweeps[i - 1]
            for k, r in enumerate((30, 23, 16)):
                for p in _arc(12, 36, r, max(pt - 2 - k * 0.5, 0.8), p0, p1):
                    buf[p] = 'pink_d'
        for k, r in enumerate((30, 23, 16)):
            for p in _arc(12, 36, r, t - k * 0.7, a0, a1):
                buf[p] = 'pink' if i < 5 else 'pink_d'
            if i < 4:
                for p in _arc(12, 36, r, max(t - k * 0.7 - 2.0, 0.7), a0 + 10, a1 - 6):
                    buf[p] = 'white'
        for k in range(6):                                  # shards thrown off the leading edge
            ang = math.radians(a1 - 10 - k * 14)
            dist = 30 + i * 3 + (k % 3) * 3
            x, y = 12 + math.sin(ang) * dist, 36 - math.cos(ang) * dist
            if i >= 1 and (k + i) % 2 == 0:
                for p in stroke((x, y), (x + math.sin(ang) * 2, y - math.cos(ang) * 2), 0.6):
                    buf[p] = 'white' if i < 4 else 'pink'
        frames.append(_img(64, buf))
    return frames


def spark(ring_c='gold', shard_c='gold_l', fade_c='gold_d', core_c='white'):
    """Impact: a flash, a shock ring and shards bursting outward. 6 frames, 48x48. Colours can be swapped per attacker."""
    frames = []
    for i in range(6):
        buf = {}
        r = 3 + i * 4
        if 1 <= i <= 4:                                     # shock ring
            for p in ring(24, 24, r, r, 1.4 if i < 3 else 0.9):
                buf[p] = ring_c if i < 4 else fade_c
        for k in range(8):                                  # shards
            a = math.pi * 2 * k / 8 + 0.3
            d0, d1 = (r * 0.5, r + 4 + (k % 2) * 4) if i < 4 else (r + (k % 2) * 4, r + 5 + (k % 2) * 4)
            pts = stroke((24 + math.cos(a) * d0, 24 + math.sin(a) * d0), (24 + math.cos(a) * d1, 24 + math.sin(a) * d1), 1.0 if i < 3 else 0.5, 0.4)
            for p in pts:
                buf[p] = shard_c if i < 4 else fade_c
        if i < 3:                                           # white-hot core
            for p in ell(24, 24, [6, 5, 3][i], [6, 5, 3][i]):
                buf[p] = core_c
            for p in stroke((24 - 12 + i * 2, 24), (24 + 12 - i * 2, 24), 1.0) | stroke((24, 12 + i * 2), (24, 36 - i * 2), 1.0):
                buf[p] = core_c
        frames.append(_img(48, buf))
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
    """Rising strike: the claw arcs mirrored so they tear upward. 6 frames, 64x64."""
    return [fr.transpose(Image.FLIP_TOP_BOTTOM) for fr in slash()]


def thrust():
    """Thrust: a lance of light driving forward, a shock ring at its tip and streaking lines. 6 frames, 64x64."""
    frames = []
    for i, (x0, x1, t) in enumerate([(0, 22, 2.0), (4, 44, 3.6), (14, 60, 4.2), (30, 62, 3.0), (44, 63, 1.8), (54, 63, 0.9)]):
        buf = {}
        for p in stroke((x0, 32), (x1, 32), 0.6, t):                       # lance: thin tail, heavy head
            buf[p] = 'pink' if i < 5 else 'pink_d'
        if i < 4:
            for p in stroke((x0 + (x1 - x0) * 0.4, 32), (x1 - 1, 32), 0.5, max(t - 1.8, 0.6)):
                buf[p] = 'white'
        for k, y in enumerate((20, 26, 38, 44)):                            # streaks either side
            lx1 = x1 - 6 - (k % 2) * 8
            lx0 = max(lx1 - 14 - i * 2, 0)
            if lx1 > lx0 and i < 5:
                for p in stroke((lx0, y), (lx1, y), 0.5, 0.9 if i < 3 else 0.5):
                    buf[p] = 'pink_d' if (k % 2 or i > 2) else 'pink'
        if 1 <= i <= 4:                                                     # shock ring at the tip
            rr = 4 + (i - 1) * 5
            for p in ring(min(x1 + 1, 60), 32, rr * 0.45, rr, 1.2 if i < 3 else 0.8):
                buf[p] = 'white' if i < 3 else 'pink'
        frames.append(_img(64, buf))
    return frames


def bolt():
    """키요's ranged shot: a pale-hot core with a flickering red tail, flying right. 4 looping frames, 32x32."""
    frames = []
    for i in range(4):
        buf = {}
        w = (0, 1, 0, -1)[i]
        for k, (x0, x1, yy) in enumerate([(2, 14, -3 + w), (0, 16, 0), (3, 13, 3 - w)]):      # tail streaks
            for p in stroke((x0 + (i * 3 + k * 2) % 5, 16 + yy), (x1, 16 + yy * 0.5), 0.5, 1.0):
                buf[p] = 'red_d'
        for p in stroke((10, 16), (22, 16), 1.5, 3.4):
            buf[p] = 'red'
        for p in ell(23, 16, 4.2 + (i % 2) * 0.6, 3.6):
            buf[p] = 'red'
        for p in ell(24, 16, 2.6, 2.0 + (i % 2) * 0.5):
            buf[p] = 'red_l'
        for x, y in [(29, 16), (27, 12 - w), (27, 20 + w)]:
            buf[(x, y)] = 'red_l'
        frames.append(_img(32, buf))
    return frames


def spark_red():
    """키요's hit spark: the same burst in reds."""
    return spark('red', 'red', 'red_d', 'red_l')


SHEETS = dict(bolt=bolt, sparkRed=spark_red, slash=slash, rise=rise, thrust=thrust, spark=spark)   # burst() is no longer used: the skill is drawn in code as a halo laser
