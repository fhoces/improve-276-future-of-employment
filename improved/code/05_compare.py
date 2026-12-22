"""Our probabilities against the 702 printed ones, and the shares they give.

usage: 05_compare.py <bls 2010-20.zip> <appendix_a.csv> <out folder>"""
import sys, csv
from importlib import import_module
from common import appendix
S = import_module("03_shares")
bls, app, out = sys.argv[1:4]
A = appendix(app); total, emp, *_ = S.employment(bls, A); den = sum(emp.values())
q = {c: float(A[c]["probability"]) for c in A}
cat = lambda x: "low" if x < .3 else "high" if x > .7 else "medium"


def rank(d):
    o = sorted(d, key=d.get); r = {}; i = 0
    while i < len(o):
        j = i
        while j < len(o) and d[o[j]] == d[o[i]]: j += 1
        for k in range(i, j): r[o[k]] = (i + j - 1) / 2
        i = j
    return r


def corr(a, b):
    ma, mb = (sum(x.values()) / len(x) for x in (a, b))
    f = lambda u, mu, v, mv: sum((u[c] - mu) * (v[c] - mv) for c in u)
    return f(a, ma, b, mb) / (f(a, ma, a, ma) * f(b, mb, b, mb)) ** .5


rows = []
for name in ("main", "ard", "standardised", "as_given"):
    p = {r["soc"]: float(r["probability"]) for r in csv.DictReader(open(f"{out}/probabilities_{name}.csv"))}
    x, y = S.shares(p, emp, den), S.shares(p, emp, total)
    d = {c: abs(p[c] - q[c]) for c in A}; w = max(d, key=d.get)
    moved = [c for c in A if cat(p[c]) != cat(q[c])]
    rows.append(dict(specification=name, high=f"{x[0]:.2f}", medium=f"{x[1]:.2f}", low=f"{x[2]:.2f}", high_over_all_employment=f"{y[0]:.2f}",
                     rounds_to_47="yes" if round(x[0]) == 47 else "no", within_4_percent="yes" if 45.12 <= x[0] <= 48.88 else "no",
                     rank_correlation=f"{corr(rank(p), rank(q)):.3f}", correlation=f"{corr(p, q):.3f}", mean_abs_difference=f"{sum(d.values())/702:.3f}",
                     largest_difference=f"{d[w]:.3f}", largest_at=f"{w} {A[w]['title']}: {p[w]:.3f} against {q[w]:g}",
                     occupations_in_another_category=len(moved), employment_in_another_category_percent=f"{100*sum(emp[c] for c in moved)/den:.1f}",
                     moved_into_high=len([c for c in moved if cat(p[c]) == "high"]), moved_out_of_high=len([c for c in moved if cat(q[c]) == "high"]),
                     low_high_swaps=len([c for c in moved if {cat(p[c]), cat(q[c])} == {"low", "high"}])))
    if name == "main":
        with open(f"{out}/main_side_by_side.csv", "w", newline="") as f:
            v = csv.writer(f, lineterminator="\n"); v.writerow(["soc", "title", "label", "printed", "this_work", "employment_2010_thousand", "category_printed", "category_this_work"])
            for c in A: v.writerow([c, A[c]["title"], A[c]["label"], A[c]["probability"], f"{p[c]:.4f}", emp[c], cat(q[c]), cat(p[c])])
with open(f"{out}/comparison.tsv", "w") as f:
    f.write("measure\t" + "\t".join(r["specification"] for r in rows) + "\n")
    for k in list(rows[0])[1:]: f.write(k + "\t" + "\t".join(str(r[k]) for r in rows) + "\n")
print(open(f"{out}/comparison.tsv").read())
