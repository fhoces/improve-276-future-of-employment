"""The form of answer 181 for variant (a): the probabilities of the variant with one length scale per variable, each rounded to two
decimals as the article prints its own probabilities (Appendix A), then the default shares of 03_shares.py (strict cut-offs, the 702
occupations as denominator). Added on 29 December 2026, after the miss of the frozen choices; it is not the frozen main number.

usage: 06_printed_precision.py <bls 2010-20.zip> <appendix_a.csv> <probabilities_ard.csv> <out.csv>"""
import sys, csv, importlib.util, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
spec = importlib.util.spec_from_file_location("shares03", os.path.join(here, "03_shares.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
from common import appendix

bls, app, probs, out = sys.argv[1:5]
A = appendix(app)
total, emp, detailed, title = m.employment(bls, A)
s = sum(emp.values())
p = {r["soc"]: float(r["probability"]) for r in csv.DictReader(open(probs, encoding="utf-8"))}
assert set(p) == set(A)
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["probabilities", "cut_offs", "high", "medium", "low"])
    for name, q in (("variant (a) as computed", p), ("variant (a) rounded to two decimals", {c: round(v, 2) for c, v in p.items()})):
        for st in (True, False):
            x = m.shares(q, emp, s, st)
            w.writerow([name, "strict" if st else "not strict"] + [f"{v:.4f}" for v in x])
            print(f"{name:38s} {'strict' if st else 'not strict':10s} high {x[0]:.2f}  medium {x[1]:.2f}  low {x[2]:.2f}")
