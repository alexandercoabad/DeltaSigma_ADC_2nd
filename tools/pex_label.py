"""adds a text label NET_<net> at every pin of pins.csv on the pin's metal (so that Magic names the extracted nodes after the design nets).
usage: python3 -I pex_label.py tile.gds pins.csv out.gds"""
import csv, sys, klayout.db as db
LAB = {'li1': (67, 5), 'met1': (68, 5), 'met2': (69, 5), 'met3': (70, 5), 'met4': (71, 5)}
l = db.Layout(); l.read(sys.argv[1]); t = l.cell('tt_um_alexandercoabad_dsm2_adc')
for r in csv.DictReader(open(sys.argv[2])):
    if r['inst'] == 'TOP': continue
    t.shapes(l.layer(*LAB[r['layer']])).insert(db.Text('NET_'+r['net'], db.Trans(int(round(float(r['x_um'])*1000)), int(round(float(r['y_um'])*1000)))))
l.write(sys.argv[3])
