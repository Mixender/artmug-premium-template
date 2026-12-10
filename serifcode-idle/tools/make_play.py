"""Builds play.html, the version for other people to play, from index.html.

Removes the test panel (which leaves the Chzzk subscriber card as the last card) and marks the page with
data-play so the script uses its own save slot and does not let the subscription be switched on.
Run after every change to index.html (after embed_font.py).
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()


def cut(text, start, end):
    i = text.index(start); j = text.index(end, i) + len(end)
    return text[:i], text[i:j], text[j:]


a, dev, b = cut(s, '      <details class="dev"', '</details>\n')
s = a + b
s = s.replace('<small>PROTOTYPE</small>', '', 1)
s = re.sub(r'<title>.*?</title>', '<title>세리프코드 방치형 RPG</title>', s, count=1)
s, n = re.subn(r'<html\b', '<html data-play', s, count=1); assert n == 1
for gone in ('devReset', 'devMax', 'data-myth=', 'devStage'):
    assert ('id="%s"' % gone) not in s and (gone + '"') not in s.split('<script>')[0], gone
open(os.path.join(ROOT, 'play.html'), 'w', encoding='utf-8').write(s)
print('play.html', len(s))
