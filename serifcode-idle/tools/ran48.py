"""48x48, 8-frame run cycle (facing right) for 루리카와 란.

Style follows the supplied reference sprite: side profile, no outlines, flat two-tone
colours, thin limbs, a wide leaning stride. Only the style is borrowed; the character is ours.
"""
import math
from PIL import Image
from ran64 import ell, ring, stroke, poly, rect, shift

N, SIZE = 8, 48
P = dict(
    hair='#ee6fb0', hair_d='#b8457f', skin='#ffe2d2', skin_d='#dba898', eye='#f7c93e', ink='#2b2433',
    mouth='#c9304a', clip='#e0364f', halo='#f7c93e', coat='#fbfbff', coat_d='#b9bfdd',
    top='#3b3a4c', badge='#f5d142', denim='#6f8fc4', denim_d='#4b659a', shark='#a9c1ea', shark_d='#7c97c8',
    wing='#f4f6ff', wing_d='#b9bfdd', gold='#f7c93e', white='#ffffff',
)
# ankle position relative to the hip through one stride (x forward, y down)
FOOT = [(10, 13), (4, 16), (-4, 16), (-11, 11), (-12, 4), (-5, 6), (5, 8), (11, 10)]
BOB = [0, 1, 0, -1, 0, 1, 0, -1]


def render(f):
    buf = {}
    dy, lag = BOB[f], BOB[(f - 1) % N]
    th = 2 * math.pi * f / N

    def part(pix, color):
        for p in pix:
            buf[p] = P[color]

    def tone(pix, base, color):
        for p in pix:
            if buf.get(p) == P[base]:
                buf[p] = P[color]

    def px(x, y, color):
        buf[(x, y)] = P[color]

    def leg(i, hip, far):
        fx, fy = FOOT[i]
        grounded = fy >= 16
        ay = 45 if grounded else hip[1] + fy
        ankle = (hip[0] + fx, ay - 2)
        bend = 3.5 if fy < 12 else 1.5
        knee = ((hip[0] + ankle[0]) / 2 + bend, (hip[1] + ankle[1]) / 2 - (1 if fy < 9 else 0))
        skin = 'skin_d' if far else 'skin'
        part(stroke(hip, knee, 1.5, 1.2) | stroke(knee, ankle, 1.1, 0.9), skin)
        part(stroke(hip, ((hip[0] * 2 + knee[0]) / 3, (hip[1] * 2 + knee[1]) / 3), 2.0), 'denim_d' if far else 'denim')
        ax, ayy = round(ankle[0]), round(ankle[1])
        part(rect(ax - 1, ayy, ax + 1, ayy), 'gold')                                  # anklet
        # shark slipper: points along the direction the foot travels
        tilt = 0 if grounded else (-1 if fx > 0 else 1)
        col = 'shark_d' if far else 'shark'
        for sx in range(-1, 5):
            sy = ayy + 1 + round(tilt * sx / 3)
            px(ax + sx, sy, col); px(ax + sx, sy + 1, 'shark_d' if sx < 3 else 'white')
        px(ax + 3, ayy + 1 + round(tilt), 'ink')

    def arm(i, sh, far):
        a = 2 * math.pi * i / N
        c = math.cos(a)
        elbow = (sh[0] - 3 * c - 1, sh[1] + 4)
        hand = (elbow[0] + 4 * (-c) + 2, elbow[1] + 1 - 2 * abs(c) - (2 if c < 0 else 0))
        part(stroke(sh, elbow, 1.6, 1.9) | stroke(elbow, hand, 1.9, 2.3), 'coat_d' if far else 'coat')
        if not far:
            sleeve = stroke(sh, elbow, 1.6, 1.9) | stroke(elbow, hand, 1.9, 2.3)
            tone(sleeve - shift(sleeve, 0, -1), 'coat', 'coat_d')
        part(ell(hand[0] + 2, hand[1] + 1, 1.0, 1.0), 'skin_d' if far else 'skin')

    hip = (22, 29 + dy)
    lean = 2                                    # the upper body leans into the run
    tx = hip[0] + lean                          # torso centre x
    hc = (tx + 2, 14 + dy)                      # head centre

    # back layers: far hair loop, wing, coat tail
    part(ring(hc[0] + 4, hc[1] - 6 + (lag - dy), 3.2, 3.4, 1.4), 'hair_d')
    wf = [-1, 0, 1, 0][f % 4]
    root = (tx - 3, 23 + dy)
    for tip, col in [((6, 15 + wf * 2), 'wing'), ((4, 20 + wf * 2), 'wing'), ((6, 25 + wf), 'wing_d')]:
        part(stroke(root, tip, 2.0, 0.6), col)
    a1, a2 = math.sin(th * 2) * 1.5, math.cos(th * 2) * 1.5
    coat = poly([(tx - 1, 20 + dy), (tx - 5, 21 + dy), (13 - a1, 29 + dy), (7 - a2, 38 + a1 / 2), (11 - a2, 41), (17 - a1, 39 + a2 / 2), (hip[0] - 2, 31 + dy), (tx - 2, 23 + dy)])
    part(coat, 'coat')
    tone(coat - shift(coat, 0, -2), 'coat', 'coat_d')
    tone(stroke((tx - 5, 24 + dy), (10 - a2, 38), 0.5), 'coat', 'coat_d')

    arm((f + 4) % N, (tx + 2, 21 + dy), True)
    leg((f + 4) % N, (hip[0] - 1, hip[1]), True)

    # torso: neck, crop top, midriff, shorts
    part(rect(tx, 19 + dy, tx + 2, 20 + dy), 'skin_d')
    part(poly([(tx - 3, 20 + dy), (tx + 3, 20 + dy), (tx + 4, 22 + dy), (tx + 4, 24 + dy), (tx - 3, 24 + dy)]), 'top')
    px(tx + 2, 22 + dy, 'badge'); px(tx + 2, 23 + dy, 'badge')
    part(rect(tx - 3, 25 + dy, tx + 2, 26 + dy), 'skin')
    part(rect(hip[0] - 3, 27 + dy, hip[0] + 3, 30 + dy), 'denim')
    tone(rect(hip[0] - 3, 27 + dy, hip[0] - 2, 30 + dy), 'denim', 'denim_d')

    leg(f, hip, False)

    # head in profile
    back_loop = ring(hc[0] - 9, hc[1] - 1 + (lag - dy), 4.2, 4.6, 1.7)
    part(back_loop, 'hair')
    tone(back_loop - shift(back_loop, 0, -1), 'hair', 'hair_d')
    hair = ell(hc[0] - 1, hc[1], 6.5, 6.2) | poly([(hc[0] - 7, hc[1]), (hc[0] - 7, hc[1] + 5), (hc[0] - 5, hc[1] + 7), (hc[0] - 2, hc[1] + 6), (hc[0] - 2, hc[1])])
    part(hair, 'hair')
    tone(hair - shift(hair, 1, -2), 'hair', 'hair_d')
    face = (ell(hc[0] + 2, hc[1] + 2, 4.2, 4.2) & rect(hc[0], hc[1] - 1, hc[0] + 7, hc[1] + 7))
    part(face, 'skin')
    px(hc[0] + 6, hc[1] + 3, 'skin')                                                   # nose
    tone(rect(hc[0], hc[1] + 5, hc[0] + 2, hc[1] + 7), 'skin', 'skin_d')
    bangs = (ell(hc[0], hc[1] - 2, 6.5, 4.5) & rect(hc[0] - 7, hc[1] - 6, hc[0] + 6, hc[1] + 0)) | poly([(hc[0] - 1, hc[1]), (hc[0] + 1, hc[1]), (hc[0], hc[1] + 4)]) | rect(hc[0] + 4, hc[1], hc[0] + 5, hc[1] + 1)
    part(bangs, 'hair')
    part(rect(hc[0] + 2, hc[1] + 1, hc[0] + 4, hc[1] + 1), 'ink')                      # lash
    px(hc[0] + 3, hc[1] + 2, 'eye'); px(hc[0] + 3, hc[1] + 3, 'eye'); px(hc[0] + 4, hc[1] + 2, 'ink')
    px(hc[0] + 4, hc[1] + 5, 'mouth'); px(hc[0] + 5, hc[1] + 5, 'white')               # open grin with a fang
    part(rect(hc[0] - 2, hc[1] - 4, hc[0] - 1, hc[1] - 4), 'clip')
    px(hc[0], hc[1] - 7, 'hair'); px(hc[0] + 1, hc[1] - 8, 'hair')                     # ahoge

    arm(f, (tx - 2, 21 + dy), False)

    # halo with spikes, trailing the head by a frame
    hy = hc[1] - 11 + (lag - dy)
    part(ring(hc[0], hy, 7.5, 2.0, 1.0), 'halo')
    for x, y in [(hc[0] - 9, hy - 1), (hc[0] + 9, hy - 1), (hc[0] - 3, hy - 3), (hc[0] + 5, hy + 3)]:
        px(x, y, 'halo')

    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    for (x, y), col in buf.items():
        if 0 <= x < SIZE and 0 <= y < SIZE:
            img.putpixel((int(x), int(y)), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return img


if __name__ == '__main__':
    import sys
    frames = [render(f) for f in range(N)]
    prev = Image.new('RGBA', (SIZE * 4, SIZE * 2), (126, 132, 150, 255))
    for i, fr in enumerate(frames):
        prev.alpha_composite(fr, ((i % 4) * SIZE, (i // 4) * SIZE))
    prev.resize((SIZE * 4 * 5, SIZE * 2 * 5), Image.NEAREST).save(sys.argv[1])
