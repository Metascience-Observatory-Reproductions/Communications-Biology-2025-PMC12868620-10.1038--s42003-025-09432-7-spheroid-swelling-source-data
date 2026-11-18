# Reproducing data in "Nanosecond pulsed electric fields induce cell-size-dependent selective permeabilization of urothelial cancer cells" with a random number generator

**Summary**

- All 45 value columns of the sheet "Figure S8a" in the paper's Supplementary Data (Excel file) are reproduced by 60-draw blocks of `np.random.seed(42); np.random.standard_normal(600)`. Each block is standardised (sample mean 0, SD 1) and rescaled to a chosen mean and SD. 2,573 of 2,573 compared cells equal the generated value at the printed precision; 8 more cells (15-digit columns) differ by at most 5.7e-14.
- The paper calls this file "the complete numerical source data for all graphical elements"; the sheet is labelled with Supplementary Figure S8a, which is described as percentage changes in the 2D projected area of spheroids and patient-derived organoids. The paper does not say the values were simulated.
- Replicate columns of one condition share one mean and one SD to 8 digits although they use different draws: 6 columns share (2.618923, 7.446868), and the 3-column groups AH to AJ, BE to BG and BI to BK each share a pair. Nineteen columns from different conditions and cell lines use the same 60 draws.
- The sheet's time courses are uncorrelated with the paper's own time courses in Figure 6a (median r = -0.01 over 15 groups), and 45 of 45 columns are not 0 at t = 0, whereas all 30 Mean/SE cells of Figure 6a are 0 at t = 0.

## Paper

Kielbik A, Hellwich E, Bahlinger V, Sowa P, Lambton D, Kühs M, Barcena ML, Vakhrusheva O, Proebsting H, Walz S, Schäffer TE, Fend F, Novickij V, Amend B, Tsaur I. "Nanosecond pulsed electric fields induce cell-size-dependent selective permeabilization of urothelial cancer cells". *Communications Biology* 9, article 153 (2025; published 30 December 2025). DOI: [10.1038/s42003-025-09432-7](https://doi.org/10.1038/s42003-025-09432-7). Europe PMC: [PMC12868620](https://europepmc.org/article/PMC/PMC12868620).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values are in `42003_2025_9432_MOESM4_ESM.xlsx` (the paper's "Supplementary Data"), sheet "Figure S8a": a time column (0 to 590 s in steps of 10 s) and three value columns for each of 15 combinations of Ca²⁺ concentration (0, 2, 5 mM) and cell type (patient-derived organoids BCO 154, BCO 270, BCO 319; RT4 and SV-HUC 1 spheroids). `s8a_published.csv` is a transcription of every cell (checked against the workbook).

What the paper says:

- Data availability: "The supporting numerical source data for this study are provided in the Supplementary Data."
- Description of the file (Description of Additional Supplementary Files): "This file provides the complete numerical source data for all graphical elements in the manuscript. Individual worksheets are labeled according to the corresponding figure or graph panel and contain the datasets used for their preparation."
- Results, "Disruption of plasma membrane causes more robust cell swelling and the loss of cell stiffness of urothelial cancer cells": "(for the comparison of the percentage increase in spheroid size 10 min after exposure, see supplementary Fig S8a)", and "the 2D projected area of PDOs in 0 mM Ca²⁺ increased from 14 to 21% whereas in RT4 spheroids the area expanded by 42%. In contrast, spheroids from normal urothelial SV-HUC-1 cells showed only 12% increase".
- Supplementary Figure S8 legend (Supplementary Information file): "percentage changes in the 2D projected area of spheroids and PDOs (mean ± SEM, n=9-11) 10 minutes after nsPEFs exposure in solutions containing 0 mM, 2 mM, or 5 mM Ca²⁺."

The words simulated, random, synthetic or placeholder do not occur in connection with these data.

## Finding

```python
import numpy as np
np.random.seed(42)
z = np.random.standard_normal(600).reshape(10, 60)    # ten blocks of 60 draws

def column(block, mean, sd):                           # one column of the sheet
    y = (z[block] - z[block].mean()) / z[block].std(ddof=1)
    return mean + sd * y                               # sample mean = mean, sample SD = sd
```

- Each column is one block of 60 draws, one draw per time point (sheet rows 3 to 62). 15 columns hold all 60 cells; 30 end at row 61.
- Blocks used: 0 (19 columns), 1 (13), 2 (8), 3, 6, 7, 8 and 9 (one column each). Blocks 4 and 5 are not used by any column.
- `mean` and `sd` are not predicted by the generator: they are two numbers per group of columns, found from the published values (see `BLOCKS` in `replay.py`). The match to the draws is what is tested: 60 values per column fixed by two parameters and the seed, matching to about 1e-8.
- In 10 columns (B, F, N, R, Y, AC, AL, AP, AV, AZ) the generated values start below sheet row 3 (rows 10 to 14); the cells above are not reproduced. R, Y and AZ repeat N, AC and BE shifted by one or eight rows; BM, BN and BO repeat J, K and L.
- All values are signed (39% are negative) and have no serial structure (mean lag-1 autocorrelation -0.04).
- The paper does not say the values were simulated.

Run `python replay.py`; it prints

```
45 columns, 2581 cells compared
8 cells in AH,AI,AJ differ by at most 5.7e-14 (float64 rounding at 15 digits), not counted
2573 of 2573 claimed cells reproduced at the printed precision
```

Printed precision: in 42 columns every cell has at most 10 characters (sign, digits, decimal point), and the last printed digit is the one that fits in 10; in AH, AI and AJ the cells carry 15 significant digits.

## Published vs generated values

Generated values are rounded to the digits printed. Source: `compare.csv`, which also lists the other 39 columns, the exact generated values and the differences.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">0 mM Ca, BCO 319, column 1</th><th colspan="2">0 mM Ca, BCO 319, column 2</th><th colspan="2">0 mM Ca, BCO 154, column 2</th><th colspan="2">2 mM Ca, RT4, column 2</th><th colspan="2">2 mM Ca, BCO 319, column 1</th><th colspan="2">5 mM Ca, RT4, column 1</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>3</td><td>7.95799278</td><td>7.95799278</td><td>-1.1345803</td><td>-1.1345803</td><td>4.434931803</td><td>4.434931803</td><td>2.03991172</td><td>2.03991172</td><td>33.6437678208592</td><td>33.6437678208592</td><td>44.7128608</td><td>44.7128608</td></tr>
<tr><td>4</td><td>2.75327015</td><td>2.75327015</td><td>1.18241624</td><td>1.18241624</td><td>-0.2949005</td><td>-0.2949005</td><td>-0.3197732</td><td>-0.3197732</td><td>19.9329297737454</td><td>19.9329297737454</td><td>21.6854128</td><td>21.6854128</td></tr>
<tr><td>5</td><td>9.19548327</td><td>9.19548327</td><td>-6.0853596</td><td>-6.0853596</td><td>5.55951094</td><td>5.55951094</td><td>2.60095751</td><td>2.60095751</td><td>36.9036978698078</td><td>36.9036978698078</td><td>50.187936</td><td>50.187936</td></tr>
<tr><td>61</td><td>6.60184422</td><td>6.60184422</td><td>11.6693932</td><td>11.6693932</td><td>3.20252122</td><td>3.20252122</td><td>1.42506947</td><td>1.42506947</td><td>30.0712559760885</td><td>30.0712559760885</td><td>38.7128023</td><td>38.7128023</td></tr>
<tr><td>62</td><td>11.8828227</td><td>11.8828227</td><td>8.58372639</td><td>8.58372639</td><td></td><td></td><td></td><td></td><td>43.9829752297666</td><td>43.9829752297666</td><td>62.0776316</td><td>62.0776316</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. Groups of columns share one mean and one SD, though each column uses a different block: J, K, L, BM, BN, BO (mean 2.61892323, SD 7.4468675); AH, AI, AJ (spread of means 1.1e-14); BE, BF, BG; BI, BJ, BK.
2. Columns using the same block are exact linear images of each other (smallest pairwise Pearson r = 1.00000000 among 19, 13 and 8 columns).
3. In six triples the mean used for columns 2 and 3 equals the mean of all 59 published values of column 1 (B to C, F to G, N to O, AC to AD, AL to AM, AP to AQ; differences 3e-10 to 3e-8, within the printed precision).
4. Eight column pairs repeat each other: J = BM, K = BN, L = BO (all 60 rows), BA and BF, BB and BG (59 rows), and shifted copies N to R, AC to Y, BE to AZ.
5. Figure 6a of the same workbook holds smooth time courses (RT4, 0 mM: 41.25 at 590 s), matching the 42% in the text. The mean of the three sheet columns at 590 s is 28.58 for RT4 (0 mM) and 19.35 for SV-HUC 1 (text: 12%). Correlation over time between the sheet's three-column mean and Figure 6a's mean: -0.22 to +0.09 over 15 groups.
6. A percentage change would be 0 at t = 0 in Figure 6a (30 of 30 Mean/SE cells are 0); in the sheet 45 of 45 columns are not 0 at t = 0.
7. The trapezoid AUC of the 45 columns (15 are negative) does not match any Figure S8b AUC value of the same condition and cell type within 1% (Figure S8b values: 288 to 11,380, none negative).
8. In the 10-character columns 2,131 of 2,372 cells have exactly 10 characters, as if displayed in a spreadsheet's default width and pasted as values.

## Not explained

- 89 cells above the reproduced blocks in 10 columns, 9 of them equal to 0 (F5, F6, AC4 to AC7, AZ4 to AZ6). The cells do not continue the stream upwards: their best correlation with any window of 20,000 seed-42 draws is 0.91 to 0.99, not 1 (`checks.py` part 11).
- Where the means and SDs come from, and why a unit of 60 draws is used for 59-row columns.
- Blocks 4 and 5 (stream positions 240 to 359) are not used by any column.
- 8 cells in AH, AI and AJ differ from the generated value by up to 5.7e-14, the 15th significant digit; they are not counted as reproduced.
- Why the sheet is a time course with 3 columns per group, whereas the legend of Figure S8a describes one value per spheroid (n = 9-11) at 10 minutes. The sheet's AUC values do not match Figure S8b either (observation 7).
- The screen's replay kit (below) reports 2,224 of 2,310 values at the printed precision. Its per-block linear maps are accepted by a tolerance of 1e-4 times the column range (about 3e-3), far larger than the printed step (1e-8), and are written with 10 digits; rounding the exact map to 10 digits leaves 81 of 2,581 cells outside half a unit of the last digit (`checks.py` part 10). The recipe here uses the exact standardisation and reproduces all.

## Open checks

- No earlier version of the work (preprint, thesis) was found in one web search.
- Whether the file was meant to hold raw per-spheroid tracking data, and whether another version of the workbook exists.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- Generator: legacy NumPy `RandomState(42).standard_normal`, i.e. `numpy_legacy:normal:even` (polar Box-Muller on MT19937). Block starts at multiples of 60 are even, so no alignment shift is needed.
- Because each block is standardised using all 60 draws, a column with only 59 cells still needs the 60th draw to give the right mean and SD.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column 'BCO 319' | `np.random.seed(42)`, then `np.random.normal(3.886579998, 8.196691708, 60)` | — | 0–59 | 60 of 60 |
| F1B2 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-1.1345803' | `np.random.seed(42)`, then `np.random.normal(2.6480000505, 7.8939560845, 120)` | — | 60–119 | 60 of 60 |
| F1B3 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '7.84552725' | `np.random.seed(42)`, then `np.random.normal(1.9317722650462406, 7.476000193750023, 180)` | — | 120–179 | 59 of 60 |
| F1B4 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '33.6437678208592' | `np.random.seed(42)`, then `np.random.normal(22.9184160191, 21.5926035865, 60)` | — | 0–59 | 60 of 60 |
| F1B5 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '9.69113743462087' | `np.random.seed(42)`, then `np.random.normal(19.6556160067, 20.7951049641, 120)` | — | 60–119 | 60 of 60 |
| F1B6 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '33.3474990898203' | `np.random.seed(42)`, then `np.random.normal(17.7688520313, 19.6940807722, 180)` | — | 120–179 | 60 of 60 |
| F1B7 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '4.10747789' | `np.random.seed(42)`, then `np.random.normal(1.344875802200277, 5.561754334613846, 60)` | — | 0–59 | 53 of 60 |
| F1B8 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-2.0621647' | `np.random.seed(42)`, then `np.random.normal(0.5044541253704922, 5.356337167224764, 120)` | — | 60–119 | 58 of 60 |
| F1B9 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '4.03116593' | `np.random.seed(42)`, then `np.random.normal(0.018467446698997546, 5.07273884576732, 180)` | — | 120–179 | 56 of 60 |
| F1B10 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '44.7128608' | `np.random.seed(42)`, then `np.random.normal(26.699557782, 36.264928073, 60)` | — | 0–59 | 60 of 60 |
| F1B11 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '4.4842513' | `np.random.seed(42)`, then `np.random.normal(21.219662442, 34.925523583, 120)` | — | 60–119 | 60 of 60 |
| F1B12 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '44.2152754' | `np.random.seed(42)`, then `np.random.normal(18.05082920959267, 33.07634579835548, 180)` | — | 120–179 | 56 of 60 |
| F1B13 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '7.95799278' | `np.random.seed(42)`, then `np.random.normal(3.886579998, 8.196691708, 60)` | — | 0–59 | 60 of 60 |
| F1B14 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '4.434931803' | `np.random.seed(42)`, then `np.random.normal(0.735003664, 7.448807562, 59)` | — | 0–58 | 59 of 59 |
| F1B15 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-3.828014981' | `np.random.seed(42)`, then `np.random.normal(-0.39056553, 7.1736942, 119)` | — | 60–118 | 59 of 59 |
| F1B16 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '18.8538542' | `np.random.seed(42)`, then `np.random.normal(12.835309023, 7.608472926, 179)` | — | 120–178 | 59 of 59 |
| F1B17 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '17.6946121' | `np.random.seed(42)`, then `np.random.normal(13.11915801, 7.312918078, 239)` | — | 180–238 | 59 of 59 |
| F1B18 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '15.0682899' | `np.random.seed(42)`, then `np.random.normal(8.335949241421156, 12.963099774186656, 419)` | — | 360–418 | 56 of 59 |
| F1B19 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '33.411123' | `np.random.seed(42)`, then `np.random.normal(10.06250534260958, 11.33016678140427, 479)` | — | 420–478 | 55 of 59 |
| F1B20 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '11.8082911' | `np.random.seed(42)`, then `np.random.normal(13.537437114, 13.517655884, 539)` | — | 480–538 | 59 of 59 |
| F1B21 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '20.5256036' | `np.random.seed(42)`, then `np.random.normal(9.934125102450997, 12.673900235931386, 599)` | — | 540–598 | 53 of 59 |
| F1B22 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '5.43321579' | `np.random.seed(42)`, then `np.random.normal(-1.219729071146105, 13.393910392358013, 59)` | — | 0–58 | 53 of 59 |
| F1B23 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-9.4246213' | `np.random.seed(42)`, then `np.random.normal(-3.2436467116616154, 12.899221346790304, 119)` | — | 60–118 | 55 of 59 |
| F1B24 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '5.73115282' | `np.random.seed(42)`, then `np.random.normal(-0.684184947198193, 12.915552601171786, 59)` | — | 0–58 | 58 of 59 |
| F1B25 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-8.5960429' | `np.random.seed(42)`, then `np.random.normal(-2.6358192186, 12.4385311333, 119)` | — | 60–118 | 59 of 59 |
| F1B26 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '2.03991172' | `np.random.seed(42)`, then `np.random.normal(0.19403977156233104, 3.71616539988767, 59)` | — | 0–58 | 58 of 59 |
| F1B27 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-2.0824229' | `np.random.seed(42)`, then `np.random.normal(-0.36749994976589745, 3.578913000209295, 119)` | — | 60–118 | 53 of 57 |
| F1B28 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '1.41705258' | `np.random.seed(42)`, then `np.random.normal(-1.3997882055394064, 5.670949303738527, 59)` | — | 0–58 | 52 of 59 |
| F1B29 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-4.8737197' | `np.random.seed(42)`, then `np.random.normal(-2.256710043057287, 5.4614991497863405, 119)` | — | 60–118 | 57 of 59 |
| F1B30 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-1.9417799' | `np.random.seed(42)`, then `np.random.normal(1.0441557710497833, 6.231419481727106, 119)` | — | 60–118 | 52 of 59 |
| F1B31 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '5.14703802' | `np.random.seed(42)`, then `np.random.normal(0.478771859, 5.901488782, 179)` | — | 120–178 | 59 of 59 |
| F1B32 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-2.0621647' | `np.random.seed(42)`, then `np.random.normal(0.5044541253704922, 5.356337167224764, 119)` | — | 60–118 | 57 of 59 |
| F1B33 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '4.03116593' | `np.random.seed(42)`, then `np.random.normal(0.018467446698997546, 5.07273884576732, 179)` | — | 120–178 | 56 of 59 |
| F1B34 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '3.97136223' | `np.random.seed(42)`, then `np.random.normal(-1.9374540528078312, 5.6074067712953815, 112)` | — | 60–111 | 47 of 52 |
| F1B35 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column 'BCO 270' | `np.random.seed(42)`, then `np.random.normal(-0.47890817862170826, 13.100289401190265, 51)` | — | 0–50 | 48 of 51 |
| F1B36 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column 'BCO 154' | `np.random.seed(42)`, then `np.random.normal(1.2194941013938678, 7.257972521787789, 50)` | — | 0–49 | 45 of 50 |
| F1B37 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column 'BCO 270' | `np.random.seed(42)`, then `np.random.normal(14.717393428, 5.24565048, 50)` | — | 0–49 | 50 of 50 |
| F1B38 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '-1.5083401' | `np.random.seed(42)`, then `np.random.normal(0.3995819103980745, 3.6346997020940277, 50)` | — | 0–49 | 49 of 50 |
| F1B39 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column '5mM Ca' | `np.random.seed(42)`, then `np.random.normal(2.021879884450059, 6.470396324400848, 50)` | — | 0–49 | 49 of 50 |
| F1B40 | 42003_2025_9432_MOESM4_ESM.xlsx [Figure S8a], column 'RT4' | `np.random.seed(42)`, then `np.random.normal(12.636701514935778, 13.2157429343637, 49)` | — | 0–48 | 46 of 49 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s8a_published.csv` | sheet "Figure S8a", transcribed (45 value columns, rows 3 to 62) |
| `replay.py` | regenerates the values with NumPy only, compares every cell, writes `compare.csv` |
| `compare.csv` | published, generated and difference for each compared cell |
| `checks.py` | the supporting observations above |
| `requirements.txt`, `.gitignore` | `numpy` (and optional `openpyxl`); `sources/` is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "Open Access funding enabled and organized by Projekt DEAL."
