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


def slime(A='#7fd9a3', B='#4fae7c', H='#d6f7e2', drip=False):
    """Slime: squashes and stretches. `drip` adds a dripping crown."""
    out = []
    for rx, ry in [(9, 7), (10, 6), (9, 7), (8, 8)]:
        buf = {}
        body = ell(12, 22 - ry, rx, ry) & rect(0, 0, 23, 22)
        if drip:
            top = 22 - ry * 2
            body |= rect(7, top - 1, 8, top + 3) | rect(11, top - 3, 12, top + 3) | rect(15, top - 1, 16, top + 3)
        _put(buf, body, A)
        _tone(buf, body - shift(body, 0, -3), A, B)
        _put(buf, rect(13, 22 - ry * 2 + 2, 14, 22 - ry * 2 + 3), H)
        ey = 22 - ry
        _put(buf, rect(6, ey - 1, 7, ey + 1) | rect(11, ey - 1, 12, ey + 1), INK)
        _put(buf, rect(8, ey + 3, 10, ey + 3), INK)
        out.append(_img(24, buf))
    return out


def beetle(A='#a08be8', B='#6f5cc0', D='#4a3d8a', spots=False):
    """Beetle: scuttles on alternating legs. `spots` makes it a ladybird."""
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
        if spots:
            _put(buf, rect(9, 10 + bob, 10, 11 + bob) | rect(16, 12 + bob, 17, 13 + bob) | rect(10, 15 + bob, 11, 16 + bob) | rect(17, 8 + bob, 18, 9 + bob), D)
        else:
            _put(buf, rect(16, 9 + bob, 17, 10 + bob), '#ffffff')
        _put(buf, ell(6, 15 + bob, 3.2, 3.2), D)
        _put(buf, {(4, 14 + bob), (5, 14 + bob)}, '#ffffff')
        _put(buf, stroke((5, 12 + bob), (2, 8 + bob + f % 2), 0.5) | stroke((7, 12 + bob), (6, 7 + bob), 0.5), D)
        _put(buf, {(2, 17 + bob), (3, 18 + bob)}, D)
        out.append(_img(24, buf))
    return out


def glitch(A='#63d2d6', B='#3a9aa8', H='#ff6fb0', hollow=False):
    """Glitch block: rows slip sideways. `hollow` punches a void in the middle."""
    out = []
    for f in range(4):
        buf = {}
        for y in range(6, 21):
            slip = {0: 0, 1: (2 if y in (9, 10) else 0), 2: (-2 if y in (15, 16) else 0), 3: (1 if y in (12,) else 0)}[f]
            for x in range(5, 19):
                buf[(x + slip, y)] = B if (x > 15 or y > 18) else A
        if hollow:
            _put(buf, rect(8, 9, 15, 17), INK)
            _put(buf, rect(9, 11, 10, 13) | rect(13, 11, 14, 13), H)
        else:
            _put(buf, rect(7, 10, 8, 12) | rect(12, 10, 13, 12), INK)
            _put(buf, {(7, 16), (8, 15), (9, 16), (10, 15), (11, 16), (12, 15), (13, 16)}, INK)
        for (x, y) in [[(20, 7), (3, 18)], [(21, 12), (2, 9)], [(20, 17), (3, 13)], [(21, 9), (2, 20)]][f]:
            buf[(x, y)] = H
            buf[(x + (1 if x > 12 else -1), y)] = A
        out.append(_img(24, buf))
    return out


def ghost(A='#e6e3ff', B='#a9a4dc', angry=False):
    """Ghost: floats with a rippling hem. `angry` adds slanted brows and horns."""
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, -2, -1][f]
        body = (ell(12, 11 + bob, 7.5, 7.5) | rect(5, 11 + bob, 19, 19 + bob))
        if angry:
            body |= poly([(6, 6 + bob), (5, 1 + bob), (9, 4 + bob)]) | poly([(15, 4 + bob), (19, 1 + bob), (18, 6 + bob)])
        _put(buf, body, A)
        _tone(buf, rect(15, 0, 23, 23), A, B)
        for x in range(5, 20):                                   # hem teeth
            if (x + f) % 4 < 2:
                buf[(x, 20 + bob)] = B if x > 14 else A
                buf[(x, 21 + bob)] = B if x > 14 else A
        _put(buf, ell(8, 11 + bob, 1.6, 2.2) | ell(13, 11 + bob, 1.6, 2.2), INK)
        if angry:
            _put(buf, stroke((6, 7 + bob), (9, 9 + bob), 0.5) | stroke((15, 7 + bob), (12, 9 + bob), 0.5), INK)
        _put(buf, ell(10.5, 16 + bob, 1.5, 1.2), INK)
        _put(buf, stroke((4, 14 + bob), (2, 12 + bob - f % 2), 0.6), A)   # little arm
        out.append(_img(24, buf))
    return out


def bat(A='#5a5f9e', B='#3b3f73', E='#ffd166', ears=False):
    """Bat: hovers, wings beating up and down."""
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, 0, 1][f]
        w = [-5, -1, 4, 0][f]                                    # wing tip height
        for s in (-1, 1):
            wing = poly([(12 + s * 3, 11 + bob), (12 + s * 11, 9 + bob + w), (12 + s * 9, 13 + bob + w * 0.5), (12 + s * 6, 12 + bob + w * 0.3), (12 + s * 4, 15 + bob)])
            _put(buf, wing, B if s > 0 else A)
        body = ell(12, 13 + bob, 4.5, 5)
        _put(buf, body, A)
        _tone(buf, body - shift(body, 0, -2), A, B)
        h = 5 if ears else 3
        _put(buf, poly([(8, 10 + bob), (8, 10 - h + bob), (11, 9 + bob)]) | poly([(13, 9 + bob), (16, 10 - h + bob), (16, 10 + bob)]), A)
        _put(buf, rect(9, 12 + bob, 10, 13 + bob) | rect(13, 12 + bob, 14, 13 + bob), E)
        _put(buf, {(10, 16 + bob), (13, 16 + bob)}, '#ffffff')
        out.append(_img(24, buf))
    return out


def mushroom(A='#e2586c', B='#a83a52', S='#f3e6d0', Sd='#c9b499', tall=False):
    """Mushroom: waddles, cap bouncing."""
    out = []
    for f in range(4):
        buf = {}
        bob = [0, 1, 0, -1][f]
        top = 6 if tall else 9
        _put(buf, rect(9, 14, 15, 21), S)
        _tone(buf, rect(13, 14, 15, 21), S, Sd)
        _put(buf, rect(8 + f % 2, 21, 10 + f % 2, 22) | rect(13 - f % 2, 21, 15 - f % 2, 22), Sd)
        cap = ell(12, top + 5 + bob, 9.5, 5 + (3 if tall else 0)) & rect(0, 0, 23, top + 6 + bob)
        _put(buf, cap, A)
        _tone(buf, cap - shift(cap, -1, -2), A, B)
        _put(buf, rect(6, top + 2 + bob, 7, top + 3 + bob) | rect(11, top + bob, 13, top + 1 + bob) | rect(15, top + 3 + bob, 16, top + 4 + bob), '#ffffff')
        _put(buf, rect(9, 16, 9, 17) | rect(12, 16, 12, 17), INK)
        _put(buf, {(10, 19), (11, 19)}, INK)
        out.append(_img(24, buf))
    return out


def eye(A='#f2a7c3', B='#c9708f', I='#3aa0d8', slit=False):
    """Floating eyeball: bobs, looks around and blinks."""
    out = []
    for f in range(4):
        buf = {}
        bob = [0, -1, -2, -1][f]
        ball = ell(12, 12 + bob, 8, 8)
        _put(buf, ball, '#ffffff')
        _tone(buf, ball - shift(ball, -1, -3), '#ffffff', '#cfd3ea')
        if f == 3:                                               # blink
            _put(buf, ball, A)
            _tone(buf, ball - shift(ball, 0, -3), A, B)
            _put(buf, rect(6, 12 + bob, 16, 12 + bob), INK)
        else:
            px = [9, 8, 9][f]
            _put(buf, ell(px, 12 + bob, 3.6, 3.6), I)
            _put(buf, rect(px - 1, 9 + bob, px, 15 + bob) if slit else ell(px - 0.5, 12 + bob, 1.7, 1.7), INK)
            buf[(px + 1, 10 + bob)] = '#ffffff'
            lid = ball & rect(0, 0, 23, 6 + bob)
            _put(buf, lid, A)
        for k, x in enumerate((8, 12, 16)):                      # dangling nerves
            _put(buf, stroke((x, 19 + bob), (x + [1, 0, -1, 0][(f + k) % 4], 22), 0.5), B)
        out.append(_img(24, buf))
    return out


def spike(A='#9aa3c7', B='#676f96', T='#ffffff', n=8):
    """Spike ball: rolls forward, spikes turning."""
    out = []
    for f in range(4):
        buf = {}
        hop = [0, -1, 0, 0][f]
        for k in range(n):
            a = 2 * math.pi * (k + f / 4) / n
            tip = (12 + math.cos(a) * 10, 13 + hop + math.sin(a) * 9)
            _put(buf, stroke((12 + math.cos(a) * 5, 13 + hop + math.sin(a) * 5), tip, 1.4, 0.5), B)
            buf[(round(tip[0]), round(tip[1]))] = T
        body = ell(12, 13 + hop, 6.5, 6.5)
        _put(buf, body, A)
        _tone(buf, body - shift(body, -1, -3), A, B)
        _put(buf, rect(8, 11 + hop, 9, 13 + hop) | rect(12, 11 + hop, 13, 13 + hop), INK)
        _put(buf, stroke((7, 9 + hop), (10, 10 + hop), 0.5) | stroke((14, 9 + hop), (12, 10 + hop), 0.5), INK)
        _put(buf, rect(9, 16 + hop, 12, 16 + hop), INK)
        out.append(_img(24, buf))
    return out


def crab(A='#f29c50', B='#bf6a2c', square=False):
    """Bracket crab: sidesteps and snaps pincers shaped like { } or [ ]."""
    out = []
    for f in range(4):
        buf = {}
        bob = f % 2
        snap = 1 if f in (1, 2) else 0
        for k, lx in enumerate((7, 10, 14, 17)):
            _put(buf, stroke((lx, 17), (lx + (-2 if lx < 12 else 2), 21 - (k + f) % 2), 0.5), B)
        body = ell(12, 15 + bob, 7, 4.5)
        _put(buf, body, A)
        _tone(buf, body - shift(body, 0, -2), A, B)
        for s, cx in ((-1, 4), (1, 20)):                         # pincers
            cy = 8 + bob - snap
            _put(buf, stroke((12 + s * 5, 13 + bob), (cx, cy + 3), 0.6), B)
            if square:
                _put(buf, rect(cx - 2, cy - 3, cx + 2, cy + 2) - rect(cx - 1 + (s < 0), cy - 2 + snap, cx + 1 + (s < 0) - 1 + (s > 0) * 0, cy + 1 - snap), A)
            else:
                _put(buf, ring(cx, cy, 3, 3.4, 1.3) - rect(cx - 1 + s * -1, cy - 1 + snap, cx + 3 * (1 if s < 0 else -1) + (3 if s < 0 else 0), cy + 1 - snap), A)
        for ex in (9, 14):                                       # eye stalks
            _put(buf, rect(ex, 9 + bob, ex, 11 + bob), B)
            _put(buf, rect(ex - 1, 7 + bob, ex + 1, 9 + bob), '#ffffff')
            buf[(ex - 1, 8 + bob)] = INK
        _put(buf, rect(10, 17 + bob, 13, 17 + bob), INK)
        out.append(_img(24, buf))
    return out


def worm(A='#f58fb0', B='#c4617f', H='#ffd166', spiky=False):
    """Loop worm: a chain of segments rippling along the ground."""
    out = []
    for f in range(4):
        buf = {}
        for k in range(5, -1, -1):                               # tail first, head last
            x = 6 + k * 3
            y = 18 + round(math.sin((k + f) * math.pi / 2) * 2)
            r = 3.4 if k == 0 else 3.0 - k * 0.2
            seg = ell(x, y, r, r)
            _put(buf, seg, A if k % 2 == 0 else B)
            if spiky and k:
                buf[(x, y - int(r) - 1)] = H; buf[(x, y - int(r) - 2)] = H
            if k == 0:
                _tone(buf, seg - shift(seg, 0, -2), A, B)
                _put(buf, rect(4, y - 1, 5, y), INK)
                buf[(4, y - 1)] = '#ffffff'
                _put(buf, stroke((6, y - 3), (4, y - 6), 0.5) | stroke((8, y - 3), (8, y - 6), 0.5), H)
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


# 일반 몬스터 20종: 열 가지 몸에 두 가지 변종씩. 이 순서대로 스테이지에 등장합니다.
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
    ('slime-ink', '잉크 슬라임', lambda: slime('#5b6fd6', '#3a4aa0', '#c9d2ff', drip=True)),
    ('beetle-lady', '핫픽스 무당벌레', lambda: beetle('#e8505f', '#b0303f', '#2b2433', spots=True)),
    ('glitch-null', '널 포인터 블록', lambda: glitch('#b06ff0', '#7a44b8', '#7fe0b0', hollow=True)),
    ('ghost-500', '500 원혼', lambda: ghost('#ffb3a8', '#d9756b', angry=True)),
    ('bat-leak', '메모리 누수 박쥐', lambda: bat('#58b889', '#357a5a', '#ff6b81', ears=True)),
    ('mushroom-spaghetti', '스파게티 버섯', lambda: mushroom('#f2c14e', '#c08a2a', '#f7efe0', '#cdbfa3', tall=True)),
    ('eye-deadlock', '데드락 눈알', lambda: eye('#8d7bd6', '#5f4fa8', '#ffd166', slit=True)),
    ('spike-error', '컴파일 에러 가시공', lambda: spike('#e8505f', '#a8303f', '#ffd166', n=10)),
    ('crab-square', '대괄호 게', lambda: crab('#4fc1c9', '#2f8a94', square=True)),
    ('worm-for', 'for 지네', lambda: worm('#9be06f', '#62a83f', '#ff6b81', spiky=True)),
]
NORMAL = {key: make for key, _, make in KINDS}
NAMES = [name for _, name, _ in KINDS]

if __name__ == '__main__':
    import sys
    prev = Image.new('RGBA', (10 * 50, 4 * 26), (42, 41, 64, 255))
    for k, make in enumerate(NORMAL.values()):
        frames = make()
        for i in (0, 1):
            prev.alpha_composite(frames[i * 2], ((k % 10) * 50 + i * 25, (k // 10) * 52 + 0))
            prev.alpha_composite(frames[i * 2 + 1], ((k % 10) * 50 + i * 25, (k // 10) * 52 + 26))
    prev.resize((prev.width * 4, prev.height * 4), Image.NEAREST).save(sys.argv[1])
