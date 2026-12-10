"""Export every sprite sheet and embed them into index.html.

Heroes use the 48x48 reference-style rigs (ran48.py for 루리카와 란, kiyo48.py for 아케호시 키요):
a 12-frame run cycle and three 12-frame attacks each. Effects come from fx.py, monsters from
monsters.py. ran64.py holds the shared shape helpers.

Usage: python3 tools/make_sprites.py
Writes sprites/*.png sheets with GIF previews and rewrites the SPRITES block in index.html.
"""
import base64, io, json, os, re
from PIL import Image
import ran48
import kiyo48
import fx
import monsters
import gear_icons

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEROES = dict(a=('rurikawa-ran', ran48), b=('akehoshi-kiyo', kiyo48))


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


def main():
    os.makedirs(os.path.join(ROOT, 'sprites'), exist_ok=True)
    run = ', '.join('%s: %s' % (k, export(name + '-run', [rig.render(f) for f in range(rig.N)], 8)) for k, (name, rig) in HEROES.items())
    atk = ', '.join('%s: [%s]' % (k, ', '.join(export('%s-attack-%s' % (name, kind), [rig.render_attack(kind, i) for i in range(rig.ATK_N)], 8) for kind in rig.ATTACKS))
                    for k, (name, rig) in HEROES.items())
    # per-hero extras: skill cast (12 frames), hurt (6) and collapse (12)
    extra = ', '.join('%s: { %s, hurt: %s, down: %s }' % (k, ', '.join('%s: %s' % (kind, export(name + '-' + kind.replace('_', '-'), [rig.render_skill(i, kind) for i in range(rig.ATK_N)], 8)) for kind in rig.SKILLS),
                      export(name + '-hurt', rig.render_hurt(), 8), export(name + '-down', rig.render_down(), 8)) for k, (name, rig) in HEROES.items())
    effects = ', '.join('%s: %s' % (k, export('fx-' + k, make(), 6)) for k, make in fx.SHEETS.items())
    mons = ', '.join(export('monster-' + k, make(), 8) for k, make in monsters.NORMAL.items())
    boss = ', '.join(export('boss-' + key, make(), 6) for key, _, make in monsters.BOSSES)
    mega = export('boss-mega-' + monsters.MEGA[0], monsters.MEGA[2](), 5)
    gs = gear_icons.sheet(); gs.save(os.path.join(ROOT, 'sprites', 'gear-icons.png')); gb = io.BytesIO(); gs.save(gb, 'PNG')
    gear = 'data:image/png;base64,' + base64.b64encode(gb.getvalue()).decode()
    html_path = os.path.join(ROOT, 'index.html')
    html = open(html_path, encoding='utf-8').read()
    block = "/*SPRITES*/ const RUN_SHEETS = { %s }, ATK_SHEETS = { %s }, HERO_SHEETS = { %s }, FX_SHEETS = { %s }, MON_SHEETS = [%s], MON_NAMES = %s, BOSS_SHEETS = [%s], BOSS_NAMES = %s, MEGA_SHEET = %s, MEGA_NAME = %s, GEAR_SHEET = '%s'; /*END*/" % (run, atk, extra, effects, mons, json.dumps(monsters.NAMES, ensure_ascii=False), boss, json.dumps([n for _, n, _ in monsters.BOSSES], ensure_ascii=False), mega, json.dumps(monsters.MEGA[1], ensure_ascii=False), gear)
    assert '/*SPRITES*/' in html
    html = re.sub(r'/\*SPRITES\*/.*?/\*END\*/', lambda m: block, html, flags=re.S)
    open(html_path, 'w', encoding='utf-8').write(html)
    print('ok', len(block))


if __name__ == '__main__':
    main()
