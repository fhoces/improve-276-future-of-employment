# Improvement of "The future of employment: How susceptible are jobs to computerisation?" (Frey and Osborne)

Technological Forecasting and Social Change 114 (2017), pages 254 to 280, https://doi.org/10.1016/j.techfore.2016.08.019.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors published no
code and no data files. The census project wrote code for the whole chain behind the article's headline number, the share of US
employment at high risk of computerisation (47 percent in print): nine public O*NET variables, a Gaussian process classifier trained on
the 70 printed hand labels, and public employment for 2010. The default settings give 42.5 percent and miss. A variant with one length
scale per variable, which the article's text allows, gives 48.6, within 4 percent of 47 but not at the printed digits. The study
scores 5 of 6 on the census scale: on 29 December 2026 the full match rule replaced the ruling of 22 December 2026, and the level rests
on the project lead's ruling on forms found after a miss. The same variant with each probability rounded to two decimals, as the article
prints them, gives 47.4, 19.2 and 33.3 percent at high, medium and low risk (printed 47, 19 and 33); see the note of 29 December 2026
in the report. Everything is in
`improved/`. It holds none of the authors' materials, no copy of the article and no input data. It also leaves out the two outputs
that repeat the article's Appendix A row by row.

## Where to get the original materials

- **The article**: https://doi.org/10.1016/j.techfore.2016.08.019 (publisher), or the PDF linked from the second author's page,
  https://www.robots.ox.ac.uk/~mosb/publications_code/. The scripts read Appendix A (the 702 probabilities and the 70 hand labels,
  pages 269 to 278) from this PDF.
- **The authors' files**: none. The authors published no code, no data files and no data statement. Section 2 of the report lists the
  places searched.
- **Employment by occupation, 2010** (public): Bureau of Labor Statistics, Employment Projections 2010-20,
  https://www.bls.gov/emp/projections-archive/2010-20.zip. The site refuses scripts: download it in a browser.
- **O*NET 17.0** (public, CC BY 4.0): https://www.onetcenter.org/dl_files/db_17_0.zip.
- **GPML toolbox 3.2** (public, FreeBSD licence): http://gaussianprocess.org/gpml/code/matlab/release/oldcode.html, file
  `gpml-matlab-v3.2-2013-01-15.zip`, unpacked.

Addresses, sizes and checksums are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with openpyxl, xlrd and PyMuPDF (and numpy, scipy and pandas for the second computation), and GNU Octave. From `improved/`,
with the four files above:

    sh run_all.sh <article.pdf> <2010-20.zip> <db_17_0.zip> <GPML folder>

It takes about ten minutes, most of it for the article's Table 2. The script stops with one line naming any file that is missing.
The diagnostics of the second check come after it (about ten minutes more): `test/second_check.m`, then `test/second_check.py`. The
command is at the top of each.

**30 December 2026.** The mark "form chosen after the miss" was dropped: under the census project's match rule since 29 December 2026 (within 10 percent of the printed number, same direction) the form fixed before the run matches on its own, and the level, 5 of 6, rests on it. The form found afterwards stays on record as a diagnostic. See the note of 30 December 2026 in the report.
