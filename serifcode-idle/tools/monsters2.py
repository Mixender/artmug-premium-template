"""Detailed normal monsters (32x32, four frames, facing left).

Each of the ten bodies has a programming-bug theme carried by props and markings, and a second
variant with its own colours and props. Style: dark tinted outline, light body with hue-shifted
shade, small bright eyes with slit pupils, no pure black or white.
"""
import colorsys, math
from PIL import Image
from ran64 import ell, ring, stroke, poly, rect, shift

S = 32
LN = '#010101'        # placeholder for inner lines; swapped for the monster's own outline colour
CREAM, CREAM_D = '#f6efdc', '#c9bda0'
GOLD, GOLD_D = '#f7c93e', '#c98a1a'


def _hex(r, g, b):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * 255))) for v in (r, g, b))


def _hls(c):
    return colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def ramp(c):
    """Five tones and an outline from one body colour. Lights lean warm, shades lean cool and a
    little more saturated, the way the reference shades cream with lavender."""
    h, l, s = _hls(c)
    t = lambda dh, dl, ds=1.0: _hex(*colorsys.hls_to_rgb((h + dh) % 1, max(0, min(1, l + dl)), max(0, min(1, s * ds))))
    return dict(hi=t(0.02, 0.24, 0.9), lt=t(0.01, 0.11), base=c, sh=t(-0.03, -0.12, 1.05), dk=t(-0.06, -0.24, 1.05),
                line=_hex(*colorsys.hls_to_rgb((h - 0.08) % 1, max(0.08, l * 0.28), min(1, s * 0.7))))


class Pad:
    def __init__(self, size=S):
        self.buf = {}; self.fx = {}; self.size = size

    def spark(self, x, y, c):
        """A loose pixel (particle, glow, guide line) that gets no outline."""
        self.fx[(int(round(x)), int(round(y)))] = c

    def put(self, pix, c):
        for p in pix:
            self.buf[(int(round(p[0])), int(round(p[1])))] = c

    def dot(self, x, y, c):
        self.buf[(int(round(x)), int(round(y)))] = c

    def cut(self, pix):
        for p in pix:
            self.buf.pop(p, None)

    def vol(self, shape, r, rim=2):
        """Soft volume lit from the upper left: light band, base, shade crescent, dark rim."""
        self.put(shape, r['base'])
        self.put(shape - shift(shape, rim, rim), r['lt'])
        self.put(shape - shift(shape, -rim, -rim), r['sh'])
        self.put(shape - shift(shape, -1, -1), r['dk'])

    def eye(self, x, y, col=GOLD, w=3, h=3, brow=0):
        """Bright eye with a slit pupil. brow: 0 none, 1 slants down to the left, -1 down to the right."""
        x, y = int(round(x)), int(round(y))
        self.put(rect(x, y, x + w - 1, y + h - 1), col)
        self.put(rect(x + w // 2, y, x + w // 2, y + h - 1), LN)
        if brow:
            self.put(stroke((x - 1, y - 2 + (0 if brow > 0 else 1)), (x + w, y - 2 + (1 if brow > 0 else 0)), 0.5), LN)

    def img(self, line):
        S = self.size
        img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        solid = {p for p in self.buf if 0 <= p[0] < S and 0 <= p[1] < S}
        for p in solid:
            c = self.buf[p]
            img.putpixel(p, rgb(line if c == LN else c))
        for (x, y) in solid:                         # outline every empty pixel that touches the body
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if 0 <= q[0] < S and 0 <= q[1] < S and q not in solid:
                    img.putpixel(q, rgb(line))
        for q, c in self.fx.items():
            if 0 <= q[0] < S and 0 <= q[1] < S and q not in solid:
                img.putpixel(q, rgb(c))
        return img


GLYPHS = dict(x=[(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)], o=[(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)],
              z=[(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)], t=[(0, 0), (1, 0), (2, 0), (1, 1), (1, 2)],
              q=[(0, 0), (1, 0), (2, 0), (2, 1), (1, 2)], b=[(1, 0), (1, 1), (1, 3)])


def glyph(p, ch, x, y, c):
    p.put({(x + dx, y + dy) for dx, dy in GLYPHS[ch]}, c)


# 1 ── 오타 슬라임: 삼킨 글자들이 몸속을 떠다니고, 머리에 키캡이 박혀 있음 / 잉크 슬라임: 펜촉 왕관과 잉크 방울
def slime(color='#7fd9a3', ink=False):
    r = ramp(color); out = []
    for f, (rx, ry) in enumerate([(12, 9), (13, 8), (12, 9), (11, 10)]):
        p = Pad(); cy = 29 - ry; top = cy - ry
        body = (ell(16, cy, rx, ry) & rect(0, 0, 31, 29)) | rect(16 - rx - 1, 28, 16 + rx + 1, 29) | ell(16 - rx - 1, 28.5, 2.5, 1.5) | ell(16 + rx + 1, 28.5, 3, 1.5)
        body |= ell(19, top, 2.5, 2.2) | ell(22.5, top + 2, 1.6, 1.6)                    # blobs budding off the top
        if ink:
            for sx, h in ((8, 3), (12, 5), (24, 4), (27, 2)):                           # dripping crown of spikes
                body |= poly([(sx - 2, top + 6), (sx, top + 2 - h + (f % 2)), (sx + 2, top + 6)])
        p.vol(body, r)
        p.put(ell(13, cy + 2, rx - 5, ry - 5), r['lt'])                                 # light showing through the jelly
        p.put(stroke((7, top + 4), (10, top + 2), 0.6), r['hi']); p.dot(12, top + 2, r['hi']); p.dot(6, top + 6, r['hi'])
        for i, (ch, gx, gy) in enumerate((('x', 20, cy - 2), ('o', 23, cy + 3), ('z', 18, cy + 4))):   # swallowed letters
            glyph(p, 'q' if ink and i == 0 else ch, gx, gy + ((f + i) % 2), r['dk'])
        for bx, by in ((25, cy - 3 - f % 2), (10, cy + 6), (16, cy - ry + 3 + f % 2)):   # bubbles
            p.put(ring(bx, by, 1.5, 1.5, 1), r['hi'])
        if ink:                                                                         # pen-nib crown
            nib = poly([(14, top - 7), (19, top - 7), (20, top - 2), (16.5, top + 3), (13, top - 2)])
            p.put(nib, GOLD); p.put(nib - shift(nib, -1, 0), GOLD_D); p.put(stroke((16.5, top - 3), (16.5, top + 2), 0.5), LN); p.dot(16, top - 5, LN)
            for dx, dy in ((2, top - 3 - f % 2), (29, top + 3 + f % 2), (4, 22 - f)):     # flying ink drops
                p.put(ell(dx, dy, 1.2, 1.4), r['base']); p.dot(dx, dy - 1, r['lt'])
        else:                                                                           # key cap sunk into its head
            cap = poly([(8, top - 4), (14, top - 5), (15, top + 1), (9, top + 2)])
            p.put(cap, CREAM); p.put(cap - shift(cap, -1, -1), CREAM_D); glyph(p, 't', 10, top - 3, LN)
            p.put(rect(8, top + 2, 15, top + 2) & body, r['lt'])
        p.eye(5, cy - 2, GOLD, 3, 3, brow=1); p.eye(11, cy - 3, GOLD, 3, 4, brow=-1)       # mismatched eyes
        mouth = rect(6, cy + 3, 15, cy + 4 + f % 2) | rect(7, cy + 5 + f % 2, 14, cy + 5 + f % 2)
        p.put(mouth, LN)
        for x in range(6, 16, 2):
            p.dot(x, cy + 3, r['hi'])
        p.put(ell(11, cy + 5 + f % 2, 2, 1), '#ff8fa8')                                  # tongue
        p.put({(5, cy + 6 + k) for k in range(1 + f % 3)}, r['lt'])                       # drool
        out.append(p.img(r['line']))
    return out


# 2 ── bug 딱정벌레: 딱지날개에 회로 무늬, 갈라진 뿔 / 핫픽스 무당벌레: 점무늬 등에 반창고
def beetle(color='#a08be8', eye='#ffd166', lady=False):
    r = ramp(color); out = []
    for f in range(4):
        p = Pad(); bob = f % 2
        for k, lx in enumerate((11, 17, 24)):                                           # three jointed legs with clawed feet
            up = (k + f) % 2; knee = (lx - 2, 26 - up); foot = (lx - 4 + up * 2, 30 - up)
            p.put(stroke((lx, 22), knee, 0.8) | stroke(knee, foot, 0.6), r['dk']); p.dot(foot[0] - 1, foot[1], r['dk'])
        if f % 2:                                                                        # wing tips buzzing out behind
            p.put(poly([(26, 12), (31, 9), (31, 15), (27, 17)]), '#cfeaff'); p.put(stroke((27, 14), (31, 11), 0.5), '#8fb8e0')
        shell = ell(20, 17 + bob, 10, 8.5)
        p.vol(shell, r)
        p.put(stroke((20, 9 + bob), (21, 25 + bob), 0.5), r['dk'])                        # seam between the wing cases
        p.put(stroke((12, 12 + bob), (16, 10 + bob), 0.6), r['hi'])
        if lady:
            for sx, sy, rr in ((15, 14, 1.8), (24, 13, 1.6), (26, 19, 1.8), (16, 21, 1.5), (22, 22, 1.3)):
                p.put(ell(sx, sy + bob, rr, rr) & shell, LN)
            band = poly([(21, 14 + bob), (27, 16 + bob), (26, 19 + bob), (20, 17 + bob)])   # sticking plaster
            p.put(band, CREAM); p.put(band - shift(band, 0, -1), CREAM_D); p.dot(23, 16 + bob, CREAM_D); p.dot(24, 17 + bob, CREAM_D)
        else:
            for a, b in (((14, 15), (18, 15)), ((18, 15), (18, 20)), ((23, 12), (26, 15)), ((23, 21), (27, 21)), ((23, 17), (23, 21))):   # circuit traces
                p.put(stroke((a[0], a[1] + bob), (b[0], b[1] + bob), 0.5) & shell, r['lt'])
            for nx, ny in ((14, 15), (18, 20), (26, 15), (27, 21), (23, 17)):
                p.dot(nx, ny + bob, r['hi'])
        thorax = ell(10, 19 + bob, 5.5, 5.5)
        p.vol(thorax, dict(r, base=r['sh'], lt=r['base'], sh=r['dk'], dk=r['dk']), 1)
        p.put(stroke((8, 15 + bob), (13, 17 + bob), 0.5), r['lt'])
        head = ell(5, 22 + bob, 3.5, 3.5)
        p.put(head, r['dk']); p.put(rect(3, 21 + bob, 5, 22 + bob), eye); p.dot(4, 21 + bob, LN); p.dot(4, 22 + bob, LN)
        p.put(stroke((3, 24 + bob), (1, 27 + bob - f % 2), 0.6) | stroke((5, 25 + bob), (4, 28 + bob), 0.6), LN)   # mandibles
        if lady:
            p.put(stroke((5, 19 + bob), (2, 13 + bob - f % 2), 0.5) | stroke((7, 18 + bob), (8, 11 + bob), 0.5), r['dk'])
            p.put(ell(2, 12 + bob - f % 2, 1, 1) | ell(8, 10 + bob, 1, 1), eye)
        else:
            horn = poly([(7, 19 + bob), (3, 9 + bob), (1, 8 + bob), (3, 14 + bob), (5, 20 + bob)])
            p.put(horn, r['sh']); p.put(stroke((2, 9 + bob), (0, 5 + bob), 0.7) | stroke((3, 9 + bob), (6, 5 + bob), 0.7), r['sh'])
            p.put(stroke((3, 10 + bob), (5, 17 + bob), 0.5), r['lt']); p.dot(0, 5 + bob, r['hi']); p.dot(6, 5 + bob, r['hi'])
        out.append(p.img(r['line']))
    return out


# 3 ── NaN 글리치: 금 간 화면에 깨진 표정이 뜬 떠다니는 모니터, 케이블 꼬리 / 널 포인터 블록: 빈 화면에 화살표 커서
def glitch(color='#63d2d6', accent='#ff6fb0', null=False):
    r = ramp(color); out = []
    for f in range(4):
        p = Pad(); bob = [0, -1, 0, 1][f]; y0 = 7 + bob
        p.put(stroke((21, y0 + 17), (25, y0 + 21), 0.6) | stroke((25, y0 + 21), (22 + f % 2, y0 + 24), 0.6), r['dk'])   # cable tail
        p.put(rect(20 + f % 2, y0 + 24, 23 + f % 2, y0 + 25), CREAM_D); p.dot(20 + f % 2, y0 + 26, GOLD); p.dot(22 + f % 2, y0 + 26, GOLD)   # plug
        p.put(stroke((10, y0), (7, y0 - 5), 0.5) | stroke((16, y0), (19, y0 - 5), 0.5), r['dk'])            # antennae
        p.dot(7, y0 - 6, accent if f % 2 else r['hi']); p.dot(19, y0 - 6, r['hi'] if f % 2 else accent)
        side = poly([(22, y0 + 1), (26, y0 - 2), (26, y0 + 14), (22, y0 + 18)])
        topf = poly([(5, y0 + 1), (9, y0 - 2), (26, y0 - 2), (22, y0 + 1)])
        p.put(side, r['sh']); p.put(topf, r['lt'])
        front = rect(5, y0 + 1, 22, y0 + 18) - {(5, y0 + 1), (5, y0 + 18)}
        p.put(front, r['base']); p.put(rect(5, y0 + 17, 22, y0 + 18) & front, r['sh'])
        for vy in (y0 + 3, y0 + 6, y0 + 9):                                             # vents on the side
            p.put(rect(24, vy, 25, vy), r['dk'])
        screen = rect(7, y0 + 3, 20, y0 + 14)
        p.put(screen, '#141c44'); p.put(rect(7, y0 + 3, 20, y0 + 3) | rect(7, y0 + 3, 7, y0 + 14), '#0a0f2c')
        for sy in range(y0 + 5, y0 + 14, 3):
            p.put(rect(8, sy, 20, sy), '#1d2a5e')
        if null:
            cur = poly([(10, y0 + 5), (10, y0 + 12), (12, y0 + 10), (14, y0 + 13), (15, y0 + 12), (13, y0 + 9), (16, y0 + 9)])   # arrow cursor
            p.put(cur, accent); p.put(rect(17, y0 + 11, 19, y0 + 11) if f % 2 else set(), accent)
        else:
            p.put(rect(9, y0 + 6, 11, y0 + 8), accent); p.dot(10, y0 + 7, '#141c44')         # one round eye…
            for k in range(3):                                                           # …and one crossed out
                p.dot(15 + k, y0 + 6 + k, accent); p.dot(17 - k, y0 + 6 + k, accent)
            for k, x in enumerate(range(9, 19)):                                         # jagged mouth
                p.dot(x, y0 + 11 + (k + f) % 2, accent)
        p.put(stroke((20, y0 + 3), (17, y0 + 6), 0.5) | stroke((17, y0 + 6), (19, y0 + 9), 0.5), r['hi'])    # cracked glass
        p.put(rect(7, y0 + 16, 8, y0 + 16), GOLD); p.dot(10, y0 + 16, accent)                # buttons
        img_rows = [y0 + 8 + f, y0 + 9 + f]                                              # torn slices slide sideways
        for y in img_rows:
            row = {x: p.buf[(x, y)] for x in range(S) if (x, y) in p.buf}
            for x in row:
                p.buf.pop((x, y))
            for x, c in row.items():
                p.buf[(x + (2 if f % 2 else -2), y)] = c
        for gx, gy in ((2, y0 + 4 + f * 2), (29, y0 + 12 - f), (3, y0 + 15 - f)):          # stray pixels
            p.dot(gx, gy, accent if (gx + f) % 2 else r['hi'])
        p.put(rect(9, 30, 19, 30), r['dk'])                                              # shadow strip under the hover
        out.append(p.img(r['line']))
    return out


# 4 ── 404 유령: 찢어진 천, 퀭한 눈, 물음표가 적힌 찢긴 쪽지 / 500 원혼: 머리 위 불꽃과 송곳니, 느낌표 쪽지
def ghost(color='#e6e3ff', glow='#7fe0ff', rage=False):
    r = ramp(color); out = []
    for f in range(4):
        p = Pad(); bob = [0, -1, -2, -1][f]; cy = 13 + bob
        tail = poly([(22, cy + 6), (30, cy + 9 + f % 2), (27, cy + 12), (23, cy + 12)])   # wisp trailing behind
        body = ell(15, cy, 9, 9.5) | rect(6, cy, 24, cy + 11) | tail
        for i, tx in enumerate(range(6, 25, 4)):                                         # torn hem
            body |= poly([(tx, cy + 11), (tx + 2, cy + 15 + (i + f) % 2 * 2), (tx + 4, cy + 11)])
        p.vol(body, r)
        for fx in (10, 15, 20):                                                          # folds in the sheet
            p.put(stroke((fx, cy + 5), (fx + (1 if fx > 12 else 0), cy + 12), 0.5) & body, r['sh'])
        p.put(stroke((9, cy - 7), (12, cy - 8), 0.6), r['hi'])
        p.put(ell(4, cy + 4, 3, 2) | ell(7, cy + 9, 2.6, 2), r['base'])                    # reaching arms
        p.put(ell(4, cy + 5, 3, 1.2) | ell(7, cy + 10, 2.6, 1), r['sh']); p.dot(1, cy + 3, r['base']); p.dot(1, cy + 5, r['base'])
        for ex in (9, 15):                                                               # hollow sockets with a faint glow
            p.put(ell(ex + 1, cy - 1, 1.9, 2.6), LN); p.dot(ex + 1, cy - (2 if f < 2 else 1), glow); p.dot(ex + 1, cy + 2, r['sh'])
        p.put(ell(13, cy + 5, 2.2, 2.6 + (f % 2) * 0.6), LN); p.dot(13, cy + 6, '#ff8fa8' if rage else r['dk'])
        if rage:
            p.put(stroke((8, cy - 5), (12, cy - 3), 0.5) | stroke((18, cy - 5), (14, cy - 3), 0.5), LN)
            p.dot(12, cy + 3, r['hi']); p.dot(14, cy + 3, r['hi'])                         # fangs
            for i, (fx, h) in enumerate(((10, 5), (14, 8), (18, 6), (21, 4))):             # flames on its head
                hh = h + (i + f) % 2 * 2
                fl = poly([(fx - 2, cy - 8), (fx, cy - 8 - hh), (fx + 2, cy - 8)])
                p.put(fl, '#ff7a3b'); p.put(poly([(fx - 1, cy - 8), (fx, cy - 8 - hh // 2), (fx + 1, cy - 8)]), GOLD)
        nx, ny = 23, 2 + [0, 1, 0, -1][f]                                                # torn note floating beside it
        note = poly([(nx, ny), (nx + 7, ny + 1), (nx + 6, ny + 8), (nx + 3, ny + 7), (nx, ny + 9)])
        p.put(note, CREAM); p.put(note - shift(note, -1, -1), CREAM_D)
        if rage:
            p.put(rect(nx + 3, ny + 2, nx + 3, ny + 4), '#e0364f'); p.dot(nx + 3, ny + 6, '#e0364f')
        else:
            p.put({(nx + 2, ny + 2), (nx + 3, ny + 2), (nx + 4, ny + 3), (nx + 3, ny + 4), (nx + 3, ny + 6)}, LN)
        for sx, sy in ((3, cy + 14 - f), (27, cy - 6 + f)):                                # drifting motes
            p.dot(sx, sy, glow)
        out.append(p.img(r['line']))
    return out


# 5 ── 캐시 박쥐: 발로 플로피 디스크를 움켜쥠 / 메모리 누수 박쥐: 구멍 난 날개에서 방울이 샘
def bat(color='#6a70b8', eye='#ffd166', leak=False):
    r = ramp(color); out = []
    for f in range(4):
        p = Pad(); lift = [0, -4, -7, -3][f]; cy = 13 + [0, 1, 2, 1][f]
        for sd in (-1, 1):                                                               # wings with finger bones
            sx = 16 + sd * 4
            tip = (16 + sd * 15, cy - 2 + lift)
            mid = (16 + sd * 10, cy + 6 + lift // 2)
            wing = poly([(sx, cy - 3), tip, (tip[0] - sd * 1, tip[1] + 6), mid, (16 + sd * 7, cy + 9 + lift // 3), (sx, cy + 6)])
            p.put(wing, r['sh'])
            p.put(wing - shift(wing, 0, -2), r['dk'])                                     # scalloped lower edge
            for pt in (tip, (tip[0] - sd, tip[1] + 6), mid):
                p.put(stroke((sx, cy - 2), pt, 0.5), r['base'])
            p.dot(tip[0], tip[1] - 1, r['hi'])
            if leak and sd > 0:
                hole = ell(16 + sd * 9, cy + 2 + lift // 2, 1.6, 1.6)
                p.cut(hole & set(p.buf))
        body = ell(16, cy + 3, 5, 6.5)
        p.vol(body, r, 1)
        for k, fx in enumerate(range(13, 20)):                                           # chest fluff
            p.dot(fx, cy + 1 + k % 2, r['hi'])
        p.put(rect(14, cy + 3, 18, cy + 3), r['lt'])
        head = ell(16, cy - 4, 5.5, 4.8)
        for sd in (-1, 1):                                                               # tall ears
            ear = poly([(16 + sd * 2, cy - 7), (16 + sd * 6, cy - 12), (16 + sd * 6, cy - 5)])
            p.put(ear, r['base']); p.put(poly([(16 + sd * 4, cy - 8), (16 + sd * 5, cy - 10), (16 + sd * 5, cy - 7)]), '#ff9cc0')
        p.vol(head, r, 1)
        p.eye(12, cy - 5, eye, 3, 3, brow=1); p.eye(18, cy - 5, eye, 3, 3, brow=-1)
        p.put(rect(15, cy - 2, 17, cy - 2), LN); p.dot(16, cy - 3, '#ff9cc0')              # nose and mouth
        p.dot(15, cy - 1, r['hi']); p.dot(17, cy - 1, r['hi'])                              # fangs
        p.put(stroke((14, cy + 9), (13, cy + 11), 0.5) | stroke((18, cy + 9), (19, cy + 11), 0.5), r['dk'])
        if leak:
            for k, (dx, dy) in enumerate(((25, cy + 8), (27, cy + 13), (24, cy + 18))):     # drops leaking from the torn wing
                yy = dy + (f * 2 + k * 3) % 8
                if yy < 31:
                    p.put({(dx, yy), (dx, yy + 1)}, '#7fe0ff'); p.dot(dx, yy - 1, '#cfeaff')
        else:                                                                            # floppy disk held in its feet
            dy = cy + 11
            disk = rect(13, dy, 19, dy + 6)
            p.put(disk, '#4a5578'); p.put(rect(14, dy, 18, dy + 2), '#c9d2ea'); p.put(rect(17, dy, 17, dy + 1), '#4a5578')
            p.put(rect(14, dy + 4, 18, dy + 6), CREAM); p.put(rect(15, dy + 5, 17, dy + 5), CREAM_D); p.dot(19, dy, '#2f3858')
        out.append(p.img(r['line']))
    return out


# 6 ── 레거시 버섯: 이끼와 금이 간 갓, 지팡이, 흰 수염, 곁에 돋은 새끼 버섯 / 스파게티 버섯: 갓에 얽힌 면발과 미트볼, 꽂힌 포크
def mushroom(color='#e2586c', stem='#f3e6d0', pasta=False):
    r = ramp(color); st = ramp(stem); out = []
    for f in range(4):
        p = Pad(); bob = f % 2
        if not pasta:                                                                    # walking stick
            p.put(stroke((6, 19 + bob), (4, 30), 0.6), '#8a5a3c'); p.put(stroke((6, 19 + bob), (4, 17 + bob), 0.6) | stroke((4, 17 + bob), (3, 19 + bob), 0.5), '#8a5a3c')
        baby = ell(27, 25, 3, 2.2) & rect(0, 0, 31, 25)                                    # little one sprouting at its side
        p.put(rect(26, 25, 28, 29), st['base']); p.put(rect(28, 25, 28, 29), st['sh']); p.put(baby, r['base']); p.dot(26, 24, r['hi']); p.put(rect(24, 25, 30, 25), r['dk'])
        body = ell(16, 23 + bob, 6.5, 6.5) | rect(11, 23 + bob, 21, 29)
        p.vol(body, st)
        p.put(rect(11, 30, 14, 30) | rect(18, 30, 21, 30), st['dk'])                       # feet
        p.put(ell(9, 21 + bob, 2, 1.6) | ell(23, 22 + bob, 2, 1.6), st['base'])             # stubby arms
        cap = (ell(16, 13 + bob, 13, 9.5) & rect(0, 0, 31, 15 + bob)) | rect(3, 15 + bob, 29, 16 + bob)
        p.vol(cap, r)
        p.put(rect(4, 17 + bob, 28, 17 + bob), r['dk'])
        for gx in range(6, 28, 3):                                                       # gills under the brim
            p.dot(gx, 17 + bob, st['sh'])
        for sx, sy, rr in ((9, 10, 2.2), (17, 7, 2.6), (24, 12, 1.8), (13, 13, 1.2)):       # pale spots
            sp = ell(sx, sy + bob, rr, rr * 0.8) & cap
            p.put(sp, r['hi']); p.put(sp - shift(sp, -1, -1), r['lt'])
        p.put(stroke((6, 8 + bob), (9, 6 + bob), 0.6), r['hi'])
        if pasta:
            noodle, noodle_d = '#ffe9a8', '#e0bd62'
            for i in range(4):                                                           # noodles draped over the cap
                x0 = 5 + i * 6
                for k in range(8):
                    yy = 5 + bob + abs((k + i * 2) % 6 - 3) + i % 2
                    p.dot(x0 + k, yy, noodle); p.dot(x0 + k, yy + 1, noodle_d)
            for lx, ly in ((4, 15), (10, 16), (22, 16), (28, 15)):                         # strands hanging off the brim
                p.put(rect(lx, ly + bob, lx, ly + bob + 3 + (lx + f) % 2), noodle)
            p.put(ell(18, 4 + bob, 2.6, 2.2), '#8a4a2c'); p.dot(17, 3 + bob, '#c97a4a'); p.dot(19, 5 + bob, '#5e2f1a')   # meatball
            p.put(stroke((25, 8 + bob), (29, 0 + bob), 0.5), '#b8c0d6')                     # fork stuck in the cap
            for k in (-1, 0, 1):
                p.put(stroke((29 + k, 0 + bob), (29 + k, -1 + bob), 0.5), '#b8c0d6'); p.dot(29 + k, 1 + bob - 2, '#e3e8f5')
        else:
            p.put(stroke((20, 4 + bob), (22, 9 + bob), 0.5) | stroke((22, 9 + bob), (20, 12 + bob), 0.5) | stroke((22, 9 + bob), (25, 10 + bob), 0.5), r['dk'])   # crack
            for mx, my in ((24, 6), (26, 8), (22, 5), (27, 10)):                           # moss
                p.put(ell(mx, my + bob, 1.4, 1.1) & cap, '#7fb86a'); p.dot(mx, my + bob - 1, '#b5dc8f')
        p.eye(11, 20 + bob, GOLD, 3, 2, brow=1); p.eye(17, 20 + bob, GOLD, 3, 2, brow=-1)
        if pasta:
            p.put(rect(13, 24 + bob, 17, 25 + bob), LN); p.put(rect(14, 26 + bob, 14, 28 + bob + f % 2), '#ffe9a8')      # slurping a noodle
        else:
            beard = poly([(11, 23 + bob), (21, 23 + bob), (19, 27 + bob), (16, 29 + bob + f % 2), (13, 27 + bob)])
            p.put(beard, '#fbfbff'); p.put(beard - shift(beard, -1, -1), '#c5cbe3'); p.put(rect(15, 24 + bob, 17, 24 + bob), LN)
        if f % 2:                                                                        # spores
            p.dot(2, 6, r['hi']); p.dot(30, 9, r['hi'])
        out.append(p.img(r['line']))
    return out


# 7 ── 감시 눈알: 카메라 렌즈 홍채, 녹화등 안테나, 신경 다발 / 데드락 눈알: 세로 동공에 사슬로 매단 자물쇠
def eye(color='#f2a7c3', iris='#3aa0d8', lock=False):
    r = ramp(color); ir = ramp(iris); wh = ramp('#f7f1ea'); out = []
    for f in range(4):
        p = Pad(); bob = [0, -1, 0, 1][f]; cy = 14 + bob
        for i, tx in enumerate((11, 15, 19, 22)):                                        # nerve tentacles
            sway = ((f + i) % 2) * 2 - 1
            p.put(stroke((tx, cy + 8), (tx + sway, cy + 12), 0.8) | stroke((tx + sway, cy + 12), (tx - sway, cy + 15 - i % 2), 0.6), r['sh'])
            p.dot(tx - sway, cy + 16 - i % 2, r['dk'])
        ball = ell(15, cy, 10, 10)
        p.vol(ball, wh)
        for (a, b, c) in (((25, cy - 3), (21, cy - 2), (19, cy - 4)), ((25, cy + 3), (21, cy + 2), (20, cy + 5)), ((23, cy + 7), (20, cy + 5), (18, cy + 7))):   # veins
            p.put((stroke(a, b, 0.5) | stroke(b, c, 0.5)) & ball, '#e0566c')
        blink = f == 3
        ring_o = ell(10, cy, 5.5, 6.5) & ball
        p.put(ring_o, ir['dk']); p.put(ell(10, cy, 4.5, 5.5) & ball, ir['base']); p.put(ring(10, cy, 3.5, 4.5, 1) & ball, ir['lt'])
        if lock:
            p.put(ell(9.5, cy, 1.2, 4.5), LN)                                              # slit pupil
        else:
            p.put(ell(9.5, cy, 2.2, 3), LN); p.put(ring(9.5, cy, 2.2, 3, 1), ir['dk'])        # lens barrel
        p.dot(8, cy - 3, wh['hi']); p.dot(7, cy - 2, wh['hi']); p.dot(11, cy + 3, ir['hi'])
        lid = (ell(15, cy, 10, 10) & rect(0, 0, 31, cy - (5 if not blink else 1)))          # heavy upper lid
        p.put(lid, r['base']); p.put(lid - shift(lid, 2, 2), r['lt']); p.put(lid - shift(lid, 0, -1), r['dk'])
        low = ell(15, cy, 10, 10) & rect(0, cy + 8, 31, 31)
        p.put(low, r['sh'])
        for lx in (7, 11, 16, 21):                                                       # lashes
            p.put(stroke((lx, cy - 9 + (lx > 12) + (lx > 18) * 2), (lx - 1, cy - 12 + (lx > 12) + (lx > 18) * 2), 0.5), r['dk'])
        if lock:
            for k in range(4):                                                           # chain and padlock
                p.dot(24 + k % 2, cy + 9 + k, '#b8c0d6')
            ly = cy + 13
            p.put(ring(25, ly, 2.2, 2.2, 1) & rect(0, 0, 31, ly), '#b8c0d6'); pl = rect(22, ly, 28, ly + 5)
            p.put(pl, GOLD); p.put(rect(22, ly + 4, 28, ly + 5) | rect(28, ly, 28, ly + 5), GOLD_D); p.put({(25, ly + 2), (25, ly + 3)}, LN)
        else:
            p.put(stroke((22, cy - 8), (26, cy - 13), 0.5), r['dk'])                        # antenna with a recording light
            p.put(ell(26.5, cy - 13.5, 1.2, 1.2), '#ff3b4e' if f % 2 == 0 else '#8a2030')
            if f % 2 == 0:
                p.dot(29, cy - 15, '#ff8f9c'); p.dot(24, cy - 16, '#ff8f9c')
        out.append(p.img(r['line']))
    return out


# 8 ── 린트 가시공: 보풀이 인 털뭉치에 금속 가시, 실오라기, 경고 딱지 / 컴파일 에러 가시공: X 딱지와 튀는 불똥
def spike(color='#9aa3c7', tip='#e8ecfa', eye='#ff5f7a', n=8, error=False):
    r = ramp(color); out = []
    for f in range(4):
        p = Pad(); rot = f * math.pi / (2 * n); cx, cy = 16, 16
        for k in range(n):                                                               # spikes turn with the roll
            a = rot + k * 2 * math.pi / n; ca, sa = math.cos(a), math.sin(a); L = 14 if k % 2 == 0 else 11
            base_l = (cx + ca * 6 - sa * 2.6, cy + sa * 6 + ca * 2.6); base_r = (cx + ca * 6 + sa * 2.6, cy + sa * 6 - ca * 2.6)
            sp = poly([base_l, (cx + ca * L, cy + sa * L), base_r])
            p.put(sp, r['sh']); p.put(stroke((cx + ca * 7, cy + sa * 7), (cx + ca * L, cy + sa * L), 0.5), r['lt'])
            p.dot(cx + ca * L, cy + sa * L, tip); p.dot(cx + ca * (L - 1), cy + sa * (L - 1), tip)
        core = ell(cx, cy, 8.5, 8.5)
        for k in range(20):                                                              # fuzzy edge
            a = k * 2 * math.pi / 20 + rot * 2
            core |= {(round(cx + math.cos(a) * (9 + k % 2)), round(cy + math.sin(a) * (9 + k % 2)))}
        p.vol(core, r)
        p.put(stroke((10, 10), (13, 9), 0.6), r['hi'])
        for k in range(9):                                                               # woolly texture
            a = k * 2.4 + 0.5; rr = 3 + (k * 5) % 5
            p.dot(cx + math.cos(a) * rr + 2, cy + math.sin(a) * rr + 2, r['sh'])
        if error:
            for (a, b) in (((3, 4), (6, 7)), ((6, 4), (3, 7))):                            # sparks flying off
                if f % 2:
                    p.put(stroke(a, b, 0.5), GOLD)
            p.dot(28, 5 + f, GOLD); p.dot(27, 27 - f, '#ff7a3b')
        else:
            for i, (tx, ty, col) in enumerate(((22, 8, '#ff9cc0'), (8, 23, '#7fe0ff'), (23, 23, '#ffe08a'))):   # caught threads
                p.put(stroke((tx, ty), (tx + 2, ty - 2 + (f + i) % 2), 0.5) | stroke((tx + 2, ty - 2 + (f + i) % 2), (tx + 4, ty), 0.5), col)
        p.eye(10, 14, eye, 3, 3, brow=1); p.eye(16, 14, eye, 3, 3, brow=-1)
        p.put(rect(11, 19, 18, 20), LN)
        for x in range(11, 19, 2):                                                       # gritted teeth
            p.dot(x, 19, r['hi']); p.dot(x + 1, 20, r['hi'])
        if error:                                                                        # red cross sticker
            st = ell(22, 21, 3.4, 3.4); p.put(st, '#fbfbff'); p.put(st - shift(st, -1, -1), '#c5cbe3')
            for k in range(-2, 3):
                p.dot(22 + k, 21 + k, '#e0364f'); p.dot(22 + k, 21 - k, '#e0364f')
        else:                                                                            # warning sticker
            tri = poly([(22, 18), (26, 24), (18, 24)]); p.put(tri, GOLD); p.put(rect(18, 24, 26, 24), GOLD_D)
            p.put({(22, 20), (22, 21)}, LN); p.dot(22, 23, LN)
        out.append(p.img(r['line']))
    return out


BRACE = [(4, 0), (8, 0), (8, 2), (6, 2), (6, 5), (4, 6.5), (6, 8), (6, 11), (8, 11), (8, 13), (4, 13), (3, 12), (3, 8.5), (0, 6.5), (3, 4.5), (3, 1)]
BRACKET = [(2, 0), (8, 0), (8, 2), (5, 2), (5, 11), (8, 11), (8, 13), (2, 13)]


# 9 ── 중괄호 게: 집게가 { } 모양, 따개비 붙은 등딱지, 눈자루, 입가의 거품 / 대괄호 게: [ ] 집게와 각진 등딱지
def crab(color='#f29c50', square=False):
    r = ramp(color); glyph_pts = BRACKET if square else BRACE; out = []
    for f in range(4):
        p = Pad(); bob = f % 2; snap = [0, 1, 0, -1][f]
        for sd in (-1, 1):                                                               # three walking legs a side
            for k in range(3):
                up = (k + f + (sd > 0)) % 2; hx = 16 + sd * (5 + k * 2)
                knee = (hx + sd * 3, 25 - up * 2); foot = (hx + sd * 5, 30 - up)
                p.put(stroke((hx, 23 + bob), knee, 0.8) | stroke(knee, foot, 0.6), r['dk'])
        for sd in (-1, 1):                                                               # arms holding up the brace claws
            ox, oy = (16 + sd * 11, 3 + bob + (snap if sd < 0 else -snap))
            p.put(stroke((16 + sd * 7, 19 + bob), (16 + sd * 10, 15 + bob), 1.1), r['sh'])
            pts = [(ox + (x - 4) * (1 if sd < 0 else -1), oy + y) for x, y in glyph_pts]
            claw = poly(pts)
            p.vol(claw, r, 1)
            p.dot(ox - sd * 2, oy + 1, r['hi'])
        if square:
            shell = rect(8, 16 + bob, 24, 26 + bob) - {(8, 16 + bob), (24, 16 + bob), (8, 26 + bob), (24, 26 + bob)}
        else:
            shell = ell(16, 21 + bob, 9.5, 6.5)
        p.vol(shell, r)
        for k, ax in enumerate((11, 16, 21)):                                            # plates across the shell
            p.put(stroke((ax, 16 + bob), (ax + (k - 1), 20 + bob), 0.5) & shell, r['sh'])
        p.put(stroke((10, 17 + bob), (14, 16 + bob), 0.6) & shell, r['hi'])
        for bx, by in ((20, 18), (23, 21), (18, 16)):                                      # barnacles
            p.put(ell(bx, by + bob, 1.3, 1.1) & shell, CREAM); p.dot(bx, by + bob, CREAM_D)
        for sd in (-1, 1):                                                               # eyes on stalks
            ex = 16 + sd * 3
            p.put(stroke((ex, 16 + bob), (ex, 12 + bob), 0.6), r['sh'])
            p.put(ell(ex, 11 + bob, 1.8, 1.8), GOLD); p.put({(ex, 10 + bob), (ex, 11 + bob), (ex, 12 + bob)}, LN)
        p.put(rect(13, 23 + bob, 19, 23 + bob), LN); p.put(rect(14, 24 + bob, 18, 24 + bob), r['dk'])    # mouth
        for k, (fx, fy) in enumerate(((12, 24), (11, 22), (10, 25))):                       # foam bubbles
            if (k + f) % 3:
                p.dot(fx - f % 2, fy + bob - f % 3, '#fbfbff')
        out.append(p.img(r['line']))
    return out


# 10 ── while 지렁이: 제 꼬리를 물듯 한 바퀴 말린 몸, 꼬리 끝은 되돌이 화살표 / for 지네: 마디마다 다리와 등가시, 숫자 점
def worm(color='#f58fb0', accent='#ffd166', legs=False):
    r = ramp(color); belly = ramp(_hex(*colorsys.hls_to_rgb(_hls(color)[0], min(0.9, _hls(color)[1] + 0.16), _hls(color)[2] * 0.7))); out = []
    for f in range(4):
        p = Pad(); segs = []
        if legs:                                                                         # crawling S-wave
            for i in range(9):
                segs.append((6 + i * 2.7 + (1 if i else 0), 23 + math.sin(i * 0.9 + f * math.pi / 2) * 2.2 - (3 if i == 0 else 0), 4.6 if i == 0 else 3.3 - i * 0.12))
        else:                                                                            # one full loop, then the tail swings forward
            segs.append((6, 21, 4.8)); segs.append((11, 25, 3.3))
            for i in range(9):
                a = math.pi / 2 + i * 2 * math.pi / 9 + f * 0.12
                segs.append((19 + math.cos(a) * 7, 17 + math.sin(a) * 7, 3.1 - i * 0.08))
            segs.append((26, 26, 2.2))
        order = list(enumerate(segs))[::-1]
        for i, (x, y, rad) in order:                                                     # tail first so the head overlaps
            if legs and i > 0:
                sw = ((i + f) % 2) * 2 - 1
                p.put(stroke((x, y + rad - 1), (x + sw, y + rad + 2), 0.5), r['dk']); p.put(stroke((x, y - rad + 1), (x, y - rad - 2), 0.6), accent)
            seg = ell(x, y, rad, rad)
            p.vol(seg, r, 1)
            p.put(seg & shift(seg, 0, -2) & rect(0, int(y), 31, 31), belly['base'])          # paler underside
            p.put(ring(x, y, rad, rad, 1) & rect(int(x + rad - 1), 0, 31, 31), r['dk'])      # ring between segments
            if legs and i > 0 and i < 6:
                for k in range(min(i, 3)):                                               # counter pips: 1, 2, 3…
                    p.dot(x - 1 + k, y - 1, r['hi'])
        if not legs:                                                                     # tail tip ends in a return arrow
            tx, ty = 27, 27
            p.put(stroke((tx, ty), (tx - 5, ty + 2), 0.6), accent); p.put(poly([(tx - 5, ty), (tx - 8, ty + 2), (tx - 5, ty + 4)]), accent)
        hx, hy, hr = segs[0]
        p.eye(hx - 4, hy - 2, accent, 3, 4, brow=1); p.dot(hx + 2, hy + 1, '#ff9cc0'); p.dot(hx + 3, hy + 1, '#ff9cc0')
        p.put(rect(int(hx - 4), int(hy + 3), int(hx), int(hy + 3)), LN); p.dot(hx - 3, hy + 4, r['hi']); p.dot(hx - 1, hy + 4, r['hi'])
        p.put(stroke((hx - 1, hy - hr), (hx - 3, hy - hr - 3 + f % 2), 0.5) | stroke((hx + 1, hy - hr), (hx + 1, hy - hr - 4 + (f + 1) % 2), 0.5), r['dk'])   # feelers
        p.dot(hx - 3, hy - hr - 4 + f % 2, accent); p.dot(hx + 1, hy - hr - 5 + (f + 1) % 2, accent)
        if legs:
            p.put(stroke((hx - 3, hy + 3), (hx - 5, hy + 5), 0.5) | stroke((hx - 1, hy + 4), (hx - 2, hy + 6), 0.5), LN)   # mandibles
        out.append(p.img(r['line']))
    return out


KINDS = [
    ('slime', '오타 슬라임', lambda: slime()),
    ('beetle', 'bug 딱정벌레', lambda: beetle()),
    ('glitch', 'NaN 글리치', lambda: glitch()),
    ('ghost', '404 유령', lambda: ghost()),
    ('bat', '캐시 박쥐', lambda: bat()),
    ('mushroom', '레거시 버섯', lambda: mushroom()),
    ('eye', '감시 눈알', lambda: eye()),
    ('spike', '린트 가시공', lambda: spike()),
    ('crab', '중괄호 게', lambda: crab()),
    ('worm', 'while 지렁이', lambda: worm()),
    ('slime-ink', '잉크 슬라임', lambda: slime('#5b6fd6', ink=True)),
    ('beetle-lady', '핫픽스 무당벌레', lambda: beetle('#e8505f', '#7fe0b0', lady=True)),
    ('glitch-null', '널 포인터 블록', lambda: glitch('#b06ff0', '#7fe0b0', null=True)),
    ('ghost-500', '500 원혼', lambda: ghost('#ffb3a8', '#ff3b4e', rage=True)),
    ('bat-leak', '메모리 누수 박쥐', lambda: bat('#58b889', '#ff6b81', leak=True)),
    ('mushroom-spaghetti', '스파게티 버섯', lambda: mushroom('#f2c14e', '#f7efe0', pasta=True)),
    ('eye-deadlock', '데드락 눈알', lambda: eye('#8d7bd6', '#ffd166', lock=True)),
    ('spike-error', '컴파일 에러 가시공', lambda: spike('#e8505f', '#ffd166', '#ffd166', n=10, error=True)),
    ('crab-square', '대괄호 게', lambda: crab('#4fc1c9', square=True)),
    ('worm-for', 'for 지네', lambda: worm('#9be06f', '#ff6b81', legs=True)),
]

if __name__ == '__main__':
    import sys
    o = Image.new('RGBA', (S * 4 * 5, S * 4 * 4), (126, 132, 150, 255))
    fi = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    for i, (k, n, mk) in enumerate(KINDS):
        o.alpha_composite(mk()[fi].resize((S * 4, S * 4), Image.NEAREST), ((i % 5) * S * 4, (i // 5) * S * 4))
    o.save(sys.argv[1])
