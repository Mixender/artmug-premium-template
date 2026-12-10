"""48x48 run cycle and attacks (facing right) for 아케호시 키요.

Shares the motion (stride, attack key poses, timing) with ran48.py and only draws a different
character: long dark-red hair, bunny-ear headgear, goggles, white jacket with pink sleeves,
white stockings and sneakers, a pink water tank on her back.
"""
import math
from PIL import Image
from ran64 import ell, stroke, poly, rect, shift
import ran48
from ran48 import N, SIZE, ATK_N, ATK_TIMES, READY, run_pose, _mix, keyed, HURT, HURT_TIMES, HURT_N, fall_frames

# 키요 fights from behind 란 at range, so her three attacks are casts that stay in place:
# each winds up, releases a bolt at the strike key and recoils.
ATTACKS = dict(
    # straight shot: hand drawn to the chest, punched out level, recoil kicks the arm up
    shot=[
        dict(dy=1, lag=0, lean=-2, hx=-1, th=0.2, wf=0, near_foot=(6, 16), far_foot=(-4, 16), near_arm=((-3, 2), (0, 0)), far_arm=((2, 3), (4, 2))),
        dict(dy=0, lag=0, lean=3, hx=1, th=1.8, wf=0, near_foot=(7, 16), far_foot=(-6, 16), near_arm=((6, 0), (12, -1)), far_arm=((-3, 2), (-6, 3))),
        dict(dy=0, lag=1, lean=-1, hx=-2, th=3.3, wf=0, near_foot=(6, 16), far_foot=(-5, 16), near_arm=((5, -3), (9, -7)), far_arm=((-2, 3), (-4, 4))),
    ],
    # overhand lob: arm cocked high behind the head, whipped forward and down
    lob=[
        dict(dy=1, lag=0, lean=-3, hx=-2, th=0.0, wf=0, near_foot=(5, 16), far_foot=(-3, 16), near_arm=((-4, -3), (-8, -8)), far_arm=((3, 2), (6, 0))),
        dict(dy=1, lag=-1, lean=4, hx=2, th=1.7, wf=0, near_foot=(8, 16), far_foot=(-7, 16), near_arm=((5, -3), (11, -5)), far_arm=((-3, 2), (-6, 4))),
        dict(dy=2, lag=2, lean=5, hx=2, th=3.2, wf=0, near_foot=(8, 16), far_foot=(-8, 16), near_arm=((5, 3), (9, 6)), far_arm=((-4, 1), (-7, 1))),
    ],
    # two-handed blast: crouch gathering both hands, shove them forward, slide back
    twin=[
        dict(dy=3, lag=1, lean=0, hx=-1, th=0.6, wf=0, near_foot=(6, 16), far_foot=(-5, 16), near_arm=((-2, 3), (1, 5)), far_arm=((-1, 3), (2, 5))),
        dict(dy=1, lag=2, lean=3, hx=1, th=2.0, wf=0, near_foot=(7, 16), far_foot=(-7, 16), near_arm=((6, -1), (11, -1)), far_arm=((6, 1), (11, 1))),
        dict(dy=1, lag=0, lean=0, hx=-3, th=3.4, wf=0, near_foot=(5, 16), far_foot=(-6, 16), near_arm=((5, -2), (9, -3)), far_arm=((5, 0), (9, 0))),
    ],
)


def attack_pose(kind, t):
    keys = [READY] + ATTACKS[kind] + [READY, READY]
    for i in range(len(keys) - 1):
        t0, t1 = ATK_TIMES[i], ATK_TIMES[i + 1]
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            pose = {k: _mix(keys[i][k], keys[i + 1][k], u) for k in READY}
            for k in ('dy', 'lag', 'wf', 'lean', 'hx'):
                pose[k] = round(pose[k])
            return pose
    return READY

P = dict(
    hair='#b5263c', hair_d='#7c172e', skin='#ffe2d2', skin_d='#dba898', eye='#e0283c', ink='#2b2433',
    lip='#b8756b', white='#fbfbff', white_d='#bfc5df', grey='#e3e6f2', lens='#ff8fb5', ear_in='#f0527a',
    sleeve='#f7a3c0', sleeve_d='#d6789c', strap='#6b4033', buckle='#f2d9a0', navy='#2a3157',
    tank='#ff7fae', tank_d='#d9548a', tank_l='#ffd0e2', red='#e0364f',
)


# Skill casts, one 12-frame sheet per skill. The game moves the whole sprite (hops, backflips,
# recoil slides); these sheets draw what her limbs do meanwhile. `tank` says where the tank is
# drawn: on her back, in her hand, or gone once thrown. Key times are fractions of the cast.
def K(**kw):
    return dict(READY, **kw)


GONE = dict(tank='none')
TUCK = dict(dy=3, lag=2, lean=5, hx=3, near_foot=(8, 16), far_foot=(-9, 16), near_arm=((5, 3), (9, 6)), far_arm=((-4, 1), (-7, 1)), tank='none')      # follow-through held low after the throw
SKILLS = dict(
    # 탱크 폭탄 (0.7s): reach back, heave the tank overhead, hurl it off a hop, tuck through a backflip, land with arms out
    skill=([
        READY,
        K(dy=1, lean=-1, th=0.3, near_foot=(6, 16), far_foot=(-5, 16), near_arm=((-4, 1), (-8, 2)), far_arm=((2, 3), (4, 2))),
        K(dy=2, lean=-4, hx=-2, th=1.0, near_foot=(5, 16), far_foot=(-3, 16), near_arm=((-3, -4), (-6, -10)), far_arm=((3, 1), (6, -1)), tank='hand'),
        K(dy=0, lag=-1, lean=6, hx=3, th=2.2, near_foot=(7, 13), far_foot=(-8, 12), near_arm=((6, -2), (11, -4)), far_arm=((-3, 2), (-6, 4)), **GONE),
        K(th=3.0, **TUCK),
        K(th=4.4, **TUCK),
        K(dy=4, lag=2, lean=1, th=5.2, near_foot=(7, 16), far_foot=(-7, 16), near_arm=((5, 0), (9, -2)), far_arm=((-4, 0), (-8, -2)), **GONE),
        K(**GONE),
    ], [0.0, 0.12, 0.29, 0.48, 0.6, 0.84, 0.92, 1.0]),
    # 초신성 (0.95s): hoist the tank overhead in both hands, slam it forward off a jump, backflip twice, land braced behind crossed arms
    skill_nova=([
        READY,
        K(dy=1, lean=-2, th=0.4, near_arm=((-1, -5), (-2, -12)), far_arm=((1, -5), (2, -11)), tank='hand'),
        K(dy=3, lean=-5, hx=-2, th=1.0, near_foot=(6, 16), far_foot=(-4, 16), near_arm=((-3, -4), (-6, -11)), far_arm=((-1, -5), (-3, -11)), tank='hand'),
        K(dy=-1, lag=-2, lean=7, hx=3, th=2.0, near_foot=(5, 12), far_foot=(-7, 11), near_arm=((6, 0), (11, 3)), far_arm=((5, 1), (10, 4)), **GONE),
        K(th=3.0, **TUCK),
        K(th=5.0, **TUCK),
        K(dy=3, lag=2, lean=-3, hx=-2, th=5.6, near_foot=(7, 16), far_foot=(-7, 16), near_arm=((4, -2), (6, -7)), far_arm=((5, -1), (7, -5)), **GONE),
        K(dy=3, lag=0, lean=-4, hx=-3, th=6.2, near_foot=(7, 16), far_foot=(-7, 16), near_arm=((4, -3), (7, -7)), far_arm=((5, -2), (8, -5)), **GONE),
        K(**GONE),
    ], [0.0, 0.1, 0.21, 0.36, 0.48, 0.74, 0.82, 0.95, 1.0]),
    # 유성우 (1.2s): crouch, jump aiming at the sky and fire three times with recoil, land, then cheer with a fist pump on each hop
    skill_meteor=([
        READY,
        K(dy=4, lean=2, th=0.4, near_arm=((1, 4), (4, 6)), far_arm=((0, 4), (3, 6))),
        K(dy=-1, lag=2, lean=-4, th=1.0, near_foot=(4, 10), far_foot=(-4, 12), near_arm=((4, -5), (9, -12)), far_arm=((3, -3), (7, -8))),
        K(dy=0, lag=0, lean=-6, th=1.4, near_foot=(5, 10), far_foot=(-3, 12), near_arm=((2, -5), (5, -10)), far_arm=((1, -3), (4, -7))),
        K(dy=-1, lag=1, lean=-4, th=1.8, near_foot=(4, 10), far_foot=(-4, 12), near_arm=((4, -5), (9, -12)), far_arm=((3, -3), (7, -8))),
        K(dy=0, lag=0, lean=-6, th=2.2, near_foot=(5, 10), far_foot=(-3, 12), near_arm=((2, -5), (5, -10)), far_arm=((1, -3), (4, -7))),
        K(dy=-1, lag=1, lean=-4, th=2.6, near_foot=(4, 10), far_foot=(-4, 12), near_arm=((4, -5), (9, -12)), far_arm=((3, -3), (7, -8))),
        K(dy=0, lag=0, lean=-7, th=3.0, near_foot=(6, 11), far_foot=(-2, 13), near_arm=((1, -5), (4, -9)), far_arm=((0, -3), (3, -6))),
        K(dy=4, lag=2, lean=2, th=3.6, near_foot=(7, 16), far_foot=(-7, 16), near_arm=((4, 3), (7, 5)), far_arm=((-3, 3), (-6, 4))),
        K(dy=-1, lag=1, lean=0, th=4.2, near_foot=(4, 13), far_foot=(-3, 13), near_arm=((3, -4), (5, -12)), far_arm=((-3, 2), (-5, 4))),
        K(dy=2, lag=-1, lean=1, th=4.8, near_arm=((3, -1), (6, -5)), far_arm=((-2, 3), (-4, 5))),
        K(dy=-1, lag=1, lean=0, th=5.4, near_foot=(4, 13), far_foot=(-3, 13), near_arm=((3, -4), (5, -12)), far_arm=((3, -3), (6, -9))),
        K(dy=2, lag=-1, lean=1, th=6.0, near_arm=((3, -1), (6, -5)), far_arm=((-2, 3), (-4, 5))),
        READY,
    ], [0.0, 0.1, 0.24, 0.3, 0.33, 0.36, 0.39, 0.43, 0.56, 0.66, 0.74, 0.82, 0.9, 1.0]),
)
def _grounded(key):
    """Both feet stay planted: any pose drawn with a lifted foot gets a standing stance chosen from
    its lean (lunge when leaning in, braced when leaning back), and the body never rises."""
    if key['near_foot'][1] >= 15.5 and key['far_foot'][1] >= 15.5 and key['dy'] >= 0:
        return key
    lean = key['lean']
    near, far = ((8, 16), (-9, 16)) if lean >= 4 else ((5, 16), (-4, 16)) if lean <= -2 else ((6, 16), (-5, 16))
    return dict(key, near_foot=near, far_foot=far, dy=max(key['dy'], 2 if lean >= 4 else 0))


SKILLS = {k: ([_grounded(p) for p in keys], times) for k, (keys, times) in SKILLS.items()}
SKILL, SKILL_TIMES = SKILLS['skill']


def render_skill(i, kind='skill'):
    keys, times = SKILLS[kind]
    return draw(keyed(keys, times, i / ATK_N))


def render_hurt():
    return [draw(keyed(HURT, HURT_TIMES, i / HURT_N)) for i in range(HURT_N)]


def render_down():
    return fall_frames(draw, HURT[2])


def render(f):
    return draw(run_pose(f))


def render_attack(kind, i):
    return draw(attack_pose(kind, i / ATK_N))


def draw(pose):
    buf = {}
    dy, lag, th = pose['dy'], pose['lag'], pose['th']

    def part(pix, color):
        for p in pix:
            buf[p] = P[color]

    def tone(pix, base, color):
        for p in pix:
            if buf.get(p) == P[base]:
                buf[p] = P[color]

    def px(x, y, color):
        buf[(x, y)] = P[color]

    def leg(foot, hip, far):
        fx, fy = foot
        grounded = fy >= 15.5
        ay = 29 + fy
        ankle = (hip[0] + fx, ay - 2)
        bend = 3.5 if fy < 12 else 1.5
        knee = ((hip[0] + ankle[0]) / 2 + bend, (hip[1] + ankle[1]) / 2 - (1 if fy < 9 else 0))
        sock = 'white_d' if far else 'white'
        whole = stroke(hip, knee, 1.5, 1.2) | stroke(knee, ankle, 1.1, 0.9)
        part(whole, sock)
        if not far:
            tone(whole - shift(whole, 1, 0), 'white', 'white_d')                      # shaded back edge
        part(stroke(hip, ((hip[0] * 3 + knee[0]) / 4, (hip[1] * 3 + knee[1]) / 4), 1.6), 'skin_d' if far else 'skin')   # thigh above the stocking
        ax, ayy = round(ankle[0]), round(ankle[1])
        # sneaker: pale upper, navy sole, points along the direction the foot travels
        tilt = 0 if grounded else (-1 if fx > 0 else 1)
        col = 'white_d' if far else 'grey'
        for sx in range(-1, 5):
            sy = ayy + 1 + round(tilt * sx / 3)
            px(ax + sx, sy, col); px(ax + sx, sy + 1, 'navy')
        px(ax + 4, ayy + 1 + round(tilt), 'red')

    def arm(rel, sh, far):
        elbow = (sh[0] + rel[0][0], sh[1] + rel[0][1])
        hand = (sh[0] + rel[1][0], sh[1] + rel[1][1])
        sleeve = stroke(sh, elbow, 1.6, 2.0) | stroke(elbow, hand, 2.0, 2.2)
        part(sleeve, 'sleeve_d' if far else 'sleeve')
        if not far:
            tone(sleeve - shift(sleeve, 0, -1), 'sleeve', 'sleeve_d')
            part(ell(sh[0], sh[1], 1.8, 1.6), 'white')                               # white shoulder
        cuff = ell(hand[0] + 0.5, hand[1] + 0.5, 2.3, 2.1)                            # puffy white cuff
        part(cuff, 'white_d' if far else 'white')
        if not far:
            tone(cuff - shift(cuff, 0, -1), 'white', 'white_d')
        part(ell(hand[0] + 3, hand[1] + 1, 1.0, 1.0), 'white_d' if far else 'grey')    # glove

    hip = (22 + pose.get('hx', 0), 29 + dy)
    lean = pose['lean']
    tx = hip[0] + lean
    hc = (tx + 2, 14 + dy)
    hl = lag - dy                               # trailing parts follow the body a frame late
    a1, a2 = math.sin(th * 2) * 1.5, math.cos(th * 2) * 1.5

    # back layers: far ear, long hair streaming behind, tail
    part(stroke((hc[0] + 2, hc[1] - 6), (hc[0] + 1, hc[1] - 11 + hl), 1.1, 0.9), 'white_d')
    # long straight hair hanging down her back in an A-line: narrow at the head, widening
    # evenly to a straight hem at knee height, swaying a little as one sheet
    sw = round(a1)
    hem = 37 + dy + hl
    bx0, bx1 = tx - 15 - sw, tx - 3 - sw // 2                         # hem, back and front ends
    hair_back = poly([(hc[0] - 4, hc[1] - 5), (hc[0] - 8, hc[1] + 1), (bx0, hem), (bx1, hem), (tx - 2, 24 + dy), (hc[0] - 2, hc[1] + 4)])
    part(hair_back, 'hair')
    for k in range(3):                                                # straight strands run root to hem
        x1 = bx0 + 2 + k * 4
        tone(stroke((hc[0] - 6 + k, hc[1] + 3), (x1, hem), 0.5), 'hair', 'hair_d')
    tone(hair_back - shift(hair_back, 1, 0), 'hair', 'hair_d')        # shaded back edge
    for x in range(bx0, bx1 + 1):                                     # hem cut in even steps
        if (x - bx0) % 3 == 1:
            buf.pop((x, hem), None)
    def draw_tank(tk):
        """Pink water tank with white caps; tk is its top-left corner."""
        tank = rect(tk[0], tk[1] + 1, tk[0] + 4, tk[1] + 9)
        part(tank, 'tank')
        tone(rect(tk[0], tk[1] + 1, tk[0], tk[1] + 9), 'tank', 'tank_d')
        tone(rect(tk[0], tk[1] + 7, tk[0] + 4, tk[1] + 9), 'tank', 'tank_d')            # water line
        part(rect(tk[0] + 3, tk[1] + 2, tk[0] + 3, tk[1] + 5), 'tank_l')
        part(rect(tk[0], tk[1], tk[0] + 4, tk[1]) | rect(tk[0], tk[1] + 10, tk[0] + 4, tk[1] + 10), 'white')
        part(rect(tk[0] + 1, tk[1] - 1, tk[0] + 3, tk[1] - 1), 'white_d')


    where = pose.get('tank', 'back')
    if where == 'back':
        draw_tank((tx - 8, 20 + dy))
        px(tx - 3, 22 + dy, 'white_d'); px(tx - 3, 28 + dy, 'white_d')                # frame brackets to the jacket

    arm(pose['far_arm'], (tx + 2, 21 + dy), True)
    leg(pose['far_foot'], (hip[0] - 1, hip[1]), True)

    # torso: high collar, white jacket, harness, belt, short skirt
    part(rect(tx - 1, 19 + dy, tx + 3, 20 + dy), 'white')
    px(tx + 3, 19 + dy, 'lens'); px(tx + 3, 20 + dy, 'lens')
    body = poly([(tx - 3, 20 + dy), (tx + 3, 20 + dy), (tx + 4, 22 + dy), (tx + 4, 26 + dy), (tx - 3, 26 + dy)])
    part(body, 'white')
    tone(rect(tx - 3, 20 + dy, tx - 2, 26 + dy), 'white', 'white_d')
    for i in range(5):                                                               # harness strap
        px(tx - 1 + i, 21 + dy + i, 'strap')
    part(rect(tx - 3, 26 + dy, tx + 4, 26 + dy), 'strap')
    px(tx + 3, 26 + dy, 'buckle')
    skirt = poly([(hip[0] - 4, 27 + dy), (hip[0] + 3, 27 + dy), (hip[0] + 4, 31 + dy), (hip[0] - 5, 31 + dy)])
    part(skirt, 'white')
    tone(skirt - shift(skirt, 0, -1), 'white', 'white_d')
    part(rect(hip[0] - 3, 28 + dy, hip[0] + 3, 28 + dy), 'strap')                     # hip belt
    px(hip[0] + 1, 28 + dy, 'buckle')
    part(rect(hip[0] - 6, 28 + dy, hip[0] - 4, 30 + dy), 'grey')                      # pouch
    px(hip[0] - 5, 29 + dy, 'red')
    px(hip[0] + 3, 29 + dy, 'ear_in'); px(hip[0] + 3, 30 + dy, 'sleeve')                # bunny charm

    leg(pose['near_foot'], hip, False)

    # head in profile
    hair = ell(hc[0] - 1, hc[1], 6.5, 6.2) | poly([(hc[0] - 7, hc[1]), (hc[0] - 8, hc[1] + 6), (hc[0] - 5, hc[1] + 8), (hc[0] - 2, hc[1] + 7), (hc[0] - 2, hc[1])])
    part(hair, 'hair')
    tone(hair - shift(hair, 1, -2), 'hair', 'hair_d')
    face = (ell(hc[0] + 2, hc[1] + 2, 4.2, 4.2) & rect(hc[0], hc[1] - 1, hc[0] + 7, hc[1] + 7))
    part(face, 'skin')
    px(hc[0] + 6, hc[1] + 3, 'skin')                                                   # nose
    tone(rect(hc[0], hc[1] + 5, hc[0] + 2, hc[1] + 7), 'skin', 'skin_d')
    bangs = (ell(hc[0], hc[1] - 2, 6.5, 4.5) & rect(hc[0] - 7, hc[1] - 6, hc[0] + 6, hc[1] + 0)) | rect(hc[0] + 4, hc[1], hc[0] + 5, hc[1] + 1)
    part(bangs, 'hair')
    lock = poly([(hc[0] - 2, hc[1]), (hc[0] + 1, hc[1]), (hc[0], hc[1] + 5), (hc[0] - 1, hc[1] + 9 + hl), (hc[0] - 2, hc[1] + 9 + hl)])   # long side lock
    part(lock, 'hair')
    tone(lock - shift(lock, 1, 0), 'hair', 'hair_d')
    part(rect(hc[0] + 2, hc[1] + 1, hc[0] + 4, hc[1] + 1), 'ink')                      # lash
    px(hc[0] + 3, hc[1] + 2, 'eye'); px(hc[0] + 3, hc[1] + 3, 'eye'); px(hc[0] + 4, hc[1] + 2, 'ink')
    px(hc[0] + 3, hc[1] + 5, 'lip'); px(hc[0] + 4, hc[1] + 5, 'lip')                   # closed mouth
    if pose.get('hurt'):                                                               # eye squeezed shut: >
        for ex, ey in ((3, 2), (3, 3), (4, 2), (3, 1), (4, 1)):
            px(hc[0] + ex, hc[1] + ey, 'skin')
        px(hc[0] + 2, hc[1] + 1, 'ink'); px(hc[0] + 3, hc[1] + 2, 'ink'); px(hc[0] + 4, hc[1] + 2, 'ink'); px(hc[0] + 2, hc[1] + 3, 'ink')
    # goggles pushed up on the forehead, strap around the head
    part(rect(hc[0] - 7, hc[1] - 4, hc[0], hc[1] - 4), 'white_d')
    part(rect(hc[0] + 1, hc[1] - 6, hc[0] + 5, hc[1] - 3), 'white')
    part(rect(hc[0] + 2, hc[1] - 5, hc[0] + 4, hc[1] - 4), 'lens')
    px(hc[0] + 5, hc[1] - 6, 'white_d'); px(hc[0] + 1, hc[1] - 3, 'white_d')
    # near bunny ear: white shell, pink inside, tipped back and trailing a frame
    tip = (hc[0] - 4, hc[1] - 11 + hl)
    part(stroke((hc[0] - 2, hc[1] - 6), tip, 1.5, 1.1), 'white')
    part(stroke((hc[0] - 2.5, hc[1] - 8), (tip[0] + 0.3, tip[1] + 1), 0.5), 'ear_in')
    part(rect(hc[0] - 3, hc[1] - 6, hc[0] - 1, hc[1] - 5), 'white_d')                  # ear mount

    arm(pose['near_arm'], (tx - 2, 21 + dy), False)
    if where == 'hand':                                                               # tank hoisted in her throwing hand
        hand = pose['near_arm'][1]
        draw_tank((round(tx - 2 + hand[0]) - 1, round(21 + dy + hand[1]) - 9))

    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    for (x, y), col in buf.items():
        if 0 <= x < SIZE and 0 <= y < SIZE:
            img.putpixel((int(x), int(y)), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return img


if __name__ == '__main__':
    import sys
    frames = [render(f) for f in range(N)] if len(sys.argv) < 3 else [render_attack(sys.argv[2], i) for i in range(ATK_N)]
    prev = Image.new('RGBA', (SIZE * 6, SIZE * 2), (126, 132, 150, 255))
    for i, fr in enumerate(frames):
        prev.alpha_composite(fr, ((i % 6) * SIZE, (i // 6) * SIZE))
    prev.resize((SIZE * 6 * 4, SIZE * 2 * 4), Image.NEAREST).save(sys.argv[1])
