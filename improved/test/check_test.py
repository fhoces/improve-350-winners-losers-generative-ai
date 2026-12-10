"""MADE UP, FOR EXECUTION ONLY. Checks the mechanics of 03_panel.R on the made-up files; prints no estimate.
Usage: python3 check_test.py <test folder> <output folder>"""
import csv, sys, datetime as dt

T, O = sys.argv[1], sys.argv[2]
rd = lambda p: [r for r in csv.reader(l for l in open(p) if not l.startswith('#'))]
po = rd(T + '/MADE_UP_postings.csv'); pc = rd(T + '/MADE_UP_posting_cluster.csv'); mm = rd(T + '/MADE_UP_merge_map.csv')
o2f = {r[0]: r[1] for r in mm[1:]}; p2c = {r[0]: (r[1], r[2]) for r in pc[1:]}
pan = list(csv.DictReader(open(O + '/panel.csv')))
ok = []
ok.append(('panel has 15 x 104 lines', len(pan) == 15 * 104))
empty = sorted((r['final_cluster'], r['week']) for r in pan if r['n_posts'] == '0')
planted = [l for l in open(T + '/MADE_UP_planted.txt') if l.startswith('planted')][0].split()[1:]
planted = sorted(tuple(x.split(':')) for x in planted)
ok.append(('empty cells are exactly the planted ones', empty == planted))
ok.append(('log blank exactly on empty cells', all((r['log_posts'] == '') == (r['n_posts'] == '0') for r in pan)))
def wk(d):
    d = dt.date.fromisoformat(d); return (d - dt.timedelta(days=d.weekday())).isoformat()
for c, w in [('2', '2022-11-28'), ('7', '2023-03-06')]:
    sel = [r for r in po[1:] if p2c[r[0]][1] == '1' and o2f.get(p2c[r[0]][0]) == c and wk(r[1]) == w]
    row = [r for r in pan if r['final_cluster'] == c and r['week'] == w][0]
    ok.append((f'hand count, cluster {c} week {w}', len(sel) == int(row['n_posts']) > 0))
    ok.append((f'hand count of novice postings, cluster {c} week {w}', sum(r[4] == 'novice' for r in sel) == int(row['n_exp_novice'])))
ok.append(('After = 1 from Monday 2022-11-28', min(r['week'] for r in pan if r['after'] == '1') == '2022-11-28'
           and max(r['week'] for r in pan if r['after'] == '0') == '2022-11-21'))
ok.append(('excluded cluster absent', all(r['final_cluster'] != '16' for r in pan)))
t2 = list(csv.DictReader(open(O + '/table2.csv')))
want = {'(1)': 6, '(2)': 6, '(3)': 4, '(4)': 2, **{f'({i})': 6 for i in range(5, 12)}}
got = {m: sum(r['model'] == m for r in t2) for m in want}
ok.append(('table2.csv has every model and term', got == want))
ok.append(('table2.csv has no empty coefficient', all(r['coefficient'] not in ('', 'NA') for r in t2)))
eq2 = list(csv.DictReader(open(O + '/eq2_clusters.csv')))
ok.append(('eq2_clusters.csv has one line per treated cluster (9)', len(eq2) == 9))
for name, res in ok:
    print(('PASS ' if res else 'FAIL ') + name)
sys.exit(0 if all(r for _, r in ok) else 1)
