"""Repair loop: route -> connectivity check -> DRC; every DRC marker that touches a pin-access stack bans that stack position (ban.json) and the router is run again.
usage: python3 -I iterate.py [rounds]"""
import subprocess, json, re, sys, os, collections
H = os.path.dirname(os.path.abspath(__file__)) + '/'
def sh(c): return subprocess.run(c, shell=True, cwd=H, capture_output=True, text=True).stdout
ban = json.load(open(H + 'ban.json')) if os.path.exists(H + 'ban.json') else []
for rd in range(int(sys.argv[1]) if len(sys.argv) > 1 else 4):
    sh('python3 -I route_top.py > route.log 2>&1'); cc = sh('python3 -I check_conn.py | tail -1'); out = sh('bash rundrc.sh top_routed')
    print('round', rd, cc.strip(), '|', ' '.join(l.split(' ', 2)[1] + ':' + str(l.split(' ')[2]) for l in out.strip().split('\n')), flush=True)
    stk = json.load(open(H + 'stacks.json')); new = 0; unmapped = collections.Counter()
    for f in ('feol', 'beol'):
        t = open(H + f'drc/top_routed_{f}.xml').read()
        for it in re.findall(r'<item>(.*?)</item>', t, re.S):
            c = re.search(r"<category>'?([^<']*)'?</category>", it).group(1); v = re.search(r'<value>(.*?)</value>', it, re.S).group(1)
            pts = [(float(a) * 1000, float(b) * 1000) for a, b in re.findall(r'\(([-\d.]+),([-\d.]+)', v)]
            x0, x1, y0, y1 = min(p[0] for p in pts) - 40, max(p[0] for p in pts) + 40, min(p[1] for p in pts) - 40, max(p[1] for p in pts) + 40
            hit = [s for s in stk if s['box'][0] < x1 and s['box'][2] > x0 and s['box'][1] < y1 and s['box'][3] > y0]
            if not hit: unmapped[c] += 1
            for s in hit:
                if list(s['p']) not in ban: ban.append(list(s['p'])); new += 1
    json.dump(ban, open(H + 'ban.json', 'w')); print('   banned +', new, 'total', len(ban), 'markers without a stack:', dict(unmapped), flush=True)
    if new == 0: break
