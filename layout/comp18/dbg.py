"""maps DRC boxes (build/drc_boxes.txt) onto tagged rects (build/rects.json)"""
import json, sys, re, collections
R = json.load(open('build/rects.json')); rule = None; out = collections.defaultdict(collections.Counter)
for ln in open('build/drc_boxes.txt'):
    if ln.startswith('RULE'): rule = ln[6:60].strip(); continue
    if not ln.startswith('BOX'): continue
    a, b, c, d = map(int, ln.split()[1:5]); tg = set()
    for l, x1, y1, x2, y2, t in R:
        if x1 <= c and x2 >= a and y1 <= d and y2 >= b: tg.add(f'{l}:{t.split(":")[-1] if ":" in t else t}')
    out[rule][', '.join(sorted(tg))[:110]] += 1
for r, cn in out.items():
    print(r)
    for k, v in cn.most_common(8): print('   ', v, k)
