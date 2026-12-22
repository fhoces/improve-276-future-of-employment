# The future of employment (Frey and Osborne, 2017): code written from the article

The full account is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md). Read it first. Where to get the inputs is in
[../README.md](../README.md).

The authors published no code and no data files. This folder rebuilds, from public files, the share of US employment in occupations at
high risk of computerisation.

- `code/01_parse_appendix.py`: Appendix A of the article (702 probabilities, 70 hand labels) as a table, read from the article's PDF.
- `code/02_features.py`: the nine O*NET variables for the 702 occupations, and the comparison with the article's Table 3.
- `code/03_shares.py`: the share of 2010 employment in the high, medium and low categories.
- `code/04_classifier.m`: the Gaussian process classifier trained on the 70 labels (Octave and the GPML toolbox).
- `code/05_compare.py`: the probabilities of this work against the printed ones.
- `code/targets.tsv`: the numbers printed in the article that the results are set against, with the match rule.
- `test/second_route.py`: a second computation that shares no code with the first.
- `test/second_check.m`, then `test/second_check.py`: diagnostics of the second check, made after the main number was known.
- `run_all.sh`: the command, at its top. `inputs/SOURCES.tsv`: the files to download. `out/choices.tsv`: every choice the article
  does not settle. `log/`: the versions used and the time the choices were fixed.
