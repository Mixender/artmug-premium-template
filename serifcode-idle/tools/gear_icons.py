"""16x16 equipment icons: a hand-drawn shape for every item (24 lines x 4 grades + 4 signature items = 100 icons).
Order matches CONFIG.gear in index.html: line i, grade g -> index i*4+g; signature items -> 96..99.
Legend: . empty | m main  l light  d dark | s second material  t its shade | a grade accent | w white | k outline"""
from PIL import Image

GRADES = [dict(a='#5aa9ff', sp=0), dict(a='#c77dff', sp=0), dict(a='#ffd166', sp=1), dict(a='#ff5f7a', sp=2), dict(a='#7df9ff', sp=2)]
GOLD = ('#ffd166', '#fff2b8', '#c98a2b'); PINK = ('#ff8fb8', '#ffd0e2', '#c2557f'); WHITE = ('#f1ecff', '#ffffff', '#a9a3cf')
STEEL = ('#9aa6c4', '#d8e0f5', '#5b6587'); RED = ('#e8485c', '#ff9aa6', '#9c2338'); BROWN = ('#a8744a', '#d9a878', '#6e4526')
GREEN = ('#5fcf7a', '#b4f2c0', '#2f8a4c'); NAVY = ('#4a558f', '#8792cc', '#2a3160'); TANK = ('#ff7fae', '#ffc2d9', '#c04f7c')

ART = [
 # ── 란 무기 ──
 (GOLD, WHITE, """
....llllll....
..llmmaammll..
.lmm......mmd.
.lm........md.
.mm........md.
.dmm......mdd.
..ddmmaammdd..
....dddddd....
"""),
 (WHITE, GOLD, """
...........ll.
..........lml.
.........lmmd.
........lmmd..
.......lmmd...
......lmmd....
..a..lmmd.....
..sasmmd......
...sas........
..tsasa.......
.tst..a.......
.tt...........
"""),
 (NAVY, GOLD, """
..mmmmmmmmm...
.lmmmmmmmmmd..
.lmmmsmmmmmd..
.lmmmsmmmmmd..
.lmsssssmmmd..
.lmmmsmmmmmd..
.lmmmsmmmmmd..
.lmmmammmmmd..
.lmmmmmmmmmd..
.lwwwwwwwwwd..
.ddddddddddd..
"""),
 (GOLD, WHITE, """
......a.......
......s.......
..s..lll..s...
....lmmml.....
...lm...md....
as.lm.a.md.sa.
...lm...md....
....dmmmd.....
..s..ddd..s...
......s.......
......a.......
"""),
 # ── 란 방어구 ──
 (PINK, WHITE, """
....lllll.....
..llmmmmmml...
.lmmmmmmmmmd..
.lmmsssssmmd..
lmmsttttttmmd.
lmmst....tsmd.
lmmst....tsmd.
lmmst....tsmd.
.lmmst..tsmd..
.lmmma..ammd..
..dddd..ddd...
"""),
 (STEEL, GOLD, """
.ll.......ll..
lmmlsssssmmmd.
lmmmmmsmmmmmd.
.lmmmmsmmmmd..
.lmmmasammmd..
.lmmmmsmmmmd..
..lmmmsmmmd...
..lmmmmmmmd...
...lmmmmmd....
....dmmmd.....
.....ddd......
"""),
 (PINK, GOLD, """
.ll.......ll..
lmml.....lmmd.
lmmml...lmmmd.
lmmmmlalmmmmd.
.lmmmaaammmd..
lmmmmdadmmmmd.
lmmmd.s.dmmmd.
lmmd.sts.dmmd.
.dd..s.s..dd..
....s...s.....
....t...t.....
"""),
 (PINK, WHITE, """
....ssasss....
...sllllllt...
..lmmmmmmmmd..
..lmmmmmmmmd..
.lmmmmmmmmmmd.
.lmmmmmmmmmmd.
.lmmmlmmmdmmd.
lmmmmlmmmdmmmd
lmmmlmmmmmdmmd
lmmdlmmddmdmmd
.dd..dd..dd.d.
"""),
 # ── 란 장신구 ──
 (WHITE, GOLD, """
..............
ll.........ll.
lml..sss..lmd.
lmmlsaaaslmmd.
.lmmsawasmmd..
.lmmsaaasmmd..
..lmdsssdmd...
..ld.....ld...
..............
"""),
 (GOLD, STEEL, """
..ss.....ss...
.s.........s..
.s.........s..
.s.........s..
..s.......s...
...s.lll.s....
....lmmml.....
...lmmammd....
...lmaaamd....
...lmmammd....
....dmmmd.....
.....ddd......
"""),
 (GOLD, RED, """
......aa......
.....lmmd.....
....lmmmmd....
....lmmmmd....
...lmmmmmmd...
...lmmmmmmd...
..lmmmmmmmmd..
.lmmmmmmmmmmd.
.dddddddddddd.
.....sts......
......t.......
"""),
 (RED, GOLD, """
....sssss.....
...slllllt....
..slmmmmmdt...
..slmmammdt...
..slmaaamdt...
..slmmammdt...
..stmmmmmdt...
...stddddt....
...mmtttmm....
..lmmd.lmmd...
..lmd...lmd...
..dd.....dd...
"""),
 # ── 키요 무기 ──
 (STEEL, RED, """
..............
..........ll..
ssss.....lmmd.
stttllllllmmd.
sattmmmmmmmma.
sattmmmmmmmma.
stttddddddmmd.
ssss.....dmmd.
..........dd..
"""),
 (TANK, STEEL, """
..............
.....ssss.....
lllllsaasl....
lmmmmmmmmmlss.
lmmmmmmmmmdtt.
ddddmmmmddd...
...lmmd.s.....
...lmmdss.....
...lmmd.......
...lmmd.......
...dddd.......
"""),
 (TANK, STEEL, """
.....sss......
....sttts.....
...llllllll...
..lmmmmmmmmd..
..lmlmmmmmmd..
..aaaaaaaaaa..
..lmlmmmmmmd..
..lmlmmmmmmd..
..aaaaaaaaaa..
..lmmmmmmmmd..
..lmmmmmmmmd..
...dddddddd...
"""),
 (STEEL, RED, """
....lllll.....
...lmmmmmd....
..lm..s..md...
.lm...s...md..
.lm...s...md..
.lmsss.sssmd..
.lm...s...md..
.lm...s...md..
..lm..s..md...
...dmmmmmd.aa.
....ddddd..aa.
"""),
 # ── 키요 방어구 ──
 (WHITE, TANK, """
....ll..ll....
..llmmaammll..
.lmmmmssmmmmd.
lmmmmmssmmmmmd
smmlmmssmmdmms
ssmlmmssmmdmss
.ssmmmssmmmss.
...lmmssmmd...
...lmmssmmd...
...lmmssmmd...
...dddddddd...
"""),
 (WHITE, TANK, """
..ll......ll..
.lmml....lmml.
.lmsd....lmsd.
.lmsd....lmsd.
.lmsd....lmsd.
.lmmd....lmmd.
..lmdaaaalmd..
..aaaaaaaaaa..
.aa........aa.
.a..........a.
.a..........a.
"""),
 (WHITE, RED, """
....aaaaaa....
....a....a....
.llllllllllll.
.lmmmmmmmmmmd.
.lmmmmssmmmmd.
.lmmmmssmmmmd.
.lmmssssssmmd.
.lmmssssssmmd.
.lmmmmssmmmmd.
.lmmmmssmmmmd.
.dddddddddddd.
"""),
 (BROWN, GOLD, """
..............
..............
..............
llllllllllllll
mmmmlsssstmmmm
mammls..stmmam
mammls..stmmam
mmmmlsssstmmmm
dddddddddddddd
..sts....sts..
..sts....sts..
...t......t...
"""),
 # ── 키요 장신구 ──
 (GREEN, GOLD, """
...lll.lll....
..lmmmlmmmd...
..lmmmmmmmd...
...lmmammd....
.lll.maa.lll..
lmmmmaaammmmd.
lmmmmmammmmmd.
.ddd.mmm.ddd..
...lmmdmmd....
...dmd.dmd.s..
....d...d.ss..
..........s...
"""),
 (RED, STEEL, """
.....lll......
..l.lmmmd.l...
.lmlmmmmmdmd..
..lmmd.dmmd...
.lmmd.a.dmmd..
.lmm.asa.mmd..
.lmmd.a.dmmd..
..lmmd.dmmd...
.lmdmmmmmdmd..
..d.dmmmd.d...
.....sss......
.....sts......
"""),
 (RED, NAVY, """
..............
..............
.ssssssssssss.
sllllsttsllllt
slmmmdtslmmmdt
slmwmdtslmwmdt
slmmmdtslmmmdt
sdddddtsdddddt
.ssss.aa.ssss.
..............
"""),
 (STEEL, RED, """
.....mm.......
..m..mm..m....
.mmmlmmmmmm...
..lmmmmmmd....
.lmmdssdmmd...
mmmmsaasmmmm..
mmmmsaasmmmm..
.lmmdssdmmd...
..lmmmmmmd....
.mmmdmmdmmm...
..m..mm..m....
.....mm.......
"""),
 # ── 전용 레전드리 ──
 (GOLD, WHITE, """
......w.......
.....waw......
...llllllll...
.llmmaaaammll.
lmm........mmd
lm..llllll..md
lm.lmmaammd.md
dmmlm....mdmmd
.ddmmmaammmdd.
...dddddddd...
.....waw......
......w.......
"""),
 (WHITE, GOLD, """
l.....aa.....l
ml...asaa...lm
mml..asaa..lmm
.mmllsaasllmm.
lmmmmsaasmmmmd
.lmmmmaammmmd.
ldmmmmaammmmdl
.lmmmdaadmmmd.
..lmmd..dmmd..
.lmmd....dmmd.
.ldd......ddl.
"""),
 (RED, GOLD, """
......ll......
.....lmmd.....
.....lmmd.....
....lmmmmd....
llllmmssmmdddd
.lmmmsaasmmmd.
..lmmsaasmmd..
...lmmssmmd...
..lmmmmmmmmd..
..lmmmddmmmd..
.lmmd....dmmd.
.ld........dd.
"""),
 (TANK, GOLD, """
....ssssss....
....st..ts....
..llllllllll..
.lmmmmmmmmmmd.
.ssssssssssss.
.lmlmmwwmmmmd.
.lmlmwaawmmmd.
.lmlmwaawmmmd.
.lmlmmwwmmmmd.
.ssssssssssss.
.lmmmmmmmmmmd.
..dddddddddd..
"""),
]
assert len(ART) == 28

# 등급별 모양: 계열 번호 -> (기존 ART 그림이 맡는 등급, [나머지 세 등급의 그림(등급 낮은 순)])
VAR = {
 0: (1, ["""
...llllll...
.lmm....mmd.
.lm......md.
.dmm....mdd.
...dddddd...
""", """
......w.......
..w...a...w...
....llllll....
..llmmaammll..
.lmm......mmd.
.lm........md.
.dmm......mdd.
..ddmmaammdd..
....dddddd....
""", """
...a..w..a....
.w..llllll..w.
..llmmaammll..
.lmm.llll.mmd.
lm..lmaamd..md
lm..dmaamd..md
.dmm.dddd.mmd.
..ddmmaammdd..
.w..dddddd..w.
...a..w..a....
"""]),
 1: (1, ["""
........ll.
.......lmd.
......lmd..
.....lmd...
..a.lmd....
..sasd.....
...sa......
..ts.a.....
.tt........
""", """
...........ll.
..........lmml
.........lmmmd
........lmmmd.
.......lmmmd..
.w....lmmmd...
.lwa.lmmmd....
..lsasmmd.....
...sasaw......
..tsassal.....
.tst..aal.....
.tt....w......
""", """
..........alll
.........almmd
........almmmd
.w.....almmmd.
.lw...almmmd..
.llw.almmmd...
..lssammmd....
...sasamd.wl..
..tsasasswll..
.tsts.ssall...
tst....aw.....
tt............
"""]),
 2: (1, ["""
.mmmmmmmmm.
lmmmmmmmmmd
lmmmmmmmmmd
lmmsssssmmd
lmmmmmmmmmd
lmmmmmmmmmd
lmmmmmmmmmd
lwwwwwwwwwd
.ddddddddd.
""", """
.lll.....lll..
lwwwll.llwwwd.
lwsswwlwwsswd.
lwwwwwlwwwwwd.
lwsswwawwsswd.
lwwwwwawwwwwd.
lwsswwawwsswd.
lwwwwwlwwwwwd.
mmmmmmammmmmm.
.ddddd.ddddd..
""", """
s.mmmmmmmmm.s.
.smmmmmmmmms..
.lmmmsssmmmd..
.lmmswwwsmmd..
.lmswaaawsmd..
.lmswaaawsmd..
.lmmswwwsmmd..
.lmmmsssmmmd..
.smmmmammmms..
s.wwwwwwwww.s.
..ddddddddd...
"""]),
 3: (2, ["""
.....s.....
...........
...lmmml...
..lm...md..
s.lm...md.s
..lm...md..
...dmmmd...
...........
.....s.....
""", """
....lllll....
..llmmmmmll..
.lmm.....mmd.
.lm..lml..md.
.lm.lm.md.md.
.lm.lmamd.md.
.lm..dmd..md.
.dmm.....mmd.
..ddmmmmmdd..
....ddddd....
""", """
......a.......
.s....w....s..
..s..lll..s...
...slmmmls....
..lmmm.mmmd...
awlm..a..mdwa.
..lmmm.mmmd...
...sdmmmds....
..s..ddd..s...
.s....w....s..
......a.......
"""]),
 4: (1, ["""
...lllll...
.llmmmmmd..
lmmmmmmmmd.
lmmtttttmd.
lmt.....tm.
lmt.....tm.
.mt.....tm.
.dd.....dd.
""", """
.....ssss.....
....sllllt....
..llmmaammll..
.lmmmmssmmmmd.
lmmlmmssmmdmmd
lmd.lmssmd.lmd
.d..lmssmd..d.
....lmssmd....
...lmmssmmd...
..lmmmssmmmd..
..dddddddddd..
""", """
w....aaaa....w
lw..sllllt..wl
llwlmmaammlwll
.llmmmssmmmll.
..lmmmssmmmd..
.wlmmassammdw.
wl.lmmssmmd.lw
l..lmmssmmd..l
..lmmmssmmmd..
.lmmmmssmmmmd.
.dddddddddddd.
"""]),
 5: (1, ["""
.ll.....ll.
lmml...lmmd
lmmmlllmmmd
.lmmmmmmmd.
.lmmmmmmmd.
.lmmmmmmmd.
..lmmmmmd..
..ddddddd..
""", """
lll......lll..
lmmllssslmmmd.
lmmmmmsmmmmmd.
ddlmmmsmmmddd.
..lmmasammd...
..lmasssamd...
..lmmasammd...
..lmmmsmmmd...
...lmmsmmd....
....dmmmd.....
.....ddd......
""", """
ss.........ss.
smsl.sss.lsms.
smmmlsasmmmms.
.smmmsasmmms..
..lmasssamd...
.wlmsaaasmdw..
..lmasssamd...
..lmmsasmmd...
.s.lmmsmmd.s..
....dmsmd.....
.....dsd......
"""]),
 6: (1, ["""
.l.....l.
lml...lmd
lmmlalmmd
lmmaaammd
lmmdadmmd
lmd...dmd
.d.....d.
""", """
ll..........ll
lmmll....llmmd
.dmmmllllmmmd.
...dmmaammd...
....lasssal...
....lsawasl...
....dasssad...
....m.dd.m....
...lm....md...
...lm....md...
...dd....dd...
""", """
.ll..w.w..ll..
lmml.aaa.lmmd.
lmmmlawalmmmd.
lmmmmaaammmmd.
.lmmmmammmmd..
lmmmmdadmmmmd.
lmmmd.s.dmmmd.
lmmd.sts.dmmd.
.dd.sts.sts.d.
...sts...sts..
...tt.....tt..
"""]),
 7: (1, ["""
...ssass...
..lmmmmmd..
..lmmmmmd..
.lmmmmmmmd.
.lmmmmmmmd.
.lmmlmdmmd.
.dd.dd.dd..
""", """
.w..ssasss..w.
...sllllllt...
..lmmmmmmmmd..
..lmwmmmmmmd..
.lmmmmmmwmmmd.
.lmmmmmmmmmmd.
.lmwmlmmmdmmd.
lmmmmlmwmdmmmd
lmmmlmmmmmdwmd
lmmdlmmddmdmmd
.dd..dd..dd.d.
""", """
.s..........s.
.ss.ssaass.ss.
.slsllllllsls.
..lmmmmmmmmd..
.lmmmmaammmmd.
.lmmmaawaammd.
.lmmmmaammmmd.
lmmmmlmmmdmmmd
lmmmlmmmmmdmmd
lmmdlmmddmdmmd
ldd.ldd.ddd.dd
"""]),
 8: (1, ["""
...sss...
..saaas..
.saawaas.
.saaaaas.
..saaas..
...sss...
....s....
""", """
......s.......
.....sas......
ll...sas...ll.
lml.ssasss.lmd
lmmlsaaaaslmmd
.lmmsawwasmmd.
..lmssaassmd..
...d.sas.d....
.....sas......
......s.......
""", """
l.....a......l
ml...sss....lm
mml.saaas..lmm
lmmlsawasllmmd
.lmmsaaasmmmd.
lmmmmsasmmmmmd
.lmmd.s.dmmmd.
..ld.sss..ld..
.....sas......
......s.......
"""]),
 9: (1, ["""
.s.....s.
.s.....s.
..s...s..
...lml...
..lmmmd..
..lmamd..
..lmmmd..
...ddd...
""", """
.llllllll.
lmmmmmmmmd
lmmammammd
.lmmmmmmd.
.lmmmmmmd.
..lmmmmd..
...dmmd...
....md....
....md....
..lmmmmd..
..dddddd..
""", """
..a.w..a.w..
.w.a.aw.a...
.llllllllll.
lmmmmmmmmmmd
lmamwmmwmamd
.lmmmmmmmmd.
..lmmaammd..
...dmmmmd...
....lmmd....
...almmda...
..lmmmmmmd..
..dddddddd..
"""]),
 10: (2, ["""
....s....
...lml...
..lmmmd..
.lmmmmmd.
.lmmmmmd.
.lmd.dmd.
..dmdmd..
...ddd...
""", """
..ss...ss...
.sttsasstt..
..ss.a.ss...
...lmmmd....
..lmmmmmd...
.lmmmmmmmd..
.lmmmmmmmd..
.lmmd.dmmd..
..dmmdmmd...
...ddddd....
""", """
.ssssssssss.
.st.laal.ts.
.s.lmmmmd.s.
...lmammd...
..lmmaammd..
..lmammamd..
.lmmmmmmmmd.
lmmaammaammd
dddddddddddd
....ssts....
.....tt.....
"""]),
 11: (2, ["""
.ll...ll.
lmml.lmmd
.lmmammd.
..laaad..
.lmmdmmd.
lmmd.lmmd
lmd...lmd
dd.....dd
""", """
......s.......
.ll..sss..ll..
lmml.sss.lmmd.
.lmmlstslmmd..
..lmmaaammd...
..lmmaaammd...
.lmmd.t.dmmd..
lmmd.....dmmd.
lmd.......lmd.
dd.........dd.
""", """
......s.......
.....sss......
.sssslllssss..
..slmmmmmdt...
..slmamamdt...
.sslmmammdts..
..slmamamdt...
..stmmmmmdt...
.sss.ttt.sss..
...mmd.mmd....
..lmd...lmd...
..dd.....dd...
"""]),
 12: (1, ["""
ss.....ll.
stlllllmmd
sammmmmmma
stdddddmmd
ss.....dd.
""", """
.....lll......
....lmamd.....
ssss.ddd..ll..
stttllllllmmd.
sattmmmmmmmma.
sattmmmmmmmma.
stttddddddmmd.
ssss......dd..
..tt...tt.....
""", """
..........w.a.
ssss.lll.llw.a
stttlmamlmmdw.
sattmmmmmmmmaw
sattmmwwmmmmaa
sattmmmmmmmmaw
stttdmamdmmdw.
ssss.ddd.ddw.a
.tt...tt..w.a.
"""]),
 13: (1, ["""
llllllll..
lmmmmmmmss
dddmmddd..
..lmd.s...
..lmdss...
..lmd.....
..ddd.....
""", """
....ssss......
llllsaasllll..
lmmmmmmmmmmmss
ddddmmmmdddd..
llllmmmmllll..
lmmmmmmmmmmmss
ddddmmmmdddd..
...lmmd.s.....
...lmmdss.....
...lmmd.......
...dddd.......
""", """
...ssssss.....
..sttaatts....
llllllllllllss
lmmmmmmmmmmmtt
lmamamamammmss
lmmmmmmmmmmmtt
ddddddddddddss
..lmmd..st....
..lmmd.sts....
..lmmd..t.....
..dddd........
"""]),
 14: (1, ["""
...ss...
..stts..
.llllll.
lmmmmmmd
lmlmmmmd
aaaaaaaa
lmlmmmmd
lmmmmmmd
.dddddd.
""", """
.....sss......
.s..sttts..s..
.s.llllllll.s.
.slmmmmmmmmds.
..lmlmwwmmmd..
..aaawaawaaa..
..lmlmwwmmmd..
.slmlmmmmmmds.
.saaaaaaaaaas.
.s.lmmmmmmd.s.
....dddddd....
""", """
..w..sss...w..
....sttts.....
..llllllllll..
.lmmmmwmmmmmd.
.lmlmwawmmmmd.
.aaawaaawaaaa.
.lmlmwawmwmmd.
.lmlmmwmwawmd.
.aaaaaaawaaaa.
.lmmmmmmmwmmd.
..dddddddddd..
.w..........w.
"""]),
 15: (1, ["""
...lll...
..lmmmd..
.lm.s.md.
.lmsssmd.
.lm.s.md.
..dmmmd..
...ddd...
""", """
..ll......ll..
.lmmllllllmmd.
lmsmmmmmmmmamd
lmsmmmmmmmmamd
.dmmddddddmmd.
..dd.lmd..dd..
.....lmd......
....lmmmd.....
....ddddd.....
""", """
......s.......
....llsll.....
..llmmsmmll...
.lmm..s..mmd..
.lm..aaa..md..
sssssawassssss
.lm..aaa..md..
.lmm..s..mmd..
..ddmmsmmdd...
....ddsdd.....
......s.......
"""]),
 16: (1, ["""
...l...l...
..lml.lmd..
.lmmmlmmmd.
lmmmmmmmmmd
ddlmmmmmddd
..lmmmmmd..
..lmmmmmd..
..lmmmmmd..
..ddddddd..
""", """
...ll....ll...
..lmml..lmmd..
.lmmmmaammmmd.
.lmssmssmssmd.
.lmssmssmssmd.
.lmmmmssmmmmd.
.lmssmssmssmd.
.lmssmssmssmd.
..lmmmssmmmd..
..dddddddddd..
""", """
..ss.l..l.ss..
.sstlmaamltss.
.lmmmmssmmmmd.
lmmmmassammmmd
smmlmmssmmdmms
ssmlmassamdmss
.ssmmmssmmmss.
...lmmssmmd...
..lmmmssmmmd..
.lmmmmssmmmmd.
.dddddd.ddddd.
"""]),
 17: (1, ["""
.ll.....ll.
lmsd...lmsd
lmsd...lmsd
lmmd...lmmd
.lmaaaaamd.
..a.....a..
..a.....a..
""", """
..ll......ll..
.lmml....lmml.
.lmsd....lmsd.
.lmsd....lmsd.
.lmmd....lmmd.
..lmaaaaaamd..
.aaa......aaa.
lmmd......lmmd
lmsd......lmsd
lmmd......lmmd
.dd........dd.
""", """
.ll...ww...ll.
lmml.w....lmml
lmsd.w..w.lmsd
lmsd..ww..lmsd
lmmd......lmmd
.lmaaaaaaaamd.
.aaammmmmmaaa.
lmmdaawwaalmmd
lmsd.aaaa.lmsd
lmmd......lmmd
.dd........dd.
"""]),
 18: (1, ["""
..llllll..
.lmmmmmmd.
lmmmssmmmd
lmmssssmmd
lmmmssmmmd
lmmmmmmmmd
.dddddddd.
""", """
...........ll.
..........lmd.
.........lmd..
......l.lmd...
.....lslmd....
....lsssd.....
...lsssd.l....
..lsssd.......
.alssd........
.aad..........
a.............
""", """
..lll...lll...
.lsssl.lsssd..
lsssssmsssssd.
lssssmwmssssd.
lsssmwwwmsssd.
lssssmwmssssd.
.lssssmssssd..
..lsssssssd...
...lsssssd....
....lsssd.....
.....lsd......
......d.......
"""]),
 19: (1, ["""
llllllllllll
mmmmlsstmmmm
mmmmls.tmmmm
mmmmlsstmmmm
dddddddddddd
""", """
..........ss..
.........s..s.
llllllllllsll.
mmmmlsssstsmmm
mammls..stmsam
mmmmlsssstmmmm
dddddddddddddd
.lmmd....lmmd.
.lmmd....lmmd.
.lmad....lmad.
.dddd....dddd.
""", """
....ssssss....
...slllllts...
llslssasstsll.
mmslsaaastsmmm
mmslaawaatsmmm
mmslsaaastsmmm
ddstssasstsddd
...sttttts....
....ssssss....
"""]),
 20: (0, ["""
....ss....
...s..s...
...sssss..
...lwwwd..
..lwwwwd..
..lwwwwd..
.lwwwwd...
.lwwwwd...
.lwawad...
..ddd.....
""", """
.....aa.....
....a..a....
....sssss...
...lsssst...
..lsssssst..
..lsswssst..
.lssssssst..
.lsswssst...
.lsssssst...
.lsasast....
..ttttt.....
""", """
....wwww......
..wwwwwwl.....
.wwww...ss....
wwww...ssss...
www...lssst...
www..lsssst...
wwww.lswsst...
.wwwlssssst...
..wwlswsstw...
....lsasat....
.....ttt......
"""]),
 21: (1, ["""
lmmmmmmmd
ddddmdddd
....m....
...sss...
..sttts..
..sttts..
...sss...
""", """
.....lll......
..l.lmmmd.l...
.lmlmmmmmdmd..
..lmmd.dmmd...
.lmmd.a.dmmd..
.lmm.awa.mmd..
.lmmd.a.dmmd..
..lmmd.dmmd...
.lmdmmmmmdmd..
..d.dmmmd.dss.
....sssss.sas.
....sttts.sss.
""", """
..l..lll..l...
.lmllmmmdlmd..
..lmmmmmmmd...
.lmmd.a.dmmd..
lmmd.awa.dmmd.
lmm.awwwa.mmd.
lmmd.awa.dmmd.
.lmmd.a.dmmd..
..lmmmmmmmd...
.lmddmmmddmd..
ssssssssssssss
sttttttttttttt
"""]),
 22: (1, ["""
.ssssssssss.
sllllsslllls
slmwmsslmmms
slwmmsslmwms
sdddd..dddds
.sss....sss.
""", """
.ssssssssssaa.
slllllttlllaas
slmmmdtslmmaas
slmwmdtslmwmda
slmmmdtslmmmdt
sdddddtsdddddt
.ssss.aa.ssss.
..t........t..
""", """
......aa......
.ssssssssssss.
sllllllllllllt
slmmmmmmmmmmdt
slmmwwaawwmmdt
slmwwaaaawwmdt
slmmwwaawwmmdt
sddddddddddddt
.ssss.aa.ssss.
..t...aa...t..
"""]),
 23: (2, ["""
.ll...ll.
lmmd.lmmd
lmmd.lmmd
.dmmmmmd.
...lmd...
...lmd...
...lmd...
...ddd...
""", """
.ll.....ll....
lmmd...lmmd...
lm.md.lm.md...
.dmmmmmmmd....
....lmd..m....
..m.lmd.mmm...
.mmmmmmmmsmm..
..msmd..mmm...
.mmm.....m....
..m...........
""", """
..a..mm..a....
..m..mm..m....
.mmmlmmmmmm...
a.lmmmmmmd.a..
.lmmdssdmmd...
mmmmswasmmmm..
mmmmsawsmmmm..
.lmmdssdmmd...
a.lmmmmmmd.a..
.mmmdmmdmmm...
..m..mm..m....
..a..mm..a....
"""]),
}

def art_for(i, g):
    """line i, grade g -> ascii art"""
    base_g, others = VAR[i]
    if g == base_g: return ART[i][2]
    return others[g if g < base_g else g - 1]

# 신화 무기 4종 (index 100..103)
MYTH = [
 (GOLD, WHITE, """
......w.......
..a..waw..a...
....llllll....
l.llmmaammll.l
mlmm......mmdm
.lm..waw...md.
mdmm......mmdm
d.ddmmaammdd.d
....dddddd....
..a...w...a...
"""),
 (WHITE, PINK, """
...........wll
..........almd
.s.......almmd
.ss.....almmd.
.sss...almmd..
..sss.almmd...
...ssalmmd....
..a.samdd.....
...asass......
..tsa.sss.....
.tst...ss.....
tt.....s......
"""),
 (RED, GOLD, """
..a...ss...a..
....sstts.....
.a.llllllll.a.
..lmmmwwmmmd..
..lmmwsswmmd..
awlmwsaaswmdwa
..lmmwsswmmd..
..lmmmwwmmmd..
.a.dddddddd.a.
....a....a....
"""),
 (NAVY, RED, """
..........a.s.
.........a.st.
llllllll..st..
lmmmmmmmlst...
lmaamaammd..a.
lmmmmmmmmd.a..
ddddmmdddd....
..lmmd.s......
..lmmdss......
..lmmd........
..dddd........
"""),
]

def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

def icon(spec, grade, legend_only=False, art=None):
    (m, l, d), (s, s2, t), base_art = spec
    art = art or base_art
    gr = GRADES[grade if grade == 4 else 3 if legend_only else grade]
    pal = dict(m=m, l=l, d=d, s=s, t=t, a=gr['a'], w='#ffffff', k='#08070d')
    rows = [r for r in art.strip('\n').split('\n')]
    h, w = len(rows), max(len(r) for r in rows)
    assert h <= 14 and w <= 14, (h, w, art)
    ox, oy = (16 - w) // 2, (16 - h) // 2
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); px = im.load()
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': px[ox + x, oy + y] = hexc(pal[c])
    out = im.copy(); po = out.load()
    edge = hexc('#0b3a4a') if grade == 4 else hexc('#3a0d18') if gr['sp'] == 2 else hexc('#08070d')      # legendary: dark red rim
    for y in range(16):
        for x in range(16):
            if px[x, y][3] == 0 and any(0 <= x + dx < 16 and 0 <= y + dy < 16 and px[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                po[x, y] = edge
    for (sx, sy) in [(14, 1), (1, 13)][:gr['sp']]:                     # sparkles: unique 1, legendary 2
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= sx + dx < 16 and 0 <= sy + dy < 16: po[sx + dx, sy + dy] = hexc('#ffffff' if (dx, dy) == (0, 0) else gr['a'])
    return out

def sheet():
    icons = [icon(ART[i], g, art=art_for(i, g)) for i in range(24) for g in range(4)] + [icon(ART[24 + i], 3, True) for i in range(4)] + [icon(m, 4) for m in MYTH]
    im = Image.new('RGBA', (16 * len(icons), 16), (0, 0, 0, 0))
    for i, ic in enumerate(icons): im.paste(ic, (i * 16, 0))
    return im

if __name__ == '__main__':
    import sys
    s = sheet(); n = s.width // 16; cols = 20; rows = (n + cols - 1) // cols; k = 6
    prev = Image.new('RGBA', (cols * 18 * k, rows * 18 * k), (27, 28, 56, 255))
    for i in range(n):
        ic = s.crop((i * 16, 0, i * 16 + 16, 16)).resize((16 * k, 16 * k), Image.NEAREST)
        prev.alpha_composite(ic, ((i % cols) * 18 * k + k, (i // cols) * 18 * k + k))
    prev.save(sys.argv[1] if len(sys.argv) > 1 else 'gear.png'); print(n, 'icons')
