"""Second check (22 December 2026), by another agent than the one who wrote code/. Run after run_all.sh and second_check.m.

usage: second_check.py <article.pdf> <bls 2010-20.zip> <folder improved/>
1. Appendix A read a second time, by the position of the words on the page. 2. The totals of footnote 20.
3. Diagnostics of variant (a), made AFTER the main number was known. None of them is a result of this work."""
import sys, os, re, csv, importlib
import fitz
pdf, bls, R = sys.argv[1:4]
sys.path.insert(0, os.path.join(R, "code"))
from common import appendix
S = importlib.import_module("03_shares")
out = os.path.join(R, "out")
A = appendix(os.path.join(out, "appendix_a.csv"))

got, doc = {}, fitz.open(pdf)
for n in range(len(doc)):
    W = doc[n].get_text("words")
    for s in (w for w in W if re.fullmatch(r"\d\d-\d{4}", w[4])):
        got[s[4]] = [w[4] for w in sorted((w for w in W if abs(w[1] - s[1]) < 2.5 and w[0] < s[0]), key=lambda w: w[0])] + [str(n + 1)]
bad = [c for c, r in A.items() if got.get(c) != [r["rank"] + ".", r["probability"]] + [r["label"]] * bool(r["label"]) + [r["page"]]]
print(f"Appendix A, second reading: {len(got)} rows, {len(bad)} differences from out/appendix_a.csv")
assert len(got) == 702 and not bad

total, emp, detailed, title = S.employment(bls, A)
s, x, h = sum(emp.values()), detailed["53-7199"], emp["45-3021"]
print(f"footnote 20, printed 138.44 and 4.628: as built {s/1000:.4f} and {(total-s)/1000:.4f}; with 53-7199 ({x}) {(s+x)/1000:.4f} and {(total-s-x)/1000:.4f}; "
      f"with it and without hunters and trappers ({h}) {(s+x-h)/1000:.4f} and {(total-s-x+h)/1000:.4f}")

read = lambda f, k: {r["soc"]: float(r[k]) for r in csv.DictReader(open(os.path.join(out, f), encoding="utf-8"))}
a = read("probabilities_ard.csv", "probability")
P = {"main": read("probabilities_main.csv", "probability"), "(a) one length scale per variable": a,
     "(a) with O*NET levels as given": read("second_check_probabilities.csv", "levels_as_given"),
     "(a) with three variables only": read("second_check_probabilities.csv", "three_variables")}
print("shares high, medium, low | the same after rounding each probability to two decimals, as most are printed")
for n, p in P.items():
    f = lambda p: " ".join(f"{v:.2f}" for v in S.shares(p, emp, s))
    print(f"{n:36s} {f(p)} | {f({c: round(v, 2) for c, v in p.items()})}")
b = P["(a) with three variables only"]
print(f"three variables (cramped work space, originality, assisting and caring) against all nine: largest difference {max(abs(a[c]-b[c]) for c in A):.4f}")
ell = [float(v) for v in open(os.path.join(out, "hyperparameters_ard.txt"))][:9]
print("length scales of (a), in points of the 0 to 100 scale, order of Table 1:", " ".join(f"{2.718281828459045**v:.0f}" for v in ell))
q = {c: float(A[c]["probability"]) for c in A}; m = P["main"]
g = {c: 100 * emp[c] / s * ((m[c] > .7) - (q[c] > .7)) for c in A}
print(f"main number less the printed probabilities: {sum(g.values()):.2f} points = +{sum(v for v in g.values() if v>0):.2f} {sum(v for v in g.values() if v<0):.2f}; largest:",
      "; ".join(f"{A[c]['title']} {m[c]:.2f} against {q[c]:g} ({g[c]:+.1f})" for c in sorted(g, key=lambda c: -abs(g[c]))[:5]))
