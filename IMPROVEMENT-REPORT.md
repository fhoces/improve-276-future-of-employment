# Improvement report: The future of employment

| | |
|---|---|
| Study | The future of employment: How susceptible are jobs to computerisation? |
| Authors | Carl Benedikt Frey and Michael A. Osborne, 2017 |
| Version used | Technological Forecasting and Social Change 114, pages 254 to 280, https://doi.org/10.1016/j.techfore.2016.08.019 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 5 of 6: under the 10 percent match rule the default settings, fixed before the run, match (42.5 against 47; notes of 29 and 30 December 2026 below); first filed at 5 by the ruling of 22 December 2026 (section 1). Marks: "our code", "the 70 hand labels taken as printed", "classifier settings chosen by us" |
| Date | 22 December 2026 |
| Done by | Fable 5.2 (plan, 20 November 2026) and Claude Opus 5.6 (code, checks, report), under the census project's improvement protocol. A second Claude Opus 5.6 agent checked it on 22 December 2026 |
| Cost | 7.46 dollars at API list prices: 4.15 for the code and its checks and 3.31 for the second check |

## Note of 29 December 2026: the level under the full match rule

On 29 December 2026 the project lead ruled that every improvement is scored by the full match rule of the census project: within
4 percent of the printed number in the same direction, and, when the printed number has one or two digits, it must also round to the
printed digits. The variant's 48.6 is within 4 percent of 47 but rounds to 49, so on its own it is now a miss, and the ruling of
22 December 2026 (section 1) no longer decides the level.

The level stays at 5 under another ruling of the project lead (25 December 2026): a form of the model found after a miss that gives the
printed main numbers raises the level from 4 to 5, with the mark "form chosen after the miss". Here that form is variant (a) with each
probability rounded to two decimals, as the article prints its own probabilities, and the cut-offs fixed before the run (strict). It
gives 47.43, 19.22 and 33.34 percent of employment at high, medium and low risk, against 47, 19 and 33 in print: each within 4 percent
and each rounding to the printed digits. This form was first computed by the agent that built the code, as a diagnostic (section 4),
and again by the census project on 29 December 2026 with the new script `improved/code/06_printed_precision.py`, which now runs at the
end of `run_all.sh` and writes `improved/out/shares_ard_two_decimals.csv`. With cut-offs that are not strict the same form gives 48.81,
which does not round to 47. The frozen default (42.5) and the variant as computed (48.6) stay on record as misses.

## 1. Summary
The authors describe their method but published no code and no data files. This work adds code for the whole chain: nine
public O*NET variables, a classifier trained on the 70 printed hand labels, and public employment for 2010. It gives 42.5
percent of US employment at high risk against 47 in print, so the calculation runs and the number does not match. A variant
named in advance, with one length scale per variable, comes very close to the 702 printed probabilities and gives 48.6.

The default settings use one length scale for all nine variables, the simplest reading of the article. The article leaves the
setting open: on page 264 it names only "the exponentiated quadratic (squared exponential)" covariance, and it gives no length
scale and no way of setting one. The variant uses one length scale per variable, which the text allows.

**Ruling.** The project lead ruled on 22 December 2026 that this study scores 5 of 6. The reason: the whole chain runs from
public data; the default settings miss (42.5 percent against 47); and a variant that the text of the article allows gives 48.6,
within 4 percent of 47. The score is a match under that variant. Because the variant was adopted after the default missed, the
score carries the mark "match under a variant found after the default missed", and with it "classifier settings chosen by us".
Section 4 gives the facts behind the other reading in full: what misses, and which choices were made after the miss.

## 2. What the authors published
The article prints all 702 probabilities and the 70 hand labels in Appendix A (pages 269 to 278). It has no code, no data
file and no data statement. It cites a Table A2 (page 267) that it does not hold.

Places searched:

- 19 November 2026: the publisher's page (refused the script), the Oxford Martin School pages of the article, the working
  paper and both authors, the first author's page at INET Oxford, the second author's publications page. No code or data.
- 20 November 2026: the publisher's page, opened by the project lead. The abstract view lists no supplementary files. The full
  text is behind access and was not seen.
- 22 December 2026, one search by script in each archive:

| Place | Result |
|---|---|
| GitHub | Five repositories name Frey and Osborne. None is by the authors, going by names and descriptions. None was opened or used |
| Zenodo | 172 hits for a broad search. The first 25 were read. None by the authors |
| OSF | No project with the title words |
| Harvard Dataverse | Not searched: the site answered with an error (504) |
| figshare | Not searched in effect: the 30 hits had nothing to do with the query |
| openICPSR | Not searched |

## 3. What was improved
All code is in `improved/`.

- `code/01_parse_appendix.py` reads Appendix A from the article's PDF: 702 occupations, 37 labels of 1 and 33 of 0.
- `code/02_features.py` builds the nine variables of Table 1 (page 264) from the O*NET database, release 17.0.
- `code/04_classifier.m` trains the Gaussian process classifier of section 4.2 on the 70 labels and predicts all 702
  probabilities. It uses the toolbox the article names (GPML).
- `code/03_shares.py` adds up the 2010 employment of the occupations above 0.7, between, and below 0.3.
- `code/05_compare.py` sets the new probabilities beside the printed ones.

**Which printed inputs are used, and where.**

| Printed input | Used in | Not used in |
|---|---|---|
| The 70 hand labels | Training the classifier | |
| The 702 probabilities | The first check of section 4 (last step alone), and comparisons | The default and the variant |
| The list of the 702 occupations | Both | |

## 4. How it was checked
One agent wrote the code and ran the first checks. A second agent ran everything again in a clean copy on 22 December 2026: all
output files came out identical. It read the method in the article and in the 2013 working paper, whose method section says the
same. It found no error in the calculation. It corrected statements of this report and added `test/second_check.py` and
`test/second_check.m`. The settings of the default and the first
match rule (the share rounds to 47) were written down before any share of employment was computed
(`log/frozen-before-main-number.txt`), and the 4 percent band was reported beside it. The project lead's ruling on the score is in
section 1.

**Whole chain: the default misses, the variant is within 4 percent.**

| Share of employment, percent | Printed (Fig. 3, page 267) | Default: one length scale for all variables | Variant: one length scale per variable |
|---|---|---|---|
| **High risk** | **47** | **42.5, misses** | **48.6, within 4 percent (45.1 to 48.9)** |
| Medium | 19 | 23.1 | 18.0 |
| Low | 33 | 34.4 | 33.4 |

- The default is called "main" in the file names. It misses by 4.5 points.
- The variant does not round to 47 either. It is within 4 percent of 47, and the ruling counts that as a match. It was adopted
  after the default missed, as the next part sets out.

**The last step alone, on the printed probabilities: matches.** It gives 47.1 percent.

- This supports the employment file and the use of the 702 occupations as the total. It cannot show that the probabilities
  are right, because they are the authors' own. It does not tell strict cut-offs from the other reading: both round to 47.
- The medium share comes out at 19.6 (printed 19) and the low share at 33.3 (printed 33). Four occupations sit at exactly 0.7
  and four at exactly 0.3. Counting 0.7 as high and 0.3 as medium gives 47, 19 and 33. So does cutting the decimals off. The
  article does not say which was done.
- Over all US employment the share would be 45.6. So the 47 percent fits a share of the 702 occupations, though
  the article calls it a share of "total US employment" (page 265).

**The three variants.** They were named before any result. Variant (a) is the one the ruling rests on. Variants (b) and (c) were
not adopted.

| | Default (main) | (a) One length scale per variable | (b) Variables standardised | (c) O*NET levels as given |
|---|---|---|---|---|
| High risk, percent | 42.5 | 48.6 | 44.3 | 42.0 |
| Rounds to 47 | no | no | no | no |
| Within 4 percent of 47 (45.1 to 48.9) | no | yes | no | no |
| Correlation with the 702 printed probabilities | 0.867 | **0.995** | 0.894 | 0.867 |
| Average distance to them | 0.137 | **0.021** | 0.120 | 0.138 |
| Occupations in another category | 193 | 24 | 177 | 193 |

**What variant (a) shows.**

- Of the 702 probabilities, 339 are within 0.01 of the printed ones and 623 within 0.05. The
  other settings tried come nowhere near that. So the authors most likely used one length scale per variable. This is an
  inference from the match, not something the article says.
- The text favors neither reading. It names the "exponentiated quadratic (squared exponential)" and gives no length scale and no
  way of setting one (page 264). The manual of the toolbox it names uses one length scale per variable in its worked example
  of classification. The toolbox offers both forms and has no default.
- In (a) only three of the nine variables count: cramped work space, originality, and assisting and caring for others. The other
  six get length scales in the thousands, on a scale of 0 to 100. A classifier with the three alone gives the same
  probabilities to within 0.001.
- It does not round to 47. One occupation makes most of the difference: maids and housekeeping cleaners has 0.69 in print and
  0.702 here. It crosses the 0.7 line and moves 1.0 of the 1.5 points.
- The share in (a) hangs on that line. With each probability rounded to two decimals before the cut, (a) gives 47.4, 19.2 and
  33.3, which round to the three printed shares. This was computed after the result was known. It is a diagnostic, not a result.
- Three occupations differ by more than 0.2. The largest is court, municipal and license clerks: 0.46 in print, 0.93 here. The
  reason was not found.
- Taking (a) is a choice made after the miss. The project lead ruled that it counts: the text allows it, and it meets the rule of
  4 percent. It misses the first rule, "rounds to 47".

**Where the default loses its 4.6 points.** Set against the printed probabilities, it adds 6.8 points of employment to the
high category and takes 11.4 away. The largest single move is retail salespersons, 0.92 in print and 0.57 here (3.1 points).

**Inputs against the article's own numbers.**

| Check | Printed | This work |
|---|---|---|
| Employment, all occupations (138.44 + 4.628, page 263) | 143.068 million | 143.068: agrees |
| Employment of the 702 occupations (page 263) | 138.44 million | 138.41: misses by 0.03 |
| Employment left out (page 263) | 4.628 million | 4.657: misses by 0.03 |
| Occupations with O*NET data (page 262) | 903 | 903: agrees |
| Occupations kept (page 263) | 702 | The same 702. O*NET also has data for transportation security screeners, which the article leaves out, and for biologists, which have no employment row of their own |
| Table 3, average of nine variables in three categories (page 267) | 27 averages | All within about 1 point |

- The 0.03 million is the size of one residual title, "material moving workers, all other" (29.8 thousand). With it the
  first total is 138.441 and the second 4.627. Without hunters and trappers as well (0.6 thousand) they are 138.441 and 4.628, the
  printed digits. This is a guess at the reason. It changes no share by more than 0.02 points.

**Table 2 (page 265), 100 random halves of the 70 labelled occupations.**

| Classifier | AUC, printed | AUC, this work | Log-likelihood, printed | This work, per half | This work, sum of 100 halves |
|---|---|---|---|---|---|
| Exponentiated quadratic (main) | 0.894 | 0.885 | -163.3 | -17.2 | -1,724 |
| Rational quadratic | 0.893 | 0.883 | -163.7 | -17.3 | -1,730 |
| Linear | 0.827 | 0.714 | -205.0 | -24.4 | -2,437 |

- The order of the models is the printed one. No value is equal. The first two AUCs are 0.01 below the printed ones.
- The article does not say how the log-likelihood is added up. Neither way of adding gives the printed size.
- The halves are drawn at random. On another draw the AUC is 0.886 with one length scale and 0.888 with one per variable, each with
  a standard error of about 0.005. So Table 2 cannot tell which of the two the authors used. The linear model was added after a
  mistake in its name stopped it in the first run. It has no constant, as in the article's formula (page 264).

**The printed table as read.** Appendix A was read twice from the article's PDF by two different scripts, and once from the text of
the 2013 working paper. All 702 ranks, probabilities, codes and labels agree. A sample of 24 rows read by eye on pages 270 and 274
agrees too.

**A second computation that shares no code with the first: agrees.** It uses its own version of the approximation method and
another file of the same agency for employment. For variant (a) it takes the length scales the first one found. The shares are 47.12 on the printed probabilities, 42.48 for the main
number and 48.63 for variant (a), as in the first. The probabilities differ by at most 0.003. The same agent wrote both.

**A run in a clean copy: passed.** Every probability and every share is identical. The Table 2 file was made in that run only, with the
linear model corrected. The first try of the clean copy stopped for a wrong path to Octave, and the run script now says when a
step made no file.
The diagnostics of the second check (`test/second_check.m` and `.py`) are not repeatable to the last digit: two runs in clean copies
gave probabilities that differ by up to 0.0003 (the largest difference between the three-variable and the nine-variable classifier came out
at 0.0002 and at 0.0004). Every statement of this report about them holds in each run. The files in `out/` are from the first run.

## 5. What it does not do
- It does not reproduce the 47 percent with the default settings, and it does not show that the 47 percent is wrong. The match of the variant
  is within 4 percent, not to the printed digits.
- It does not test the 70 hand labels. They are the authors' judgement and are taken as printed.
- It does not make the results on wages and education (Fig. 4).
- "High risk" is the authors' term for a probability above 0.7. It is not a forecast of jobs lost.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **Length scales.** The default uses one length scale for all nine variables, the simplest reading of "exponentiated
  quadratic" (page 264). Variant (a) uses one per variable. Page 264 is where the article leaves the setting open: it names the
  covariance and gives no length scale and no way of setting one. Nothing in the article contradicts either.
- **How the settings of the classifier are found.** They maximise the marginal likelihood, the usual practice with this toolbox.
  Eight starting values lead to the same answer for the main number.
- **O*NET release.** The article says "the 2010 version of O*NET" with 903 occupations (page 262). The releases of 2010 and
  early 2011 hold data for 854 and 843. Release 17.0, of July 2012, holds exactly 903 and uses the 2010 list of occupations.
- **Levels that O*NET marks "Not Relevant"** count as 0. This was chosen after a look at the article's Table 3, before any share
  was computed. With the levels as given, the average for fine arts in the medium category is 5.9. With 0 it is 3.5, as printed.
  Table 3 sorts occupations by the printed probabilities, so this check uses them. The other choice gives 42.0 for the main
  number (variant c), and 49.9 for variant (a).
- **From O*NET occupations to employment.** The Bureau of Labor Statistics' own table for these projections is used, with simple
  averages (page 263).
- **Hunters and trappers** has no employment figure in the file. Its group less the group's other member gives 0.6 thousand.
- **Denominator and cut-offs.** The 702 occupations, and strict cut-offs. The printed shares add up to 99, which the total of all
  jobs could not give.
- **Match rule.** First written down: the share rounds to 47. The 4 percent band (45.1 to 48.9) was reported beside it. The project
  lead ruled that a share within 4 percent counts as a match, under the variant (section 1).

## 7. How to get the data
All inputs are public. Addresses and checksums are in `inputs/SOURCES.tsv`. This repository holds no input file and no copy of the
article. It also leaves out two outputs that repeat the authors' printed table row by row, `out/appendix_a.csv` and
`out/main_side_by_side.csv`. The run makes both, from the article's PDF. If an input is missing, `run_all.sh` says which one and where
to get it.

- Employment by occupation, 2010: Bureau of Labor Statistics, Employment Projections 2010-20,
  https://www.bls.gov/emp/projections-archive/2010-20.zip. The site refuses scripts: download it in a browser.
- O*NET 17.0: https://www.onetcenter.org/dl_files/db_17_0.zip.
- The GPML toolbox, version 3.2: http://gaussianprocess.org/gpml/code/matlab/release/oldcode.html.
- The article's PDF, for Appendix A: from the publisher or the second author's page.

## 8. How to run it
Python 3 with openpyxl, xlrd and PyMuPDF, and also numpy, scipy and pandas for the second computation. GNU Octave. Versions used:
`log/versions.txt`. It takes about ten minutes, most of it for Table 2.

From the folder `improved/`, with the toolbox unpacked (set `PYTHON` and `OCTAVE` to name other programs, see the top of the script):

```
sh run_all.sh <article.pdf> <2010-20.zip> <db_17_0.zip> <GPML folder>
```

The added diagnostics, about ten minutes more, come after it: `test/second_check.m`, then `test/second_check.py`. The command is at
the top of each. Their results are in `out/second_check.txt`.

## 9. Files
- The authors published no files, so there are no original materials to point to but the article.
- improved/ (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts and `targets.tsv`, the numbers printed in the article
  with the match rule; `test/`, the second computation and the diagnostics of the second check; `out/`, the choices, the probabilities
  of each specification, the nine variables per occupation, the shares and the comparisons (without the two files named in section 7);
  `inputs/SOURCES.tsv`, the files to download; `log/`, the versions and the time the choices were fixed.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.

## Note of 30 December 2026: the mark "form chosen after the miss" dropped

On 30 December 2026 the project lead dropped the mark "form chosen after the miss" for this study. Under the census project's match rule in force since 29 December 2026 (within 10 percent of the printed number, same direction; rules stated earlier in this file are those of their date) the form fixed before the run matches on its own: the default settings give 42.5 percent against the printed 47, 9.6 percent below. The level rests on that form. The variant with one length scale for each variable and probabilities rounded as printed (47.4), found after the earlier miss, stays on record as a diagnostic. The level, 5 of 6, does not change.
