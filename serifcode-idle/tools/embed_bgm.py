"""Writes tools/bgm.json into index.html between the /*BGM*/ … /*END-BGM*/ markers."""
import os, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, 'tools', 'bgm.json')))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
s, n = re.subn(r'/\*BGM\*/.*?/\*END-BGM\*/', lambda m: '/*BGM*/ const BGM = ' + json.dumps(data, separators=(',', ':')) + '; /*END-BGM*/', s, count=1, flags=re.S)
assert n == 1
open(p, 'w', encoding='utf-8').write(s); print('bgm embedded', len(data['lead']), 'steps')
