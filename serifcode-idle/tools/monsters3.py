"""Detailed bosses (44x44, four frames) and the great dragon (64x64, six frames), facing left.

Same style and toolkit as monsters2.py: tinted outline, hue-shifted five-tone ramps, slit-pupil eyes,
and props that carry each boss's name.
"""
import math
from PIL import Image
from ran64 import ell, ring, stroke, poly, rect, shift
from monsters2 import Pad, ramp, glyph, LN, CREAM, CREAM_D, GOLD, GOLD_D

B = 44
RED, PINK, CYAN, STEEL, STEEL_D = '#e0364f', '#ff9cc0', '#7fe0ff', '#b8c0d6', '#7a84a3'
NOODLE, NOODLE_D = '#ffe9a8', '#e0bd62'


def scales(p, shape, c, step=4):
    """Little v-shaped scale marks over the shaded part of a shape."""
    inner = shape & shift(shape, 2, 2)
    for (x, y) in inner:
        if y % 3 == 0 and (x + (y // 3) % 2 * 2) % step == 0:
            for q in ((x, y), (x + 2, y), (x + 1, y + 1)):
                if q in inner:
                    p.buf[q] = c


def claws(p, x, y, n=3, c=CREAM, d=-1, gap=3):
    for k in range(n):
        p.put({(x + k * gap, y - 1), (x + k * gap + 1, y - 1), (x + k * gap, y), (x + k * gap + d, y + 1)}, c)


# 1 ── 사라진 세미콜론: 복면을 쓰고 달아나는 세미콜론. 텍스트 커서를 지팡이처럼 들고, 발밑엔 빨간 오류 밑줄
def boss_semicolon():
    r = ramp('#c9b8ff'); out = []
    for f in range(4):
        p = Pad(B); bob = [0, -1, -2, -1][f]
        for x in range(5, 40):                                                           # red squiggle underline
            p.spark(x, 42 - ((x + f) % 4 < 2), RED)
        for k in range(6):                                                               # dotted hole where it used to be
            if (k + f) % 2:
                p.spark(37 + k % 2 * 3, 6 + k * 6, r['sh'])
        tail = poly([(15, 30 + bob), (31, 27 + bob), (30, 35 + bob), (24, 39 + bob), (16, 41 + bob - f % 2), (12, 40 + bob), (18, 36 + bob)])
        body = ell(22, 28 + bob, 9.5, 8) | tail
        p.vol(body, r, 3)
        p.put(stroke((15, 24 + bob), (19, 22 + bob), 0.7), r['hi'])
        for k in range(3):                                                               # body dissolving into pixels
            p.spark(33 + k * 2, 30 + bob + (k + f) % 3 * 2, r['base']); p.spark(34 + k * 2, 36 + bob - (k + f) % 2 * 2, r['lt'])
        p.put(rect(15, 29 + bob, 26, 30 + bob), LN)                                        # stitched grin
        for x in range(15, 27, 2):
            p.dot(x, 29 + bob, r['hi']); p.dot(x + 1, 30 + bob, r['hi'])
        p.put(stroke((8, 5 + bob), (8, 37 + bob), 0.6), CREAM)                             # I-beam text cursor held as a staff
        p.put(rect(6, 4 + bob, 10, 4 + bob) | rect(6, 38 + bob, 10, 38 + bob), CREAM); p.put(rect(9, 6 + bob, 9, 36 + bob), CREAM_D)
        if f % 2 == 0:
            p.spark(5, 2 + bob, CYAN); p.spark(11, 2 + bob, CYAN); p.spark(8, 1 + bob, CYAN)
        p.put(ell(10, 26 + bob, 2.6, 2.2), r['lt']); p.put(ell(10, 27 + bob, 2.6, 1.2), r['sh'])     # hand on the staff
        p.put(ell(33, 24 + bob - f % 2, 2.4, 2), r['base']); p.put(ell(33, 25 + bob - f % 2, 2.4, 1), r['sh'])
        head = ell(22, 11 + bob, 8.5, 8)
        p.vol(head, r, 3)
        p.put(stroke((16, 6 + bob), (20, 4 + bob), 0.7), r['hi']); p.dot(15, 8 + bob, r['hi'])
        mask = head & rect(0, 9 + bob, 43, 13 + bob)                                       # bandit mask with knotted ends
        p.put(mask, '#3a3560'); p.put(mask & rect(0, 13 + bob, 43, 13 + bob), '#262248')
        kn = (31, 11 + bob)
        p.put(stroke(kn, (36, 8 + bob + f % 2), 1.0, 0.6) | stroke(kn, (37, 13 + bob - f % 2), 1.0, 0.6), '#3a3560'); p.put(ell(31, 11 + bob, 1.5, 1.5), '#262248')
        p.eye(16, 10 + bob, GOLD, 3, 3); p.eye(22, 10 + bob, GOLD, 3, 3)
        p.put(stroke((15, 7 + bob), (19, 8 + bob), 0.5) | stroke((26, 7 + bob), (22, 8 + bob), 0.5), LN)
        p.put(rect(18, 16 + bob, 23, 16 + bob), LN); p.dot(17, 15 + bob, LN)                # smirk
        for k in range(2):                                                               # link between dot and comma
            p.spark(21 + k * 2, 20 + bob, r['hi'] if (k + f) % 2 else r['lt'])
        out.append(p.img(r['line']))
    return out


# 2 ── 무한 루프: 제 꼬리를 문 비늘 뱀. 배 비늘과 등지느러미가 돌고, 고리 한가운데에 로딩 표시가 돎
def boss_loop():
    r = ramp('#58c9a0'); belly = ramp('#f2e6b0'); out = []
    cx, cy = 23, 22
    for f in range(4):
        p = Pad(B); rot = f * math.pi / 24
        for k in range(12):                                                              # back fins on the outside of the ring
            a = rot * 2 + k * math.pi / 6
            if abs(math.atan2(math.sin(a - math.pi), math.cos(a - math.pi))) < 0.7:
                continue
            ca, sa = math.cos(a), math.sin(a)
            fin = poly([(cx + ca * 15 - sa * 2.5, cy + sa * 14 + ca * 2.5), (cx + ca * 20.5 - sa * 1.5, cy + sa * 19.5 + ca * 1.5), (cx + ca * 15 + sa * 2.5, cy + sa * 14 - ca * 2.5)])
            p.put(fin, GOLD); p.put(fin - shift(fin, -1, -1), GOLD_D)
        body = ell(cx, cy, 16.5, 15.5) - ell(cx, cy, 8.5, 7.5)
        p.vol(body, r, 3)
        inner = (ell(cx, cy, 11.5, 10.5) - ell(cx, cy, 8.5, 7.5))
        p.put(inner, belly['base']); p.put(inner - shift(inner, -1, -1), belly['sh']); p.put(inner - shift(inner, 1, 1), belly['lt'])
        for k in range(20):                                                              # belly plates turning with the spin
            a = rot * 2 + k * math.pi / 10; ca, sa = math.cos(a), math.sin(a)
            p.put(stroke((cx + ca * 8.5, cy + sa * 7.5), (cx + ca * 11.5, cy + sa * 10.5), 0.5) & inner, belly['dk'])
        for k in range(24):                                                              # two rows of scales
            for rad, off in ((13.2, 0), (15, 0.5)):
                a = rot * 2 + (k + off) * math.pi / 12; x, y = cx + math.cos(a) * rad, cy + math.sin(a) * (rad - 1)
                if (round(x), round(y)) in body:
                    p.dot(x, y, r['dk'] if math.sin(a) + math.cos(a) > -0.3 else r['sh'])
        p.put(stroke((12, 10), (17, 7), 0.7), r['hi'])
        tailtip = stroke((9, 14), (6, 20), 2.6, 1.2)                                       # tail narrowing into the mouth
        p.put(tailtip, r['sh']); p.put(tailtip - shift(tailtip, -1, 0), r['dk'])
        jaw = [0, 1, 0, 1][f]
        low = poly([(3, 25 + jaw), (12, 24), (13, 29), (6, 30 + jaw)])                      # lower jaw
        p.put(low, r['sh']); p.put(low - shift(low, 0, -1), r['dk'])
        head = ell(9, 20, 6.5, 5) | poly([(2, 20), (9, 16), (12, 24), (3, 23)])
        p.vol(head, r, 2)
        for x in (4, 6, 8):
            p.dot(x, 24, CREAM); p.dot(x + 1, 25 + jaw, CREAM)                               # teeth clamped on the tail
        p.dot(3, 20, LN)                                                                 # nostril
        p.eye(7, 18, GOLD, 3, 3); p.put(stroke((5, 16), (10, 17), 0.5), LN)
        for hx, hy in ((12, 15), (14, 17)):                                                # swept head crest
            p.put(poly([(hx - 1, hy + 1), (hx + 4, hy - 5), (hx + 2, hy + 2)]), GOLD); p.dot(hx + 3, hy - 4, CREAM)
        for k in range(8):                                                               # loading spinner in the middle
            a = k * math.pi / 4; lit = (k - f * 2) % 8
            c = r['hi'] if lit == 0 else r['lt'] if lit == 7 else r['sh'] if lit == 6 else None
            if c:
                x, y = round(cx + math.cos(a) * 4), round(cy + math.sin(a) * 4)
                p.spark(x, y, c); p.spark(x + 1, y, c)
        for x in range(13, 34):                                                          # shadow under the hover
            if (x + f) % 3:
                p.spark(x, 42, r['dk'])
        out.append(p.img(r['line']))
    return out


# 3 ── 깨진 폰트: 금이 가고 한 귀퉁이가 떨어져 나간 세리프 A. 빠진 자리엔 두부(□) 글리프가 떠 있고 잉크가 흐름
def boss_font():
    r = ramp('#f3e6d0'); ink = '#3a3560'; out = []
    for f in range(4):
        p = Pad(B); hop = [0, -1, 0, 0][f]
        for x in range(0, 44, 2):                                                        # type guides: baseline and cap height
            p.spark(x + f % 2, 42, CYAN); p.spark(x + f % 2, 2, '#5aa9c9')
        left = stroke((20, 6 + hop), (9, 38), 2.0)
        right = stroke((24, 6 + hop), (35, 38), 3.6)
        bar = rect(13, 25 + hop, 31, 28 + hop)
        serif = rect(3, 38, 15, 41) | rect(28, 38, 41, 41) | rect(5, 37, 13, 37) | rect(30, 37, 39, 37)
        apex = rect(16, 3 + hop, 27, 5 + hop) | rect(18, 6 + hop, 25, 7 + hop)
        A = left | right | bar | serif | apex
        chunk = ell(31, 20 + hop, 4.2, 4.6)                                                # the bite knocked out of the thick stem
        p.vol(A - chunk, r, 2)
        p.put((right - shift(right, 2, 0)) - chunk, r['lt'])
        edge = (shift(chunk, 0, 1) | shift(chunk, -1, 0)) & (A - chunk)
        p.put(edge, r['dk'])
        for a, b in (((27, 9), (29, 13)), ((29, 13), (27, 15)), ((33, 28), (31, 32)), ((31, 32), (34, 35)), ((11, 31), (13, 34)), ((8, 39), (11, 40))):   # cracks
            p.put(stroke((a[0], a[1] + hop), (b[0], b[1] + hop), 0.5) & A, r['dk'])
        for dx, top, n in ((6, 42, 0), (33, 42, 0), (21, 8 + hop, 2 + f % 2), (16, 29 + hop, 3 - f % 2), (28, 29 + hop, 2 + f % 2)):   # dripping ink
            p.put({(dx, top + k) for k in range(n)}, ink)
            if n:
                p.dot(dx, top + n, '#6a64a0')
        p.put(rect(17, 3 + hop, 26, 3 + hop), ink); p.put(rect(20, 4 + hop, 23, 4 + hop), ink)       # ink cap on the apex
        p.eye(17, 19 + hop, PINK, 3, 3, brow=1); p.eye(23, 19 + hop, PINK, 3, 3, brow=-1)            # eyes peering out of the counter
        p.put(rect(17, 26 + hop, 27, 27 + hop), LN)                                        # mouth across the crossbar
        for x in range(17, 28, 2):
            p.dot(x, 26 + hop, r['hi']); p.dot(x + 1, 27 + hop, r['hi'])
        ty = 13 + [0, 1, 0, -1][f]                                                       # tofu box: the glyph that failed to load
        tofu = rect(35, ty, 42, ty + 9)
        p.put(tofu, CREAM); p.put(rect(36, ty + 1, 41, ty + 8), '#4a4670')
        for k in range(6):
            p.dot(36 + k, ty + 1 + round(k * 7 / 5), CREAM_D); p.dot(41 - k, ty + 1 + round(k * 7 / 5), CREAM_D)
        for i, (ch, gx, gy, c) in enumerate((('z', 2, 10, PINK), ('q', 6, 21, CYAN), ('x', 38, 28, PINK), ('o', 1, 30, GOLD))):   # garbled letters
            yy = gy + (f + i) % 2
            for dx, dy in __import__('monsters2').GLYPHS[ch]:
                p.spark(gx + dx, yy + dy, c)
        out.append(p.img(r['line']))
    return out


# 4 ── 마감 전날: 종이 울려 대는 자명종. 핏발 선 눈, 11시 59분의 바늘, 커피 잔과 할 일 목록을 쥐고 식은땀을 흘림
def boss_clock():
    r = ramp('#e8505f'); dial = ramp('#f6efdc'); bell = ramp('#f7c93e'); out = []
    for f in range(4):
        p = Pad(B); bob = f % 2; shk = [1, -1, 1, -1][f]
        for sd in (-1, 1):                                                               # legs and shoes
            fx = 22 + sd * 8
            p.put(stroke((22 + sd * 6, 36 + bob), (fx, 40), 1.2), r['dk']); p.put(ell(fx - 1, 41, 3.2, 1.6), '#3a3560')
        p.put(ring(22, 6 + bob, 5, 4, 1.2) & rect(0, 0, 43, 6 + bob), STEEL_D)             # carry handle
        ham = (22 + shk * 2, 5 + bob)                                                    # hammer swinging between the bells
        p.put(stroke((22, 11 + bob), ham, 0.6), STEEL_D); p.put(ell(ham[0], ham[1], 2, 1.6), STEEL)
        for sd in (-1, 1):                                                               # bells
            bx = 22 + sd * 11 + (shk if sd == shk else 0); by = 8 + bob
            dome = ell(bx, by, 6, 5) & rect(0, 0, 43, by + 2)
            p.vol(dome, bell, 2); p.put(rect(bx - 6, by + 2, bx + 6, by + 3), bell['dk']); p.dot(bx - 2, by - 3, bell['hi']); p.dot(bx - 3, by - 2, bell['hi'])
            p.put(stroke((bx - sd * 2, by + 4), (22 + sd * 6, 14 + bob), 0.8), STEEL_D)
            if sd == shk:                                                                # ringing lines
                for k in range(3):
                    p.spark(bx + sd * (8 + k), by - 4 + k * 3, GOLD); p.spark(bx + sd * (7 + k), by - 6 + k * 3, CREAM)
        body = ell(22, 25 + bob, 14.5, 14)
        p.vol(body, r, 3)
        p.put(stroke((11, 16 + bob), (15, 13 + bob), 0.7), r['hi'])
        face = ell(22, 25 + bob, 11, 10.5)
        p.put(ring(22, 25 + bob, 12, 11.5, 1), r['dk']); p.vol(face, dial, 2)
        for k in range(12):                                                              # hour marks
            a = k * math.pi / 6
            p.dot(22 + math.cos(a) * 9.4, 25 + bob + math.sin(a) * 9, dial['dk'] if k % 3 else LN)
        for ex in (16, 25):                                                              # bloodshot eyes with bags under them
            p.put(rect(ex - 1, 21 + bob, ex + 3, 24 + bob), '#fbfbff'); p.eye(ex, 21 + bob, GOLD, 3, 4)
            p.dot(ex - 1, 22 + bob, RED); p.dot(ex + 3, 23 + bob, RED); p.put(rect(ex - 1, 26 + bob, ex + 3, 26 + bob), dial['sh'])
        p.put(stroke((14, 18 + bob), (19, 20 + bob), 0.6) | stroke((30, 18 + bob), (25, 20 + bob), 0.6), LN)
        p.put(rect(17, 30 + bob, 27, 31 + bob), LN)                                        # gritted teeth
        for x in range(17, 28, 2):
            p.dot(x, 30 + bob, '#fbfbff'); p.dot(x + 1, 31 + bob, '#fbfbff')
        c0 = (22, 25 + bob)                                                              # hands at a minute to midnight
        p.put(stroke(c0, (20, 19 + bob), 0.7), LN); p.put(stroke(c0, (21.5, 16 + bob), 0.5), LN)
        a = -math.pi / 2 + f * math.pi / 2
        p.put(stroke(c0, (22 + math.cos(a) * 8, 25 + bob + math.sin(a) * 8), 0.5), RED); p.put(ell(22, 25 + bob, 1, 1), GOLD)
        p.put(stroke((9, 27 + bob), (4, 31 + bob), 1.2), r['sh'])                           # arm with a coffee mug
        mug = rect(1, 30 + bob, 6, 36 + bob)
        p.put(mug, CREAM); p.put(rect(5, 30 + bob, 6, 36 + bob), CREAM_D); p.put(rect(2, 30 + bob, 5, 30 + bob), '#6b4226'); p.put(rect(2, 33 + bob, 3, 34 + bob), RED)
        for k in range(3):
            p.spark(2 + (k + f) % 3, 27 + bob - k * 2, '#d6dcf0')                           # steam
        p.put(stroke((35, 27 + bob), (39, 24 + bob), 1.2), r['sh'])                         # arm with a to-do list
        note = poly([(36, 12 + bob), (43, 13 + bob), (43, 25 + bob), (37, 24 + bob)])
        p.put(note, CREAM); p.put(note - shift(note, -1, -1), CREAM_D)
        for k in range(4):
            p.put(rect(39, 15 + bob + k * 2, 42, 15 + bob + k * 2), RED if k == 0 else '#8a84b0'); p.dot(38, 15 + bob + k * 2, LN)
        for k, (sx, sy) in enumerate(((7, 14), (38, 33), (5, 21))):                         # cold sweat
            if (k + f) % 2:
                p.spark(sx, sy + f, CYAN); p.spark(sx, sy + f + 1, '#cfeaff')
        out.append(p.img(r['line']))
    return out


# 5 ── 병합 충돌: 반은 빨강 반은 파랑인 두 머리 괴물. 지그재그 솔기와 실밥, 이마의 <<< >>>, 허리의 ===, 서로 종이를 잡아당김
def boss_merge():
    r = ramp('#e8505f'); b = ramp('#4f8fe8'); out = []
    for f in range(4):
        p = Pad(B); bob = f % 2; yell = f < 2
        feet = rect(9, 39, 16, 42) | rect(27, 39, 34, 42) | rect(7, 41, 16, 42) | rect(27, 41, 36, 42)
        body = ell(22, 29 + bob, 15, 11.5) | feet
        hl = ell(13, 12 + bob - (1 if yell else 0), 8.5, 8); hr = ell(31, 12 + bob - (0 if yell else 1), 8.5, 8)
        necks = stroke((14, 18 + bob), (17, 24 + bob), 4) | stroke((30, 18 + bob), (27, 24 + bob), 4)
        arms = stroke((8, 26 + bob), (3, 22 + bob), 2.4, 2) | stroke((36, 26 + bob), (41, 22 + bob), 2.4, 2)
        p.vol(body | necks | arms, r, 3); p.vol(hl, r, 3); p.vol(hr, r, 3)
        scales(p, ell(22, 30 + bob, 13, 9), r['sh'], 5)
        seam = lambda y: 22 + ((y // 3) % 2) * 2 - 1
        cmap = {r[k]: b[k] for k in ('hi', 'lt', 'base', 'sh', 'dk')}
        for (x, y), c in list(p.buf.items()):                                            # right half turns blue along a zigzag seam
            if x > seam(y) and c in cmap:
                p.buf[(x, y)] = cmap[c]
        for y in range(18 + bob, 41):
            if (22, y) in p.buf or (21, y) in p.buf:
                p.dot(seam(y), y, LN)
                if y % 6 == 1:                                                           # stitches
                    p.put(rect(seam(y) - 2, y, seam(y) + 2, y), CREAM)
        for ky in (33,):                                                              # ======= belt
            for x in range(10, 35, 3):
                p.put(rect(x, ky + bob, x + 1, ky + bob) & set(p.buf), CREAM)
        for hx, hy, ramp_, sd in ((13, 12 + bob - (1 if yell else 0), r, 1), (31, 12 + bob - (0 if yell else 1), b, -1)):
            p.put(stroke((hx - 4, hy - 6), (hx - 1, hy - 7), 0.7), ramp_['hi'])
            for k in range(3):                                                           # <<< and >>> on the foreheads
                x0 = hx - 4 + k * 3
                pts = ((x0 + 1, hy - 5), (x0, hy - 4), (x0 + 1, hy - 3)) if sd > 0 else ((x0, hy - 5), (x0 + 1, hy - 4), (x0, hy - 3))
                for q in pts:
                    p.dot(q[0], q[1], CREAM)
            ex = hx + sd * 1                                                             # they glare at each other
            p.eye(ex - 1 if sd > 0 else ex - 4, hy - 1, GOLD, 3, 3); p.eye(ex + 3 if sd > 0 else ex, hy - 1, GOLD, 3, 3)
            p.put(stroke((hx - 4, hy - 3 + (sd < 0) * 2), (hx + 4, hy - 3 + (sd > 0) * 2), 0.5), LN)
            open_ = yell if sd > 0 else not yell
            if open_:
                m = rect(hx - 2, hy + 3, hx + 3, hy + 6)
                p.put(m, LN); p.put(rect(hx - 1, hy + 5, hx + 2, hy + 6), PINK); p.dot(hx - 2, hy + 3, CREAM); p.dot(hx + 3, hy + 3, CREAM)
                for k in range(3):
                    p.spark(hx + sd * (9 + k), hy + 2 + k * 2 - 2, GOLD)                    # shouting
            else:
                p.put(rect(hx - 2, hy + 4, hx + 3, hy + 4), LN); p.dot(hx - 1, hy + 5, CREAM); p.dot(hx + 2, hy + 5, CREAM)
            br = (hx - sd * 5, hy - 7)                                                   # branch graph growing from each head
            p.put(stroke(br, (br[0] - sd * 2, br[1] - 5), 0.6) | stroke((br[0] - sd * 1, br[1] - 2), (br[0] + sd * 2, br[1] - 5), 0.6), ramp_['dk'])
            p.put(ell(br[0] - sd * 2, br[1] - 6, 1.2, 1.2) | ell(br[0] + sd * 2, br[1] - 6, 1.2, 1.2), CREAM)
        pull = [0, 1, 0, -1][f]                                                          # the page they are tearing in half
        for sd, col in ((-1, CREAM), (1, CREAM)):
            x0 = 22 + sd * (19 + (pull if sd > 0 else -pull) * 0)
            half = poly([(22 + sd * 15, 15 + bob), (22 + sd * 21, 14 + bob), (22 + sd * 21, 22 + bob), (22 + sd * 16, 23 + bob), (22 + sd * 17, 19 + bob)])
            p.put(half, col); p.put(half - shift(half, -1, -1), CREAM_D)
            p.put(rect(min(22 + sd * 17, 22 + sd * 20), 17 + bob, max(22 + sd * 17, 22 + sd * 20), 17 + bob), r['base'] if sd < 0 else b['base'])
        for k in range(3):                                                               # sparks where the heads meet
            if (k + f) % 2:
                p.spark(21 + k, 5 + bob + k * 3, GOLD); p.spark(23 - k, 7 + bob + k * 3, CREAM)
        claws(p, 8, 41, 3, CREAM, -1); claws(p, 28, 41, 3, CREAM, -1)
        out.append(p.img('#3a1840'))
    return out


# 6 ── 스파게티 오우거: 면발 머리칼과 수염, 엄니, 토마토 얼룩 냅킨. 한 손엔 면을 감은 포크, 한 손엔 미트볼 철퇴
def boss_ogre():
    r = ramp('#e2586c'); horn = ramp('#f7c93e'); meat = ramp('#9a5632'); out = []
    for f in range(4):
        p = Pad(B); bob = f % 2; sw = [0, -1, -2, -1][f]
        fork = stroke((38, 30 + bob), (39, 9 + bob + sw), 0.8)                              # fork raised behind
        p.put(fork, STEEL); p.put(shift(fork, 1, 0), STEEL_D)
        for k in (-2, 0, 2):
            p.put(stroke((39 + k, 9 + bob + sw), (39 + k, 3 + bob + sw), 0.5), STEEL)
        p.put(rect(37, 9 + bob + sw, 41, 10 + bob + sw), STEEL_D)
        tw = ell(39, 7 + bob + sw, 4, 3)                                                  # noodles twirled on the tines
        p.put(tw, NOODLE); p.put(tw - shift(tw, -1, -1), NOODLE_D)
        for k in range(3):
            p.put(stroke((36, 5 + bob + sw + k * 2), (42, 6 + bob + sw + k * 2), 0.5) & tw, NOODLE_D)
        p.put({(36, 10 + bob + sw + k) for k in range(3 + f % 2)} | {(42, 9 + bob + sw + k) for k in range(2 + (f + 1) % 2)}, NOODLE)
        for sd in (-1, 1):                                                               # legs and feet
            fx = 22 + sd * 8
            leg = rect(fx - 4, 34, fx + 3, 41) | rect(fx - 6, 40, fx + 3, 42)
            p.vol(leg, r, 2)
            claws(p, fx - 6, 42, 3, CREAM, 0, 3)
        body = ell(23, 27 + bob, 15, 12.5)
        p.vol(body, r, 3)
        scales(p, ell(27, 27 + bob, 10, 9) - ell(20, 30 + bob, 9, 8), r['sh'], 5)
        bel = ell(20, 30 + bob, 9, 8) & body
        p.put(bel, r['lt']); p.put(bel - shift(bel, 2, 2), r['hi']); p.dot(20, 33 + bob, r['sh'])
        nap = poly([(12, 22 + bob), (28, 22 + bob), (25, 31 + bob), (20, 34 + bob), (15, 31 + bob)])   # napkin bib with sauce
        p.put(nap, CREAM); p.put(nap - shift(nap, -1, -1), CREAM_D)
        p.put(ell(19, 27 + bob, 2, 1.6), RED); p.dot(22, 29 + bob, RED); p.dot(17, 30 + bob, RED)
        p.put(stroke((35, 24 + bob), (38, 30 + bob), 2.6), r['sh'])                         # arm holding the fork
        p.put(ell(38, 30 + bob, 3, 2.6), r['base']); p.put(rect(36, 31 + bob, 40, 31 + bob), r['dk'])
        head = ell(20, 13 + bob, 10, 8.5)
        for sd, hx in ((-1, 12), (1, 28)):                                               # ridged horns
            hn = stroke((hx, 8 + bob), (hx + sd * 4, 3 + bob), 2.4, 1.6) | stroke((hx + sd * 4, 3 + bob), (hx + sd * 3, -1 + bob), 1.6, 0.5)
            p.vol(hn, horn, 1)
            for k in range(3):
                p.put(stroke((hx + sd * k - 1, 7 + bob - k * 2), (hx + sd * k + 2, 8 + bob - k * 2), 0.5) & hn, horn['dk'])
        p.vol(head, r, 3)
        for i in range(5):                                                               # noodle hair
            x0 = 11 + i * 4
            for k in range(7):
                yy = 4 + bob + abs((k + i * 2) % 4 - 2) + (i % 2)
                p.dot(x0 + k * 0.6, yy + k * 0.3, NOODLE); p.dot(x0 + k * 0.6, yy + k * 0.3 + 1, NOODLE_D)
        for lx, n in ((29, 6), (31, 4), (10, 3)):
            p.put({(lx, 8 + bob + k) for k in range(n + (lx + f) % 2)}, NOODLE)
        mb = ell(24, 4 + bob, 2.6, 2.2)                                                   # meatball on its head
        p.vol(mb, meat, 1)
        brow = poly([(11, 10 + bob), (26, 10 + bob), (25, 12 + bob), (19, 13 + bob), (12, 12 + bob)])
        p.put(brow, r['dk'])
        p.eye(13, 13 + bob, GOLD, 3, 3); p.eye(20, 13 + bob, GOLD, 3, 3)
        p.put(rect(16, 16 + bob, 18, 17 + bob), r['sh']); p.dot(16, 17 + bob, LN); p.dot(18, 17 + bob, LN)       # flat nose
        mouth = rect(12, 19 + bob, 25, 20 + bob + (f == 2))
        p.put(mouth, LN)
        for x in range(13, 25, 2):
            p.dot(x, 19 + bob, CREAM)
        for tx in (12, 24):                                                              # tusks
            p.put(poly([(tx, 20 + bob), (tx + 2, 20 + bob), (tx + 1, 16 + bob)]), CREAM); p.dot(tx + 1, 16 + bob, '#fbfbff')
        for k, lx in enumerate((15, 18, 21)):                                            # noodle beard
            p.put({(lx, 21 + bob + j) for j in range(3 + (k + f) % 2)}, NOODLE)
        p.put(ell(30, 14 + bob, 2, 2.6), r['sh']); p.dot(30, 14 + bob, r['dk'])              # ear
        arm = stroke((10, 23 + bob), (5, 28 + bob - sw), 3, 2.6)                            # near arm swinging the mace
        p.vol(arm, r, 1)
        mx, my = 5, 33 + bob - sw * 2
        p.put(stroke((5, 28 + bob - sw), (mx, my - 3), 0.8), '#8a5a3c')
        ball = ell(mx, my, 4.6, 4.2)
        p.vol(ball, meat, 2); p.dot(mx - 2, my - 2, meat['hi']); p.dot(mx + 1, my + 1, meat['dk']); p.dot(mx - 1, my + 2, meat['dk'])
        for a in range(6):
            an = a * math.pi / 3 + 0.4
            p.put(stroke((mx + math.cos(an) * 4, my + math.sin(an) * 4), (mx + math.cos(an) * 6.5, my + math.sin(an) * 6.5), 0.6), CREAM)
        p.put(ell(5, 28 + bob - sw, 2.6, 2.2), r['base']); p.put(rect(3, 29 + bob - sw, 7, 29 + bob - sw), r['dk'])
        if f % 2:
            p.spark(1, 24, RED); p.spark(9, 39, RED)                                       # sauce flying off
        out.append(p.img(r['line']))
    return out


# ── 커널 패닉 드래곤: 30스테이지 대보스. 금 간 가슴의 핵에서 빛줄기가 번지고, 찢긴 날개와 깨진 화면 조각이 흩날림
def mega_dragon():
    body = ramp('#4a3780'); far = ramp('#2c2152'); plate = ramp('#9a80dc'); horn = ramp('#f7c93e'); wingc = ramp('#5a3f8f')
    glow, glow_l, hot = '#ff4f9a', '#ffc3dd', '#fff4fa'
    out = []
    for f in range(6):
        p = Pad(64); t = f / 6
        br = math.sin(2 * math.pi * t); bob = round(br)
        w = round(math.sin(2 * math.pi * t - 0.6) * 6)
        jaw = [1, 1, 3, 4, 3, 1][f]; pulse = [0, 1, 2, 1, 0, 0][f]

        def wing(ox, oy, wr, bone, near):
            root = (40 + ox, 27 + oy + bob)
            tips = [(52 + ox, 3 + oy + w), (63 + ox, 12 + oy + w), (63 + ox, 30 + oy + w * 0.5), (52 + ox, 36 + oy + w * 0.3)]
            mids = [(55 + ox, 13 + oy + w * 0.8), (58 + ox, 24 + oy + w * 0.6), (55 + ox, 32 + oy + w * 0.4)]
            for i in range(3):                                           # membrane panels, each scooped between two fingers
                pan = poly([root, tips[i], mids[i], tips[i + 1]])
                p.put(pan, wr['sh'] if i % 2 == 0 else wr['base'])
                p.put(pan - shift(pan, 0, -2), wr['dk'])
                if near:
                    vein0 = ((root[0] + mids[i][0]) / 2, (root[1] + mids[i][1]) / 2)
                    p.put(stroke(vein0, mids[i], 0.5) & pan, wr['dk'])
                    p.put(stroke(vein0, ((tips[i][0] + mids[i][0]) / 2, (tips[i][1] + mids[i][1]) / 2), 0.5) & pan, wr['dk'])
            last = poly([root, tips[3], (46 + ox, 38 + oy)])
            p.put(last, wr['dk'])
            for i, tp in enumerate(tips):                                # finger bones with knuckles and claw tips
                p.put(stroke(root, tp, 1.1, 0.5), bone)
                mx, my = (root[0] * 0.45 + tp[0] * 0.55, root[1] * 0.45 + tp[1] * 0.55)
                if near:
                    p.dot(mx, my, wr['hi']); p.dot(tp[0], tp[1], horn['lt']); p.dot(tp[0], tp[1] - 1, horn['hi'])
            if near:
                p.put(poly([(root[0] - 1, root[1] - 2), (root[0] + 2, root[1] - 7), (root[0] + 3, root[1] - 1)]), horn['base'])     # thumb claw
                for k in range(3):                                       # tears glowing through
                    hx, hy = 50 + ox + k * 3, 20 + oy + round(w * 0.6) + k * 2
                    p.dot(hx, hy, glow if (k + f) % 2 else glow_l); p.dot(hx + 1, hy + 1, glow)

        wing(5, -3, far, far['lt'], False)
        # tail: ringed, with a row of blades and a burning tip
        sway = round(math.sin(2 * math.pi * t + 1) * 3)
        tail = stroke((44, 50 + bob), (55, 56), 5, 3.2) | stroke((55, 56), (62, 46 + sway), 3.2, 1.2)
        for k, (sx, sy) in enumerate(((49, 48), (54, 51), (59, 49 + sway // 2), (61, 45 + sway))):
            bl = poly([(sx - 2, sy + 2), (sx + 1, sy - 5 - (k + f) % 2), (sx + 3, sy + 2)])
            p.put(bl, glow); p.put(bl & shift(bl, -1, 0) & shift(bl, 1, 0), glow_l)
        p.vol(tail, body, 2)
        for k in range(5):
            x = 46 + k * 3
            p.put(stroke((x, 46 + bob + k * 2), (x + 1, 60), 0.5) & tail, body['dk'])
        p.put(ell(62, 44 + sway, 2.6, 2.6), glow); p.put(ell(62, 44 + sway, 1.4, 1.4), glow_l); p.dot(62, 43 + sway, hot)
        # far arm reaching forward
        reach = round(br * 2)
        farm = stroke((24, 40 + bob), (14, 43 + bob), 3, 2.4) | stroke((14, 43 + bob), (8, 49 + reach), 2.4, 2)
        p.vol(farm, far, 1)
        claws(p, 5, 50 + reach, 3, CREAM_D, -1, 2)
        wing(0, 0, wingc, body['lt'], True)
        # hind leg
        thigh = ell(43, 51 + bob, 7.5, 8)
        foot = rect(35, 57, 47, 61) | rect(33, 59, 36, 61)
        p.vol(thigh | foot, body, 2)
        scales(p, thigh, body['sh'], 6)
        p.put(ring(43, 51 + bob, 7.5, 8, 1) & rect(36, 0, 40, 63), body['dk'])
        claws(p, 33, 61, 4, CREAM, -1, 3)
        # torso
        torso = ell(34, 42 + bob, 13.5, 12.5)
        p.vol(torso, body, 3)
        scales(p, torso & rect(30, 0, 63, 63), body['sh'], 6)
        p.put(stroke((27, 31 + bob), (33, 30 + bob), 0.7), body['hi'])
        belly = ell(26, 46 + bob, 8, 10) & torso
        p.put(belly, plate['base']); p.put(belly - shift(belly, 2, 2), plate['lt']); p.put(belly - shift(belly, -2, -1), plate['sh'])
        for y in range(38, 57, 3):                                       # belly plates
            row = rect(16, y + bob, 36, y + bob) & belly
            p.put(row, plate['dk']); p.put(shift(row, 0, 1) & belly, plate['hi'])
        # burning core with cracks spreading across the chest
        cc = (27, 40 + bob)
        for k, (dx, dy, ln) in enumerate(((7, -4, 9), (8, 3, 10), (2, 8, 8), (-5, 6, 6), (5, -8, 7), (-3, -7, 5))):
            n = math.hypot(dx, dy); L = ln + (pulse if k % 2 == 0 else 0)
            mid = (cc[0] + dx / n * L * 0.5 + (1 if k % 2 else -1), cc[1] + dy / n * L * 0.5)
            end = (cc[0] + dx / n * L, cc[1] + dy / n * L)
            p.put((stroke(cc, mid, 0.5) | stroke(mid, end, 0.5)) & (torso | belly), glow)
            p.put(stroke(cc, mid, 0.5) & (torso | belly), glow_l if pulse else glow)
        core = ell(cc[0], cc[1], 4.5 + pulse * 0.5, 4.5 + pulse * 0.5)
        p.put(core, glow); p.put(ell(cc[0], cc[1], 3, 3), glow_l); p.put(ell(cc[0], cc[1], 1.5, 1.5), hot)
        p.put(ring(cc[0], cc[1], 5.5 + pulse * 0.5, 5.5 + pulse * 0.5, 1) & (torso | belly), body['dk'])
        # near foreleg
        fore = stroke((27, 48 + bob), (21, 55), 4, 3) | rect(15, 57, 24, 61) | rect(13, 59, 16, 61)
        p.vol(fore, body, 2)
        p.put(stroke((24, 50 + bob), (20, 55), 0.5) & fore, body['dk']); p.put(ell(27, 48 + bob, 2, 2) & fore, body['lt'])
        claws(p, 12, 61, 4, CREAM, -1, 3)
        # neck: throat plates in front, glowing blades behind
        for k in range(5):
            sx, sy = 33 - k * 3, 27 + bob - k * 4
            bl = poly([(sx - 1, sy + 2), (sx + 4, sy - 5 - (k + f) % 2), (sx + 3, sy + 3)])
            p.put(bl, glow); p.put(bl & shift(bl, -1, 0) & shift(bl, 1, 1), glow_l)
        for k in range(4):
            sx = 38 + k * 4
            bl = poly([(sx - 2, 31 + bob + k), (sx + 1, 24 + bob + k - (k + f) % 2), (sx + 2, 32 + bob + k)])
            p.put(bl, glow); p.put(bl & shift(bl, -1, 0) & shift(bl, 1, 1), glow_l)
        neck = stroke((30, 32 + bob), (20, 19 + bob), 7, 5)
        p.vol(neck, body, 2)
        throat = stroke((26, 37 + bob), (16, 23 + bob), 2.4, 1.8) & neck
        p.put(throat, plate['base']); p.put(throat - shift(throat, 1, 0), plate['lt'])
        for k in range(6):
            y = 22 + bob + k * 3
            p.put(rect(10, y, 30, y) & throat, plate['dk'])
        scales(p, neck - throat, body['sh'], 6)
        # head
        hy = 14 + bob
        low = poly([(16, hy + 5), (3, hy + 6 + jaw), (4, hy + 8 + jaw), (15, hy + 9 + jaw // 2), (20, hy + 6)])
        p.vol(low, body, 1)
        p.put(poly([(8, hy + 9 + jaw), (10, hy + 12 + jaw), (12, hy + 9 + jaw)]) | poly([(13, hy + 9 + jaw // 2), (15, hy + 12 + jaw // 2), (17, hy + 8 + jaw // 2)]), body['sh'])   # chin spikes
        if jaw > 1:                                                      # fire gathering in the throat
            p.put(poly([(15, hy + 5), (5, hy + 5), (6, hy + 5 + jaw), (15, hy + 6 + jaw // 2)]), glow)
            p.put(rect(9, hy + 5, 14, hy + 5 + jaw // 2), glow_l)
            if jaw > 2:
                p.put(rect(11, hy + 5, 13, hy + 6), hot)
                for k in range(5):
                    p.spark(0 + (k * 3 + f) % 5, hy + 5 + k, glow_l if k % 2 else glow)
        skull = ell(16, hy, 8.5, 6.5) | poly([(13, hy - 4), (1, hy + 1), (1, hy + 4), (11, hy + 6), (18, hy + 5)])
        p.vol(skull, body, 2)
        p.put(stroke((4, hy + 1), (12, hy - 3), 0.6), body['hi'])                           # ridge along the snout
        p.put(poly([(8, hy - 4), (17, hy - 5), (16, hy - 3), (9, hy - 2)]), body['dk'])       # heavy brow
        for x in range(3, 15, 2):                                        # fangs
            p.put({(x, hy + 5), (x, hy + 6)} if x % 4 == 3 else {(x, hy + 5)}, CREAM)
            p.dot(x + 1, hy + 5 + jaw, CREAM)
        p.dot(2, hy + 1, LN); p.dot(3, hy + 1, glow)                                        # nostril
        p.put({(10, hy - 2), (11, hy - 2), (12, hy - 2), (13, hy - 1), (11, hy - 1), (12, hy - 1)}, horn['hi'])   # burning eye
        p.dot(12, hy - 2, LN); p.dot(12, hy - 1, LN); p.put({(14, hy - 2), (15, hy - 3), (16, hy - 3), (17, hy - 4)}, glow)
        for k in range(3):                                               # scales on the cheek
            p.dot(15 + k * 2, hy + 2 + k % 2, body['dk'])
        for (x0, y0, x1, y1, hr) in ((19, hy - 5, 33, hy - 13, horn), (16, hy - 6, 26, hy - 15, ramp('#d99a22'))):   # swept, ringed horns
            mid = ((x0 + x1) / 2 + 1, (y0 + y1) / 2 - 2)
            hn = stroke((x0, y0), mid, 2.4, 1.7) | stroke(mid, (x1, y1), 1.7, 0.6)
            p.vol(hn, hr, 1)
            for k in range(4):
                bx, by = x0 + (x1 - x0) * (0.15 + k * 0.2), y0 + (y1 - y0) * (0.15 + k * 0.2) - 1
                p.put(stroke((bx - 1, by - 2), (bx + 1, by + 2), 0.5) & hn, hr['dk'])
        for pts in ([(21, hy + 2), (28, hy + 1), (22, hy + 6)], [(20, hy - 1), (27, hy - 4), (23, hy + 1)]):          # cheek frills
            fr = poly(pts); p.put(fr, body['lt']); p.put(fr - shift(fr, 0, -1), glow)
        if jaw <= 1:                                                     # smoke curling from the nostril
            for k in range(3):
                p.spark(1 - k % 2, hy - 1 - k * 2 - f % 2, '#8a84b0')
        # panic debris: broken screen shards, error marks, rising sparks
        for k in range(8):
            x = (k * 23 + 5) % 60 + 2; y = 60 - ((k * 11 + f * 7) % 56)
            c = CYAN if k % 2 else glow
            p.spark(x, y, c)
            if k % 3 == 0:
                p.spark(x + 1, y, c); p.spark(x, y + 1, CYAN); p.spark(x + 1, y + 1, '#3aa0d8')
        for k, (ex, ey) in enumerate(((6, 34), (58, 40))):               # blinking "!" marks
            if (f + k * 3) % 6 < 3:
                for j in range(3):
                    p.spark(ex, ey + j, GOLD)
                p.spark(ex, ey + 4, GOLD)
        if f in (2, 4):                                                  # a band of the picture tears sideways
            for y in (33, 34):
                row = {x: p.buf.pop((x, y)) for x in range(64) if (x, y) in p.buf and x > 44}
                for x, c in row.items():
                    p.buf[(x + (2 if f == 2 else -2), y)] = c
        out.append(p.img('#160d2e'))
    return out


BOSSES = [
    ('semicolon', '사라진 세미콜론', boss_semicolon),
    ('loop', '무한 루프', boss_loop),
    ('font', '깨진 폰트', boss_font),
    ('clock', '마감 전날', boss_clock),
    ('merge', '병합 충돌', boss_merge),
    ('ogre', '스파게티 오우거', boss_ogre),
]
MEGA = ('dragon', '커널 패닉 드래곤', mega_dragon)

if __name__ == '__main__':
    import sys
    fi = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    o = Image.new('RGBA', (B * 6 * 3 + 64 * 6, 64 * 6), (126, 132, 150, 255))
    for i, (k, n, mk) in enumerate(BOSSES):
        o.alpha_composite(mk()[fi].resize((B * 6, B * 6), Image.NEAREST), ((i % 3) * B * 6, (i // 3) * (64 * 3)))
    o.alpha_composite(mega_dragon()[fi * 3 % 6].resize((64 * 6, 64 * 6), Image.NEAREST), (B * 6 * 3, 0))
    o.save(sys.argv[1])
