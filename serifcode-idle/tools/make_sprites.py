"""Generate 8-frame run-cycle sprite sheets (facing right) for the two heroes.

루리카와 란 uses the 48x48 reference-style rig in ran48.py (ran64.py holds the shape helpers and the earlier 64x64 version); the placeholder second member uses the 32x32 rig below.

Usage: python3 tools/make_sprites.py
Writes sprites/<name>-run.png (256x32 sheet), a 6x GIF preview, and embeds the
sheets into index.html between the SPRITES markers.
"""
import base64, io, math, os, re
from PIL import Image
import ran48
import fx
import monsters

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N, SIZE = 8, 32
OUTLINE = '#1a1722'

# foot position relative to the hip for each frame of the stride (x forward, y down)
FOOT = [(5, 7), (2, 8), (-2, 8), (-5, 6), (-5, 3), (-1, 3), (3, 4), (6, 5)]
BOB = [0, 0, -1, -1, 0, 0, -1, -1]

HEAD = [
    '........H.......',
    '.....HHHHHHH....',
    '...HHHHHHHHHH...',
    '..HHHHHHHHHHHH..',
    '..HHHHHHHHHHHHH.',
    '..HHhHHHRRHHHHH.',
    '..HHhHHHHHHHHHH.',
    '..HHhHHSSHHSSHH.',
    '..HHhHSSEKSSEKH.',
    '..HHhHSSEKSSEKS.',
    '...HhHSSSSSMMSS.',
    '...HhhSSSSSSSS..',
    '....hh.SSSSSS...',
]
RING6 = ['.HHHH.', 'HH..HH', 'H....H', 'H....H', 'HH..HH', '.HHHH.']
RING4 = ['.HH.', 'H..H', 'H..H', '.HH.']

CHARS = {
    'rurikawa-ran': dict(  # 루리카와 란 (한 사람의 이름)
        pal=dict(H='#ee6fb0', h='#c4508f', S='#ffe9dc', s='#e9c4b8', E='#f5c542', K=OUTLINE, R='#e0364f', M='#d8394f',
                 Y='#f5c542', W='#ffffff', w='#c9cde6', T='#2c2c36', L='#f5d142', D='#6f8fc4', d='#4f6ea3',
                 B='#9db8e6', b='#7d98c9', F='#f1f3ff', f='#bcc3e6', A='#f5c542'),
        halo=True, wings=True, coat=True, loops=True, top_rows=3, sleeve='W', sleeve_w=2, anklet=True),
    'member-b': dict(  # 두 번째 멤버: 시안을 받기 전 임시 디자인
        pal=dict(H='#8fc7ff', h='#5f97dd', S='#ffe9dc', s='#e9c4b8', E='#3d6fd1', K=OUTLINE, R='#8fc7ff', M='#d8394f',
                 T='#3a3d5c', L='#7fe0b0', D='#2a2c45', d='#1f2136', B='#f1f3ff', b='#c9cde6', W='#3a3d5c', w='#2a2c45'),
        halo=False, wings=False, coat=False, loops=False, tail=True, top_rows=5, sleeve='W', sleeve_w=2, anklet=False),
}


def line(p0, p1):
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


def render(c, f):
    px = {}
    pal = c['pal']
    dy, lag = BOB[f], BOB[(f - 1) % N]
    th = 2 * math.pi * f / N

    def put(x, y, k):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            px[(x, y)] = pal[k]

    def grid(rows, x0, y0):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != '.':
                    put(x0 + x, y0 + y, ch)

    def thick(p0, p1, k, w=2):
        for x, y in line(p0, p1):
            for i in range(w):
                put(x + i, y, k)

    def leg(i, hipx, skin):
        fx, fy = FOOT[i]
        hip = (hipx, 23 + dy)
        ay = min(23 + fy, 31) if fy >= 8 else 23 + dy + fy
        ankle = (hipx + fx, ay - 2)
        knee = ((hip[0] + ankle[0]) // 2 + (2 if fy < 7 else 1), (hip[1] + ankle[1]) // 2)
        thick(hip, knee, skin); thick(knee, ankle, skin)
        if c['anklet']:
            put(ankle[0], ankle[1], 'A'); put(ankle[0] + 1, ankle[1], 'A')
        shoe = 'B' if skin == 'S' else 'b'
        for sx, sy in [(0, -1), (1, -1), (2, -1), (0, 0), (1, 0), (2, 0), (3, 0)]:
            put(ankle[0] + sx, ay + sy, shoe)

    def arm(i, shx, far):
        a = 2 * math.pi * i / N
        hand = (shx + round(-4 * math.cos(a)), 18 + dy + 4 - round(1.5 * abs(math.cos(a))))
        thick((shx, 18 + dy), hand, 'w' if far else c['sleeve'], c['sleeve_w'])
        put(hand[0] + (1 if not far else 0), hand[1] + 1, 's' if far else 'S')

    hx0, hy0 = 9, 4 + dy  # head grid origin (row 0 is the ahoge)

    # back hair pieces
    if c['loops']:
        grid(RING4, hx0 + 12, hy0 + 2 + (lag - dy))
        grid(RING6, hx0 - 4, hy0 + 3 + (lag - dy))
    if c.get('tail'):
        sway = round(math.sin(th * 2))
        thick((hx0 + 2, hy0 + 8), (hx0 - 3, hy0 + 10 + sway), 'H', 2)
        thick((hx0 - 3, hy0 + 10 + sway), (hx0 - 5, hy0 + 13 + sway), 'h', 2)
    # wings
    if c['wings']:
        wf = [-1, 0, 1, 0][f % 4]
        root = (12, 18 + dy)
        for tip, k in [((4, 13 + wf * 2), 'F'), ((3, 16 + wf), 'F'), ((5, 19 + wf), 'f')]:
            thick(root, tip, k, 2)
    # coat tail streaming behind
    if c['coat']:
        for y in range(17, 28):
            left = round(12 - (y - 17) * 0.75 - math.sin(th * 2 + y * 0.6))
            for x in range(left, 14):
                put(x, y + dy, 'w' if x == left or y == 27 else 'W')
    arm((f + 4) % N, 16, True)
    leg((f + 4) % N, 15, 's')
    # torso
    top_end = 17 + c['top_rows']
    for y in range(17, 24):
        for x in range(13, 19):
            if y < top_end:
                put(x, y + dy, 'T')
            elif c['top_rows'] == 3 and y == 20:
                if x > 13: put(x, y + dy, 'S')
            else:
                put(x, y + dy, 'd' if x == 13 else 'D')
    put(17, 18 + dy, 'L'); put(17, 19 + dy, 'L')
    leg(f, 16, 'S')
    grid(HEAD, hx0, hy0)
    if not c['loops']:
        put(hx0 + 7, hy0 - 1, 'H')  # taller ahoge
    arm(f, 13, False)
    if c['halo']:
        y0 = 2 + lag
        for x in range(13, 21):
            put(x, y0 - 1, 'Y'); put(x, y0 + 1, 'Y')
        for x in (11, 12, 21, 22):
            put(x, y0, 'Y')

    # 1px outline around the silhouette
    for (x, y) in list(px):
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in px and 0 <= nx < SIZE and 0 <= ny < SIZE:
                px[(nx, ny)] = None
    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    for (x, y), col in px.items():
        col = col or OUTLINE
        img.putpixel((x, y), tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return img


def main():
    os.makedirs(os.path.join(ROOT, 'sprites'), exist_ok=True)
    embed = {}
    for name, c in CHARS.items():
        frames = [ran48.render(f) for f in range(ran48.N)] if name == 'rurikawa-ran' else [render(c, f) for f in range(N)]
        size = frames[0].width
        sheet = Image.new("RGBA", (size * len(frames), size), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * size, 0))
        sheet.save(os.path.join(ROOT, 'sprites', f'{name}-run.png'))
        big = []
        for fr in frames:
            bg = Image.new('RGBA', (size, size), (42, 41, 64, 255)); bg.alpha_composite(fr)
            big.append(bg.resize((384, 384), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        big[0].save(os.path.join(ROOT, 'sprites', f'{name}-run.gif'), save_all=True, append_images=big[1:], duration=round(720 / len(big) / 10) * 10, loop=0)
        buf = io.BytesIO(); sheet.save(buf, 'PNG')
        embed[name] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    def export(name, frames, scale):
        size = frames[0].width
        sheet = Image.new('RGBA', (size * len(frames), size), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * size, 0))
        sheet.save(os.path.join(ROOT, 'sprites', f'{name}.png'))
        big = []
        for fr in frames:
            bg = Image.new('RGBA', (size, size), (42, 41, 64, 255)); bg.alpha_composite(fr)
            big.append(bg.resize((size * scale, size * scale), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        big[0].save(os.path.join(ROOT, 'sprites', f'{name}.gif'), save_all=True, append_images=big[1:], duration=60 if len(big) >= 12 else 90, loop=0)
        buf = io.BytesIO(); sheet.save(buf, 'PNG')
        return "['data:image/png;base64,%s', %d, %d]" % (base64.b64encode(buf.getvalue()).decode(), size, len(frames))

    atk = ', '.join(export('rurikawa-ran-attack-' + kind, [ran48.render_attack(kind, i) for i in range(ran48.ATK_N)], 8) for kind in ran48.ATTACKS)
    effects = ', '.join('%s: %s' % (k, export('fx-' + k, make(), 6)) for k, make in fx.SHEETS.items())
    mons = ', '.join(export('monster-' + k, make(), 8) for k, make in monsters.NORMAL.items())
    boss = export('monster-boss', monsters.boss(), 6)
    html_path = os.path.join(ROOT, 'index.html')
    html = open(html_path, encoding='utf-8').read()
    block = "/*SPRITES*/ const RUN_SHEETS = { a: '%s', b: '%s' }, RUN_SIZE = { a: 48, b: 32 }, RUN_FRAMES = { a: %d, b: 8 }, ATK_SHEETS = [%s], FX_SHEETS = { %s }, MON_SHEETS = [%s], BOSS_SHEET = %s; /*END*/" % (embed['rurikawa-ran'], embed['member-b'], ran48.N, atk, effects, mons, boss)
    if '/*SPRITES*/' in html:
        html = re.sub(r'/\*SPRITES\*/.*?/\*END\*/', lambda m: block, html, flags=re.S)
        open(html_path, 'w', encoding='utf-8').write(html)
    print('ok', {k: len(v) for k, v in embed.items()})


if __name__ == '__main__':
    main()
