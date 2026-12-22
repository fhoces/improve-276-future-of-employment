"""The nine O*NET variables of Table 1 for the 702 occupations.

usage: 02_features.py <db_17_0.zip> <bls 2010-20.zip> <appendix_a.csv> <features.csv>
Levels (0 to 7) and the frequency of cramped work space (1 to 5) are put on 0 to 100, the scale of the article's Table 3.
A level that O*NET marks "Not Relevant" (its importance is rated at the bottom) counts as 0.
An occupation of the employment table that covers several O*NET codes gets the simple mean of them (article, page 263)."""
import sys, csv, statistics as st
from common import appendix, onet_table, bls_crosswalk

onet, bls, app, out = sys.argv[1:5]
KEEP_NOT_RELEVANT = "--keep-not-relevant" in sys.argv   # the level as given, for the comparison with Table 3 only
nr = 0
VARS = [  # name, file, element, scale, minimum, maximum
    ("finger_dexterity", "Abilities", "1.A.2.a.3", "LV", 0, 7),
    ("manual_dexterity", "Abilities", "1.A.2.a.2", "LV", 0, 7),
    ("cramped_work_space", "Work Context", "4.C.2.b.1.e", "CX", 1, 5),
    ("originality", "Abilities", "1.A.1.b.2", "LV", 0, 7),
    ("fine_arts", "Knowledge", "2.C.7.c", "LV", 0, 7),
    ("social_perceptiveness", "Skills", "2.B.1.a", "LV", 0, 7),
    ("negotiation", "Skills", "2.B.1.d", "LV", 0, 7),
    ("persuasion", "Skills", "2.B.1.c", "LV", 0, 7),
    ("assisting_and_caring", "Work Activities", "4.A.4.a.5", "LV", 0, 7)]
A, xw = appendix(app), bls_crosswalk(bls)
raw = {}
for name, f, el, sc, lo, hi in VARS:
    d = {}
    for r in onet_table(onet, f):
        if r["Element ID"] == el and r["Scale ID"] == sc:
            assert r["O*NET-SOC Code"] not in d
            v = 100 * (float(r["Data Value"]) - lo) / (hi - lo)
            if r["Not Relevant"] == "Y" and not KEEP_NOT_RELEVANT:
                v, nr = 0.0, nr + 1
            d[r["O*NET-SOC Code"]] = v
    raw[name] = d
codes = set.intersection(*(set(d) for d in raw.values()))
print("levels marked Not Relevant and set to 0:", nr)
print("O*NET codes with all nine variables:", len(codes), "| per variable:", sorted({len(d) for d in raw.values()}))
# hunters and trappers (45-3021.00) is not in the crosswalk: its first six digits are the code
members = {}
for c in codes:
    members.setdefault(xw.get(c, c[:7]), []).append(c)
print("not in the crosswalk:", sorted(c for c in codes if c not in xw))
print("of the 702, without data:", sorted(set(A) - set(members)), "| with data, not among the 702:", sorted(set(members) - set(A)))
print("of the 702, mean of several O*NET codes:", sum(len(members[c]) > 1 for c in A))
X = {c: {n: st.fmean(raw[n][m] for m in members[c]) for n, *_ in VARS} for c in A}
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["soc", "onet_codes"] + [v[0] for v in VARS])
    for c in A:
        w.writerow([c, len(members[c])] + [f"{X[c][v[0]]:.6f}" for v in VARS])

# check against the article's Table 3: mean and standard deviation by category of the PRINTED probability
T3 = dict(assisting_and_caring=("48 20", "41 17", "34 10"), persuasion=("48 7.1", "35 9.8", "32 7.8"),
          negotiation=("44 7.6", "33 9.3", "30 8.9"), social_perceptiveness=("51 7.9", "41 7.4", "37 5.5"),
          fine_arts=("12 20", "3.5 12", "1.3 5.5"), originality=("51 6.5", "35 12", "32 5.6"),
          manual_dexterity=("22 18", "34 15", "36 14"), finger_dexterity=("36 10", "39 10", "40 10"),
          cramped_work_space=("19 15", "37 26", "31 20"))
cat = lambda p: 0 if p < .3 else 2 if p > .7 else 1
G = [[c for c in A if cat(float(A[c]["probability"])) == k] for k in range(3)]
sig = lambda x: f"{x:.1f}" if abs(x) < 9.95 else f"{x:.0f}"
n = hit = 0
print("\nTable 3, printed | this file (mean sd: low, medium, high)")
for v in T3:
    ours = [(sig(st.fmean(X[c][v] for c in g)), sig(st.stdev(X[c][v] for c in g))) for g in G]
    pr = [tuple(x.split()) for x in T3[v]]
    for a, b in zip(pr, ours):
        n += 2; hit += sum(float(x) == float(y) or round(float(y)) == float(x) for x, y in zip(a, b))
    print(f"{v:22s}", " ".join("±".join(x) for x in pr), " | ", " ".join("±".join(x) for x in ours))
print("cells equal to the printed digits:", hit, "of", n)
