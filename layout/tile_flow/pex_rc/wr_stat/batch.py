import sys, os, json
sys.argv = ['x']; import tb_top_sndr as tb
kind, k = os.environ['KIND'], int(os.environ['BIN'])
r, bits = tb.run(kind, 'tt', 27, 3.3, 4096, fin_bin=k)
r['fin_bin'] = k
json.dump(r, open(f'results/wr_{kind}_bin{k}.json', 'w')); open(f'results/bits_{kind}_bin{k}.txt','w').write(''.join('1' if b else '0' for b in bits))
print(json.dumps(r))
