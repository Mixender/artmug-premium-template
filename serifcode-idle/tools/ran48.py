"""48x48, 12-frame run cycle (facing right) for 루리카와 란.

Style follows the supplied reference sprite: side profile, no outlines, flat two-tone
colours, thin limbs, a wide leaning stride. Only the style is borrowed; the character is ours.
"""
import math
from PIL import Image
from ran64 import ell, ring, stroke, poly, rect, shift

N, SIZE = 12, 48          # frames in the run cycle, canvas size
P = dict(
    hair='#ee6fb0', hair_d='#b8457f', skin='#ffe2d2', skin_d='#dba898', eye='#f7c93e', ink='#2b2433',
    lip='#b8756b', clip='#e0364f', halo='#f7c93e', coat='#fbfbff', coat_d='#b9bfdd',
    top='#3b3a4c', badge='#f5d142', denim='#6f8fc4', denim_d='#4b659a', shark='#a9c1ea', shark_d='#7c97c8',
    wing='#f7f8ff', wing_d='#bcc3e3', gold='#f7c93e', white='#ffffff',
)
# ankle position relative to the hip through one stride (x forward, y down)
STANCE = 0.35             # share of the stride a foot spends on the ground


def foot_at(phase):
    """Ankle position relative to the hip (x forward, y down) as one smooth loop.

    The foot slides back along the ground at constant speed, then lifts, kicks up behind and
    swings forward. A continuous curve keeps every frame the same distance apart in time, so
    the cycle does not hitch at any frame count."""
    p = phase % 1
    if p < STANCE:
        return (8 - 16 * p / STANCE, 16)
    q = (p - STANCE) / (1 - STANCE)
    s = q * q * (3 - 2 * q)
    lift = math.sin(math.pi * q)
    x = -8 + 16 * s - 5 * lift * (1 - q) + 3 * lift * q
    y = 16 - (12 * (1 - q) + 7 * q) * lift ** 0.7
    return (x, y)


def bob_at(phase):
    return round(math.sin(4 * math.pi * phase))


def run_arm(phase):
    c = math.cos(2 * math.pi * phase)
    ex, ey = -3 * c - 1, 4
    return (ex, ey), (ex - 4 * c + 2, ey + 1 - 2 * abs(c) - 2 * max(0.0, -c))


def run_pose(f):
    p = f / N
    return dict(dy=bob_at(p), lag=bob_at(p - 1 / N), lean=2, th=2 * math.pi * p, wf=round(-math.cos(4 * math.pi * p)),
                near_foot=foot_at(p), far_foot=foot_at(p + 0.5), near_arm=run_arm(p), far_arm=run_arm(p + 0.5))


# Attack animations. Each starts and ends in READY and passes through three key poses:
# a big anticipation, the strike, and an overshooting follow-through. `hx` slides the whole
# body along the ground so she rocks back and then lunges; feet are placed to stay planted.
READY = dict(dy=0, lag=0, lean=2, hx=0, th=3.6, wf=0, near_foot=(6, 16), far_foot=(-5, 16), near_arm=((1, 4), (4, 6)), far_arm=((0, 4), (2, 5)))
ATTACKS = dict(
    # claw swipe: rear back with the arm high, then rake down through a deep lunge
    swipe=[
        dict(dy=-1, lag=0, lean=-2, hx=-2, th=0.0, wf=-2, near_foot=(5, 16), far_foot=(-3, 16), near_arm=((-4, -2), (-7, -8)), far_arm=((3, 2), (6, 0))),
        dict(dy=2, lag=-1, lean=5, hx=4, th=1.6, wf=2, near_foot=(8, 16), far_foot=(-10, 16), near_arm=((5, -1), (10, -2)), far_arm=((-3, 2), (-6, 3))),
        dict(dy=3, lag=2, lean=6, hx=5, th=3.2, wf=2, near_foot=(8, 16), far_foot=(-11, 15), near_arm=((4, 5), (8, 9)), far_arm=((-4, 1), (-7, 0))),
    ],
    # rising strike: sink low, then spring up off the ground with the hand overhead
    upper=[
        dict(dy=4, lag=2, lean=3, hx=-1, th=0.8, wf=2, near_foot=(7, 16), far_foot=(-6, 16), near_arm=((-2, 5), (-5, 8)), far_arm=((2, 3), (4, 1))),
        dict(dy=1, lag=3, lean=4, hx=3, th=2.0, wf=0, near_foot=(7, 16), far_foot=(-8, 16), near_arm=((5, 2), (9, -1)), far_arm=((-2, 3), (-5, 5))),
        dict(dy=-3, lag=0, lean=0, hx=4, th=3.4, wf=-2, near_foot=(4, 11), far_foot=(-4, 12), near_arm=((3, -4), (5, -10)), far_arm=((-3, 2), (-5, 5))),
    ],
    # thrust: coil back onto the rear foot, then drive forward at full stretch
    thrust=[
        dict(dy=1, lag=0, lean=-3, hx=-3, th=0.3, wf=-1, near_foot=(6, 16), far_foot=(-2, 16), near_arm=((-5, 1), (-4, 3)), far_arm=((4, 2), (7, 1))),
        dict(dy=2, lag=0, lean=6, hx=7, th=1.9, wf=2, near_foot=(8, 16), far_foot=(-13, 15), near_arm=((6, 0), (12, 0)), far_arm=((-4, 1), (-8, 2))),
        dict(dy=2, lag=2, lean=5, hx=7, th=3.5, wf=1, near_foot=(8, 16), far_foot=(-13, 16), near_arm=((6, 1), (11, 1)), far_arm=((-4, 2), (-7, 3))),
    ],
)
ATK_N = 12
ATK_TIMES = [0.0, 0.3, 0.42, 0.56, 0.86, 1.0]      # ready, wind-up (slow), strike (fast), follow-through, ready, ready


def _mix(a, b, t):
    if isinstance(a, tuple):
        return tuple(_mix(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def attack_pose(kind, t):
    keys = [READY] + ATTACKS[kind] + [READY, READY]
    for i in range(len(keys) - 1):
        t0, t1 = ATK_TIMES[i], ATK_TIMES[i + 1]
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)                       # ease in and out of each key pose
            pose = {k: _mix(keys[i][k], keys[i + 1][k], u) for k in READY}
            for k in ('dy', 'lag', 'wf', 'lean', 'hx'):
                pose[k] = round(pose[k])
            return pose
    return READY


def keyed(keys, times, t):
    """Pose at time t (0..1) along a list of key poses. Numbers ease between keys; other
    values (switches such as 'no_halo') flip halfway between the two keys."""
    t = min(max(t, 0), times[-1])
    for i in range(len(keys) - 1):
        t0, t1 = times[i], times[i + 1]
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            e = u * u * (3 - 2 * u)
            pose = {k: _mix(keys[i][k], keys[i + 1][k], e) for k in READY}
            for k in ('dy', 'lag', 'wf', 'lean', 'hx'):
                pose[k] = round(pose[k])
            src = keys[i + 1] if u > 0.5 else keys[i]
            pose.update({k: v for k, v in src.items() if k not in READY})
            return pose
    return dict(keys[-1])


# Skill casts, one 12-frame sheet per skill. The game moves the whole sprite (jump height, dashes,
# spins); these sheets draw what her limbs do meanwhile. Key times are fractions of the cast.
def K(**kw):
    return dict(READY, **kw)


UP = dict(no_halo=True, arm_back=True)
SKILLS = dict(
    # 헤일로 레이저 (0.75s): crouch, leap with knees tucked and a hand thrown to the sky, dive fist-first, land low
    skill=([
        READY,
        K(dy=4, lean=3, th=0.5, wf=2, near_foot=(7, 16), far_foot=(-6, 16), near_arm=((-3, 4), (-6, 7)), far_arm=((-2, 4), (-4, 6))),
        K(dy=-2, lag=2, lean=-1, th=1.6, wf=-2, near_foot=(4, 9), far_foot=(-5, 11), near_arm=((4, -4), (7, -13)), far_arm=((-3, -2), (-6, -6)), **UP),
        K(dy=-2, lag=0, lean=0, th=2.6, wf=2, near_foot=(3, 10), far_foot=(-4, 12), near_arm=((6, -4), (10, -16)), far_arm=((-3, 1), (-6, 0)), **UP),
        K(dy=0, lag=-2, lean=6, th=3.2, wf=-2, near_foot=(-2, 11), far_foot=(-9, 9), near_arm=((6, 2), (11, 7)), far_arm=((-4, -1), (-8, -4)), no_halo=True),
        K(dy=5, lag=2, lean=5, th=3.8, wf=2, near_foot=(8, 16), far_foot=(-9, 16), near_arm=((5, 5), (8, 9)), far_arm=((-4, 1), (-8, -1))),
        READY,
    ], [0.0, 0.11, 0.3, 0.62, 0.78, 0.88, 1.0]),
    # 천벌의 뇌정 (1.3s): float up with arms spread, then chop a hand down for each of three bolts
    skill_rain=([
        READY,
        K(dy=4, lean=2, th=0.4, wf=2, near_arm=((-2, 4), (-5, 7)), far_arm=((-1, 4), (-3, 6))),
        K(dy=-2, lag=2, lean=-2, th=1.2, wf=-2, near_foot=(2, 14), far_foot=(-3, 13), near_arm=((0, -5), (-2, -13)), far_arm=((4, -2), (8, -6)), **UP),
        K(dy=0, lag=-1, lean=4, th=1.8, wf=2, near_foot=(1, 14), far_foot=(-5, 12), near_arm=((6, 1), (11, 4)), far_arm=((-3, -1), (-7, -3)), no_halo=True),
        K(dy=-2, lag=1, lean=-2, th=2.4, wf=-2, near_foot=(2, 14), far_foot=(-3, 13), near_arm=((0, -5), (-2, -13)), far_arm=((4, -2), (8, -6)), **UP),
        K(dy=0, lag=-1, lean=4, th=3.0, wf=2, near_foot=(1, 14), far_foot=(-5, 12), near_arm=((6, 1), (11, 4)), far_arm=((-3, -1), (-7, -3)), no_halo=True),
        K(dy=-3, lag=1, lean=-3, th=3.6, wf=-2, near_foot=(3, 13), far_foot=(-2, 14), near_arm=((1, -5), (0, -14)), far_arm=((3, -4), (5, -11)), **UP),
        K(dy=1, lag=-2, lean=6, th=4.2, wf=2, near_foot=(-1, 13), far_foot=(-7, 11), near_arm=((6, 2), (11, 7)), far_arm=((5, 3), (9, 8)), no_halo=True),
        K(dy=-1, lag=0, lean=0, th=4.8, wf=0, near_foot=(2, 14), far_foot=(-3, 13), near_arm=((2, 3), (5, 4)), far_arm=((-2, 3), (-4, 4)), no_halo=True),
        K(dy=4, lag=2, lean=3, th=5.4, wf=2, near_foot=(7, 16), far_foot=(-7, 16), near_arm=((3, 4), (6, 6)), far_arm=((-3, 3), (-6, 3))),
        READY,
    ], [0.0, 0.1, 0.22, 0.29, 0.4, 0.52, 0.64, 0.75, 0.86, 0.96, 1.0]),
    # 깃날 폭풍 (1.3s): three spinning cuts (level, downward, rising), a tucked leap, then a two-handed dive
    skill_storm=([
        READY,
        K(dy=2, lean=-3, hx=-1, th=0.3, wf=-2, near_arm=((-4, 1), (-7, -1)), far_arm=((3, 2), (6, 1))),
        K(dy=1, lag=-1, lean=6, hx=3, th=1.0, wf=2, near_foot=(8, 15), far_foot=(-10, 14), near_arm=((6, -1), (12, -2)), far_arm=((-4, 1), (-8, 2)), no_halo=True),
        K(dy=0, lean=-2, hx=0, th=1.7, wf=-2, near_foot=(4, 14), far_foot=(-4, 15), near_arm=((2, -4), (-3, -9)), far_arm=((3, 1), (6, -1)), **UP),
        K(dy=2, lag=1, lean=6, hx=3, th=2.4, wf=2, near_foot=(8, 15), far_foot=(-10, 13), near_arm=((5, 4), (9, 9)), far_arm=((-4, -1), (-8, -3)), no_halo=True),
        K(dy=3, lean=1, hx=0, th=3.0, wf=2, near_foot=(6, 16), far_foot=(-5, 16), near_arm=((-2, 5), (-5, 8)), far_arm=((2, 3), (4, 2)), no_halo=True),
        K(dy=-2, lag=2, lean=1, hx=3, th=3.6, wf=-2, near_foot=(4, 11), far_foot=(-4, 12), near_arm=((4, -4), (7, -12)), far_arm=((-3, 2), (-6, 5)), **UP),
        K(dy=4, lean=2, hx=0, th=4.2, wf=2, near_foot=(6, 16), far_foot=(-6, 16), near_arm=((-2, 4), (-4, 7)), far_arm=((-1, 4), (-3, 7)), no_halo=True),
        K(dy=-3, lag=2, lean=-1, th=4.8, wf=-2, near_foot=(3, 9), far_foot=(-4, 10), near_arm=((1, -5), (2, -14)), far_arm=((3, -4), (5, -12)), **UP),
        K(dy=0, lag=-2, lean=7, th=5.4, wf=-2, near_foot=(-3, 10), far_foot=(-9, 8), near_arm=((6, 2), (11, 7)), far_arm=((5, 3), (9, 9)), no_halo=True),
        K(dy=5, lag=2, lean=5, th=6.0, wf=2, near_foot=(8, 16), far_foot=(-10, 16), near_arm=((5, 5), (9, 9)), far_arm=((4, 5), (7, 9))),
        READY,
    ], [0.0, 0.1, 0.22, 0.29, 0.37, 0.44, 0.53, 0.62, 0.74, 0.84, 0.92, 1.0]),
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


# Taking a hit: knocked back onto the rear foot, arms thrown up, eyes squeezed shut.
HURT = [
    READY,
    dict(dy=1, lag=-1, lean=-4, hx=-3, th=1.0, wf=-2, near_foot=(7, 16), far_foot=(-3, 16), near_arm=((3, -1), (6, -4)), far_arm=((4, 1), (7, -1)), hurt=True),
    dict(dy=2, lag=1, lean=-3, hx=-2, th=2.0, wf=0, near_foot=(7, 16), far_foot=(-3, 16), near_arm=((3, 1), (6, -1)), far_arm=((3, 2), (6, 1)), hurt=True),
    READY,
]
HURT_TIMES = [0.0, 0.25, 0.7, 1.0]
HURT_N = 6
FALL_ANGLES = [0, 30, 60, 95, 125, 110, 95, 90, 86, 90, 90, 90]   # blown off her feet: tumbles backward past flat in the air (frames 0-7), lands and settles (8-11)


def fall_frames(draw, hurt):
    """Collapse: stagger in the hurt pose with knees giving way, then tip over backward and lie
    on the ground. The upright drawing is turned in quarter-clean steps and set back on the floor."""
    out = []
    for i, ang in enumerate(FALL_ANGLES):
        pose = dict(hurt, dy=hurt['dy'] + min(i, 2), hurt=True)
        src = draw(pose)
        box = src.getbbox()
        big = Image.new('RGBA', (SIZE * 2, SIZE * 2), (0, 0, 0, 0))
        big.paste(src, (SIZE // 2, SIZE // 2))
        rot = big.rotate(ang, resample=Image.NEAREST)
        rb = rot.getbbox()
        k = ang / 90
        cx0 = (box[0] + box[2]) / 2
        x_left = round((cx0 * (1 - k) + (SIZE / 2 - 2) * k) - (rb[2] - rb[0]) / 2)
        frame = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        frame.alpha_composite(rot.crop(rb), (max(0, min(SIZE - (rb[2] - rb[0]), x_left)), max(0, 47 - (rb[3] - rb[1]))))
        out.append(frame)
    return out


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
        ay = 29 + fy                      # feet ignore the body bob, so they never jump at touchdown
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

    def arm(rel, sh, far):
        elbow = (sh[0] + rel[0][0], sh[1] + rel[0][1])
        hand = (sh[0] + rel[1][0], sh[1] + rel[1][1])
        part(stroke(sh, elbow, 1.6, 1.9) | stroke(elbow, hand, 1.9, 2.3), 'coat_d' if far else 'coat')
        if not far:
            sleeve = stroke(sh, elbow, 1.6, 1.9) | stroke(elbow, hand, 1.9, 2.3)
            tone(sleeve - shift(sleeve, 0, -1), 'coat', 'coat_d')
        part(ell(hand[0] + 2, hand[1] + 1, 1.0, 1.0), 'skin_d' if far else 'skin')

    hip = (22 + pose.get('hx', 0), 29 + dy)
    lean = pose['lean']                          # the upper body leans into the motion
    tx = hip[0] + lean                          # torso centre x
    hc = (tx + 2, 14 + dy)                      # head centre

    # back layers: far hair loop, wing, coat tail
    part(ring(hc[0] + 4, hc[1] - 6 + (lag - dy), 3.2, 3.4, 1.4), 'hair_d')
    wf = pose['wf']
    # soft feathered wing: a fluffy rounded shoulder, a row of small covert feathers, and long
    # round-ended flight feathers layered beneath, each with a shaded lower rim.
    root = (tx - 4, 23 + dy)

    def lobe(pix):
        part(pix, 'wing')
        tone(pix - shift(pix, 0, -1), 'wing', 'wing_d')

    for ex, ey in [(-6, 9), (-10, 8 + wf), (-13, 6 + wf), (-15, 3 + wf), (-16, -1 + wf)]:   # flight feathers, lowest first
        lobe(stroke((root[0] - 3, root[1]), (root[0] + ex, root[1] + ey), 1.7, 1.5))
    for cx, cy in [(-4, 4), (-7, 3 + wf), (-9, 1 + wf)]:                                     # coverts
        lobe(ell(root[0] + cx, root[1] + cy, 2.4, 2.0))
    lobe(ell(root[0] - 5, root[1] - 2 + wf * 0.5, 5.5, 3.4))                                 # fluffy shoulder
    a1, a2 = math.sin(th * 2) * 1.5, math.cos(th * 2) * 1.5
    coat = poly([(tx - 1, 20 + dy), (tx - 5, 21 + dy), (13 - a1, 29 + dy), (7 - a2, 38 + a1 / 2), (11 - a2, 41), (17 - a1, 39 + a2 / 2), (hip[0] - 2, 31 + dy), (tx - 2, 23 + dy)])
    part(coat, 'coat')
    tone(coat - shift(coat, 0, -2), 'coat', 'coat_d')
    tone(stroke((tx - 5, 24 + dy), (10 - a2, 38), 0.5), 'coat', 'coat_d')

    arm(pose['far_arm'], (tx + 2, 21 + dy), True)
    leg(pose['far_foot'], (hip[0] - 1, hip[1]), True)

    # torso: neck, crop top, midriff, shorts
    part(rect(tx, 19 + dy, tx + 2, 20 + dy), 'skin_d')
    part(poly([(tx - 3, 20 + dy), (tx + 3, 20 + dy), (tx + 4, 22 + dy), (tx + 4, 24 + dy), (tx - 3, 24 + dy)]), 'top')
    px(tx + 2, 22 + dy, 'badge'); px(tx + 2, 23 + dy, 'badge')
    part(rect(tx - 3, 25 + dy, tx + 2, 26 + dy), 'skin')
    part(rect(hip[0] - 3, 27 + dy, hip[0] + 3, 30 + dy), 'denim')
    tone(rect(hip[0] - 3, 27 + dy, hip[0] - 2, 30 + dy), 'denim', 'denim_d')

    leg(pose['near_foot'], hip, False)

    if pose.get('arm_back'):                    # raised arm passes behind the head so the face stays clear
        arm(pose['near_arm'], (tx - 2, 21 + dy), False)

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
    px(hc[0] + 3, hc[1] + 5, 'lip'); px(hc[0] + 4, hc[1] + 5, 'lip')                   # closed mouth
    if pose.get('hurt'):                                                               # eye squeezed shut: >
        for ex, ey in ((3, 2), (3, 3), (4, 2)):
            px(hc[0] + ex, hc[1] + ey, 'skin')
        px(hc[0] + 2, hc[1] + 1, 'ink'); px(hc[0] + 3, hc[1] + 2, 'ink'); px(hc[0] + 4, hc[1] + 2, 'ink'); px(hc[0] + 2, hc[1] + 3, 'ink')
        px(hc[0] + 3, hc[1] + 1, 'skin'); px(hc[0] + 4, hc[1] + 1, 'skin')
    part(rect(hc[0] - 2, hc[1] - 4, hc[0] - 1, hc[1] - 4), 'clip')
    px(hc[0], hc[1] - 7, 'hair'); px(hc[0] + 1, hc[1] - 8, 'hair')                     # ahoge

    if not pose.get('arm_back'):
        arm(pose['near_arm'], (tx - 2, 21 + dy), False)

    if not pose.get('no_halo'):                 # the halo is away overhead while she casts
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
    frames = [render(f) for f in range(N)] if len(sys.argv) < 3 else [render_attack(sys.argv[2], i) for i in range(ATK_N)]
    prev = Image.new('RGBA', (SIZE * 6, SIZE * 2), (126, 132, 150, 255))
    for i, fr in enumerate(frames):
        prev.alpha_composite(fr, ((i % 6) * SIZE, (i // 6) * SIZE))
    prev.resize((SIZE * 6 * 4, SIZE * 2 * 4), Image.NEAREST).save(sys.argv[1])
