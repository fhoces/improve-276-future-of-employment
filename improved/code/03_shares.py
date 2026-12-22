"""Share of US employment in 2010 by category of the probability of computerisation: high (above 0.7), medium, low (below 0.3).

usage: 03_shares.py <probabilities.csv with columns soc, probability> <bls 2010-20.zip> <appendix_a.csv> <shares.csv>
Default: the denominator is the employment of the 702 occupations and the cut-offs are strict (exactly 0.7 or 0.3 is medium).
The other three combinations are printed beside it."""
import sys, csv
from common import appendix, bls_occupations


def shares(p, emp, denominator, strict=True):
    """p, emp: {soc: value}. Returns (high, medium, low) in percent of the denominator."""
    hi = [c for c in p if (p[c] > .7 if strict else p[c] >= .7)]
    lo = [c for c in p if (p[c] < .3 if strict else p[c] <= .3)]
    h, l = sum(emp[c] for c in hi), sum(emp[c] for c in lo)
    return tuple(100 * x / denominator for x in (h, sum(emp[c] for c in p) - h - l, l))


def employment(bls, A):
    """2010 employment of the 702 occupations, thousands. Hunters and trappers is not shown in Table 1.2:
    its group (45-3000) less the group's only other occupation (45-3011)."""
    total, detailed, every, title = bls_occupations(bls)
    emp = {c: detailed[c] for c in A}
    none = [c for c in emp if emp[c] is None]
    assert none == ["45-3021"], none
    emp["45-3021"] = round(every["45-3000"] - every["45-3011"], 1)
    return total, emp, detailed, title


if __name__ == "__main__":
    probs, bls, app, out = sys.argv[1:5]
    A = appendix(app)
    total, emp, detailed, title = employment(bls, A)
    p = {r["soc"]: float(r["probability"]) for r in csv.DictReader(open(probs, encoding="utf-8"))}
    assert set(p) == set(A)
    s = sum(emp.values())
    rest = [c for c in detailed if c not in A]
    print(f"total {total/1000:.4f} million | the 702 {s/1000:.4f} (printed 138.44) | not among the 702 {(total-s)/1000:.4f} (printed 4.628), {100*(total-s)/total:.1f} percent")
    print(f"detailed occupations not among the 702: {len(rest)}, of them 'all other' titles: {sum('all other' in title[c].lower() for c in rest)}")
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "denominator", "cut_offs", "high", "medium", "low", "high_million", "medium_million", "low_million"])
        for name, d, dn, st in (("default", s, "the 702 occupations", True), ("not strict", s, "the 702 occupations", False),
                                ("all employment", total, "all employment", True), ("all employment, not strict", total, "all employment", False)):
            x = shares(p, emp, d, st)
            w.writerow([name, dn, "strict" if st else "not strict"] + [f"{v:.4f}" for v in x] + [f"{v*d/1e5:.4f}" for v in x])
            print(f"{name:28s} high {x[0]:.2f}  medium {x[1]:.2f}  low {x[2]:.2f}")
