"""Embed the pixel font into index.html.

Subsets fonts/Galmuri11.woff2 (SIL OFL, see fonts/Galmuri-LICENSE.txt) to the characters that
appear in index.html and writes it as a data URL between the FONT markers in the stylesheet.
Run again after adding new text: python3 tools/embed_font.py   (needs fonttools and brotli)
"""
import base64, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, 'index.html')
html = open(path, encoding='utf-8').read()
text = re.sub(r'/\*FONT\*/.*?/\*ENDFONT\*/', '', html, flags=re.S)
chars = set(text) | set('0123456789.,+-×/%:!?()[]· ')
font = TTFont(os.path.join(ROOT, 'fonts', 'Galmuri11.woff2'))
sub = subset.Subsetter(subset.Options(layout_features=['*']))
sub.populate(unicodes=[ord(c) for c in chars])
sub.subset(font)
font.flavor = 'woff2'
buf = io.BytesIO(); font.save(buf)
block = "/*FONT*/@font-face { font-family: Galmuri; src: url(data:font/woff2;base64,%s) format('woff2'); }/*ENDFONT*/" % base64.b64encode(buf.getvalue()).decode()
assert '/*FONT*/' in html
open(path, 'w', encoding='utf-8').write(re.sub(r'/\*FONT\*/.*?/\*ENDFONT\*/', lambda m: block, html, flags=re.S))
print('font bytes', len(buf.getvalue()), 'chars', len(chars))
