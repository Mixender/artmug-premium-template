"""64x64, 8-frame run cycle (facing right) for 루리카와 란, drawn from shape primitives."""
import math
from PIL import Image

N, SIZE = 8, 64
INK = '#1a1722'
P = dict(
    hair='#f06fb2', hair_d='#c94f93', hair_l='#ff9ccb', skin='#ffeadf', skin_d='#f0c4b6', blush='#ffb0bd',
    eye='#f7c93e', eye_d='#c98a1a', white='#ffffff', mouth='#c9304a', clip='#e0364f', clip_l='#ff7d8e',
    halo='#f7c93e', halo_l='#fff1a8', coat='#ffffff', coat_d='#c5cae6', coat_dd='#9aa1c9',
    top='#30303c', top_l='#4a4a5a', strap='#c2356d', badge='#f5d142', denim='#6f8fc4', denim_d='#4f6ea3', denim_l='#93aede',
    shark='#9db8e6', shark_d='#7592c7', wing='#f4f6ff', wing_d='#bcc3e6', gold='#f7c93e', gold_d='#c98a1a', ink=INK,
)
FOOT = [(10, 14), (4, 16), (-4, 16), (-10, 12), (-10, 6), (-2, 6), (6, 8), (12, 10)]
BOB = [0, 1, -1, -2, 0, 1, -1, -2]


def ell(cx, cy, rx, ry):
    return {(x, y) for x in range(int(cx - rx - 1), int(cx + rx + 2)) for y in range(int(cy - ry - 1), int(cy + ry + 2))
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}


def ring(cx, cy, rx, ry, t):
    return ell(cx, cy, rx, ry) - ell(cx, cy, rx - t, ry - t)


def stroke(p0, p1, r0, r1=None):
    r1 = r0 if r1 is None else r1
    (x0, y0), (x1, y1) = p0, p1
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1) * 2)
    out = set()
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t
        out |= ell(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, max(r, 0.5), max(r, 0.5))
    return out


def poly(pts):
    out = set()
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            out |= {(x, y) for x in range(round(a), round(b) + 1)}
    return out


def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def shift(pix, dx, dy):
    return {(x + dx, y + dy) for x, y in pix}


def render(f):
    buf = {}
    dy, lag = BOB[f], BOB[(f - 1) % N]
    th = 2 * math.pi * f / N

    def part(pix, color, ink=None):
        """Paint a part; where its edge overlaps what is already drawn, ink a separating line."""
        pix = {p for p in pix if 0 <= p[0] < SIZE and 0 <= p[1] < SIZE}
        edge = set()
        if ink:
            for (x, y) in pix:
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if n not in pix and n in buf:
                        edge.add((x, y))
        for p in pix:
            buf[p] = P[ink] if p in edge else P[color]
        return pix

    def tone(pix, base, color):
        for p in pix:
            if buf.get(p) == P[base]:
                buf[p] = P[color]

    def grid(rows, x0, y0, key):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != '.':
                    buf[(x0 + x, y0 + y)] = P[key[ch]]

    def leg(i, hipx, far):
        fx, fy = FOOT[i]
        hip = (hipx, 46 + dy)
        ay = 62 if fy >= 16 else 46 + dy + fy
        ankle = (hipx + fx, ay - 5)
        knee = ((hip[0] + ankle[0]) / 2 + (4 if fy < 14 else 2), (hip[1] + ankle[1]) / 2)
        skin, sd = ('skin_d', 'skin_d') if far else ('skin', 'skin_d')
        thigh = stroke(hip, knee, 2.6, 2.2)
        shin = stroke(knee, ankle, 2.1, 1.5)
        part(thigh | shin, skin, 'skin_d' if not far else 'ink')
        if not far:
            tone(shift(thigh | shin, -1, 0) - shift(thigh | shin, 1, 0), 'skin', 'skin_d')
        # shorts leg + rolled cuff on the upper thigh
        mid = (hip[0] + (knee[0] - hip[0]) * 0.4, hip[1] + (knee[1] - hip[1]) * 0.4)
        part(stroke(hip, mid, 3.4, 3.1), 'denim_d' if far else 'denim', 'denim_d')
        part(stroke(mid, (mid[0] + (knee[0] - hip[0]) * 0.12, mid[1] + (knee[1] - hip[1]) * 0.12), 3.3), 'denim_d' if far else 'denim_l', 'denim_d')
        # anklet
        part(rect(round(ankle[0]) - 3, round(ankle[1]) - 1, round(ankle[0]) + 3, round(ankle[1]) - 1), 'gold_d' if far else 'gold')
        # shark slipper
        ox, oy = round(ankle[0]) - 3, ay - 4
        rows = ['...BBBBB..', '.BBBBBBKB.', 'BBBBBBBBBB', 'BbbbWBWBWB', '.bbbbbbbb.']
        grid(rows, ox, oy, dict(B='shark_d' if far else 'shark', b='shark_d', W='white', K='ink'))
        if not far:
            grid(['B', 'B'], ox + 3, oy - 1, dict(B='shark'))  # dorsal fin nub

    def arm(i, sh, far):
        a = 2 * math.pi * i / N
        elbow = (sh[0] + round(-4 * math.cos(a)), sh[1] + 5 + dy)
        hand = (sh[0] + round(-9 * math.cos(a)) + 2, sh[1] + dy + 9 - round(4 * abs(math.cos(a))))
        sleeve = stroke((sh[0], sh[1] + dy), elbow, 3.2, 3.6) | stroke(elbow, hand, 3.6, 4.2)
        part(sleeve, 'coat_d' if far else 'coat', 'coat_dd')
        if not far:
            tone(shift(sleeve, 0, 2) - sleeve | (sleeve - shift(sleeve, 0, -2)), 'coat', 'coat_d')
        part(ell(hand[0] + 3, hand[1] + 2, 1.8, 1.8), 'skin_d' if far else 'skin', 'skin_d')

    # ── back layers ──
    part(ring(47, 16 + lag, 5.5, 6.5, 2.6), 'hair_d')                       # far hair loop
    back_loop = ring(15.5, 20 + lag, 7, 8, 3.2)
    wf = [-1, 0, 1, 0][f % 4]
    root = (27, 38 + dy)
    for tip, r, col in [((7, 25 + wf * 3), 2.8, 'wing'), ((4, 31 + wf * 2), 2.8, 'wing'), ((6, 37 + wf * 2), 2.6, 'wing'), ((10, 42 + wf), 2.4, 'wing_d')]:
        feather = stroke(root, tip, 3.4, 0.8)
        part(feather, col, 'wing_d')
        tone(feather - shift(feather, 0, -2), 'wing', 'wing_d')
    # coat streaming behind
    a1, a2 = math.sin(th * 2) * 2, math.cos(th * 2) * 2
    coat = poly([(29, 33 + dy), (23, 35 + dy), (17 - a1, 45 + dy), (10 - a2, 57 + a1 / 2), (16 - a2, 60), (23 - a1, 58 + a2 / 2), (27, 49 + dy), (28, 37 + dy)])
    part(coat, 'coat', 'coat_dd')
    tone(coat - shift(coat, 0, -3), 'coat', 'coat_d')
    tone(stroke((22, 39 + dy), (15 - a2, 55), 0.6), 'coat', 'coat_d')
    tone(stroke((26, 42 + dy), (21 - a1, 56), 0.6), 'coat', 'coat_d')

    arm((f + 4) % N, (36, 35), True)
    leg((f + 4) % N, 31, True)

    # ── torso ──
    part(rect(31, 30 + dy, 35, 33 + dy), 'skin_d')
    part(rect(28, 40 + dy, 37, 43 + dy), 'skin', 'skin_d')                    # midriff
    buf[(35, 42 + dy)] = P['skin_d']
    top = poly([(28, 33 + dy), (36, 33 + dy), (39, 36 + dy), (39, 39 + dy), (37, 40 + dy), (28, 40 + dy)])
    part(top, 'top', 'ink')
    tone(ell(36.5, 36 + dy, 2.2, 2.2), 'top', 'top_l')
    part(rect(28, 44 + dy, 38, 48 + dy), 'denim', 'denim_d')                  # shorts
    tone(rect(28, 44 + dy, 38, 44 + dy), 'denim', 'denim_l')
    tone(rect(28, 44 + dy, 29, 48 + dy), 'denim', 'denim_d')
    buf[(36, 45 + dy)] = P['gold']
    part(stroke((31, 33 + dy), (34, 37 + dy), 0.5), 'strap')                  # lanyard
    part(stroke((36, 33 + dy), (35, 37 + dy), 0.5), 'strap')
    grid(['LLL', 'LWL', 'LWL', 'LLL'], 33, 37 + dy, dict(L='badge', W='white'))
    lapel = poly([(38, 34 + dy), (41, 36 + dy), (42 + a1 / 2, 50 + dy), (38, 48 + dy)])  # far side of the coat
    part(lapel, 'coat_d', 'coat_dd')

    leg(f, 33, False)

    # ── head ──
    hy = dy
    part(back_loop, 'hair', 'hair_d')
    tone(back_loop - shift(back_loop, 0, -2), 'hair', 'hair_d')
    hair = ell(31.5, 20 + hy, 13, 11.5) | poly([(19, 20 + hy), (19, 30 + hy), (22, 33 + hy), (27, 31 + hy), (27, 20 + hy)])
    part(hair, 'hair', 'hair_d')
    tone(hair - shift(hair, 2, -3), 'hair', 'hair_d')                         # shade at the back / underside
    tone(stroke((25, 12 + hy), (34, 10 + hy), 0.7), 'hair', 'hair_l')         # top highlight
    tone(stroke((23, 15 + hy), (22, 19 + hy), 0.6), 'hair', 'hair_l')
    face = ell(34.5, 23.5 + hy, 9.5, 8.5) & rect(26, 17 + hy, 45, 33 + hy)
    part(face, 'skin')
    tone(face - shift(face, 0, -2), 'skin', 'skin_d')                         # chin shade
    # bangs: fringe line with pointed strands, plus the side lock by the ear
    bangs = (ell(32, 17.5 + hy, 12.5, 5) & rect(20, 12 + hy, 45, 21 + hy))
    for x, w, tip in [(27, 3, 24), (32, 3, 23), (36, 2, 22), (41, 3, 23), (44, 2, 25)]:
        bangs |= poly([(x - w, 18 + hy), (x + w, 18 + hy), (x, tip + hy)])
    bangs |= rect(24, 18 + hy, 26, 30 + hy) | poly([(24, 30 + hy), (27, 30 + hy), (25, 33 + hy)])
    part(bangs, 'hair')
    tone(bangs - shift(bangs, 0, -1), 'hair', 'hair_d')
    tone(rect(24, 20 + hy, 24, 31 + hy), 'hair', 'hair_d')
    # eyes, blush, mouth
    key = dict(K='ink', E='eye', O='eye_d', W='white', M='mouth', P='blush')
    grid(['KKKK.', 'KEEWK', 'KEOEK', 'KEOEE', '.EEE.'], 29, 22 + hy, key)
    grid(['KKKK', 'EEWK', 'EOEK', 'EOEE', '.EE.'], 38, 22 + hy, key)
    grid(['PP'], 28, 28 + hy, key); grid(['PP'], 41, 28 + hy, key)
    grid(['KKKKKK', 'WMWMWM', '.MMMM.'], 33, 28 + hy, key)
    grid(['RRRR', 'RLLR', '.RR.'], 24, 14 + hy, dict(R='clip', L='clip_l'))          # hair clip
    part(stroke((32, 10 + hy), (35, 6 + hy), 1.0, 0.5), 'hair')                      # ahoge
    part(rect(30, 32 + hy, 36, 33 + hy), 'ink'); buf[(33, 33 + hy)] = P['white']     # choker

    arm(f, (29, 35), False)

    # halo with spikes (trails the head by one frame)
    hc = 6 + lag
    halo = ring(33, hc, 11, 2.6, 1.3)
    part(halo, 'halo')
    tone(halo - shift(halo, 0, 1), 'halo', 'halo_l')
    for p0, p1 in [((22, hc), (19, hc - 2)), ((44, hc), (48, hc - 2)), ((30, hc - 2), (29, hc - 4)), ((38, hc + 2), (40, hc + 4))]:
        part(stroke(p0, p1, 0.5), 'halo')

    # silhouette outline
    out = dict(buf)
    for (x, y) in buf:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in buf and 0 <= n[0] < SIZE and 0 <= n[1] < SIZE:
                out[n] = INK
    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    for (x, y), col in out.items():
        if 0 <= x < SIZE and 0 <= y < SIZE:
            img.putpixel((x, y), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return img


if __name__ == '__main__':
    import sys
    frames = [render(f) for f in range(N)]
    prev = Image.new('RGBA', (SIZE * 4, SIZE * 2), (42, 41, 64, 255))
    for i, fr in enumerate(frames):
        prev.alpha_composite(fr, ((i % 4) * SIZE, (i // 4) * SIZE))
    prev.resize((SIZE * 4 * 4, SIZE * 2 * 4), Image.NEAREST).save(sys.argv[1])
