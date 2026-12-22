"""Read Appendix A of the article (702 occupations: rank, probability, hand label, SOC code, title) into a table.

usage: 01_parse_appendix.py <article.pdf> <out/appendix_a.csv>
The table is read from the PDF by the position of the words on the page, not from a text copy.
The probabilities and the labels are taken as printed."""
import sys, re, csv, unicodedata
import fitz

pdf, out = sys.argv[1:3]
doc = fitz.open(pdf)
rows, cur, on = [], None, False
for pno in range(len(doc)):
    lines = [unicodedata.normalize("NFKC", l).strip() for l in doc[pno].get_text().split("\n")]
    if any(l.startswith("Appendix A") for l in lines):
        on = True
        lines = lines[[i for i, l in enumerate(lines) if l.startswith("Appendix A")][0]:]
    if not on:
        continue
    for l in lines:
        if l == "References":
            on = False
            break
        if re.fullmatch(r"\d{1,3}\.", l) and int(l[:-1]) == len(rows) + 1:
            cur = dict(rank=int(l[:-1]), probability=None, label="", soc=None, title="", page=pno + 1)
            rows.append(cur)
        elif cur is None or not l:
            continue
        elif cur["probability"] is None and re.fullmatch(r"[01]?\.\d+|0|1", l):
            cur["probability"] = l
        elif cur["probability"] is not None and cur["soc"] is None and l in ("0", "1"):
            cur["label"] = l
        elif cur["soc"] is None and re.fullmatch(r"\d\d-\d{4}", l):
            cur["soc"] = l
        elif cur["soc"] is not None:
            # page furniture between two rows
            if (re.fullmatch(r"\d{3}", l) or l.startswith("C. Frey, M. Osborne") or l in (
                    "Computerisable", "Rank", "Probability", "Label", "SOC code", "Occupation")
                    or l.startswith("(continued") or l.startswith("Appendix")):
                continue
            cur["title"] = (cur["title"] + " " + l).strip()
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, ["rank", "probability", "label", "soc", "title", "page"], lineterminator="\n")
    w.writeheader(); w.writerows(rows)

p = [float(r["probability"]) for r in rows]
print("rows", len(rows), "ranks 1..n", [r["rank"] for r in rows] == list(range(1, len(rows) + 1)))
print("distinct SOC codes", len({r["soc"] for r in rows}))
print("labels 1:", sum(r["label"] == "1" for r in rows), "labels 0:", sum(r["label"] == "0" for r in rows))
print("p>0.7:", sum(x > .7 for x in p), " p=0.7:", sum(x == .7 for x in p), " p=0.3:", sum(x == .3 for x in p),
      " p<0.3:", sum(x < .3 for x in p), " middle, ends included:", sum(.3 <= x <= .7 for x in p))
print("non-decreasing:", all(a <= b for a, b in zip(p, p[1:])))
print("longest titles:", sorted((r["title"] for r in rows), key=len)[-3:], "empty titles:", sum(not r["title"] for r in rows))
