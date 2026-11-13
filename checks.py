"""Consistency checks on sheet "Figure S8a" that need no random-number generator.

Reads s8a_published.csv. Part 8 also reads the original workbook if it has been placed in
sources/ (optional, needs openpyxl).
"""
import csv
import itertools
from decimal import Decimal
from collections import defaultdict
from pathlib import Path

import numpy as np

from replay import BLOCKS

HERE = Path(__file__).resolve().parent
with open(HERE / "s8a_published.csv", newline="", encoding="utf-8") as f:
    rd = csv.reader(f)
    header = next(rd)
    table = list(rd)
LETTER = [h.split(" ")[0] for h in header]
NAME = dict(zip(LETTER, header))
COL = {l: i for i, l in enumerate(LETTER)}
ROWS = [int(r[0]) for r in table]


def cells(letter):
    """{sheet_row: text} for the non-empty cells of a column."""
    return {int(r[0]): r[COL[letter]] for r in table if r[COL[letter]] != ""}


def values(letter):
    return {k: float(v) for k, v in cells(letter).items()}


BLK = {b[0]: b for b in BLOCKS}
DATA = [l for l in LETTER[1:] if l not in ("A", "X", "AU")]

print("1. Replicate columns of a condition share one mean and one standard deviation")
groups = defaultdict(list)
for col, off, r0, r1, m, s in BLOCKS:
    groups[(m, s)].append(col)
for (m, s), cols in groups.items():
    full = [c for c in cols if BLK[c][2] == 3 and BLK[c][3] == 62]
    if len(full) < 2:
        continue
    mean = [np.mean(list(values(c).values())) for c in full]
    sd = [np.std(list(values(c).values()), ddof=1) for c in full]
    print(f"   {','.join(full):12s} 60 values each: mean {min(mean):.8f}..{max(mean):.8f}"
          f" (spread {max(mean) - min(mean):.1e}), SD {min(sd):.8f}..{max(sd):.8f}"
          f" (spread {max(sd) - min(sd):.1e})")

print("2. Columns drawn from the same stream position are exact linear images of each other")
by_off = defaultdict(list)
for col, off, r0, r1, m, s in BLOCKS:
    by_off[off].append(col)
for off in sorted(by_off):
    cols = by_off[off]
    if len(cols) < 2:
        continue
    rmin = 1.0
    for a, b in itertools.combinations(cols, 2):
        va, vb = values(a), values(b)
        ra0, rb0 = BLK[a][2], BLK[b][2]
        n = min(BLK[a][3] - ra0, BLK[b][3] - rb0) + 1
        xa = np.array([va[ra0 + i] for i in range(n)])
        xb = np.array([vb[rb0 + i] for i in range(n)])
        rmin = min(rmin, np.corrcoef(xa, xb)[0, 1])
    print(f"   stream offset {off:3d}: {len(cols):2d} columns ({','.join(cols)}), "
          f"smallest pairwise Pearson r = {rmin:.8f}")

print("3. Serial structure of the time courses")
ac = []
neg = tot = 0
for col, off, r0, r1, m, s in BLOCKS:
    v = np.array([values(col)[r] for r in range(r0, r1 + 1)])
    ac.append(np.corrcoef(v[:-1], v[1:])[0, 1])
    neg += int((v < 0).sum())
    tot += len(v)
print(f"   lag-1 autocorrelation over the {len(ac)} reproduced columns: mean {np.mean(ac):.3f}, "
      f"range {min(ac):.3f}..{max(ac):.3f}; {neg} of {tot} values ({100 * neg / tot:.0f}%) are negative")

print("4. Columns that repeat other columns (equal text, same row or shifted)")
txt = {c: cells(c) for c in DATA}
found = []
for a, b in itertools.combinations(DATA, 2):
    best = (0, 0)
    for sh in range(-12, 13):
        n = sum(1 for r, t in txt[a].items() if t not in ("0",) and txt[b].get(r + sh) == t)
        if n > best[0]:
            best = (n, sh)
    if best[0] >= 20:
        found.append((a, b, best[1], best[0]))
for a, b, sh, n in found:
    na, nb = len(txt[a]), len(txt[b])
    print(f"   {a} and {b}: {n} equal values with {b} row = {a} row {sh:+d} "
          f"({a} has {na} values, {b} has {nb})")
seen = defaultdict(list)
for c in DATA:
    for r, t in txt[c].items():
        if len(t) >= 8:
            seen[t].append(c)
pairs = {(a, b) for a, b, _, _ in found}
extra = [(t, sorted(set(cs))) for t, cs in seen.items()
         if len(set(cs)) >= 2 and not all((x, y) in pairs for x, y in itertools.combinations(sorted(set(cs)), 2))]
print(f"   {len(extra)} other values (8 or more characters) appear in two or more columns:",
      "; ".join(f"{t} in {','.join(cs)}" for t, cs in extra))
print("5. Cells above the reproduced block of a column")
for col, off, r0, r1, m, s in BLOCKS:
    if r0 > 3:
        top = [txt[col].get(r, "") for r in range(3, r0)]
        zeros = sum(1 for t in top if t == "0")
        print(f"   {col}: sheet rows 3-{r0 - 1} ({r0 - 3} cells, {zeros} of them 0) are not reproduced; "
              f"rows {r0}-{r1} are")
zero_cells = {c: [r for r, t in txt[c].items() if t == "0"] for c in DATA}
zero_cells = {c: r for c, r in zero_cells.items() if r}
print("   cells equal to 0 anywhere in the sheet: " +
      "; ".join(f"{c} rows {','.join(map(str, r))}" for c, r in zero_cells.items()))

print("6. Number of characters in the printed values")
n10 = n11 = 0
long_cols = defaultdict(int)
for col, *_ in BLOCKS:
    for r, t in txt[col].items():
        if len(t) <= 10:
            n10 += 1
        else:
            n11 += 1
            long_cols[col] += 1
print(f"   in the {len(BLOCKS)} reproduced columns {n10} cells have at most 10 characters "
      f"(sign, digits, decimal point), {n11} have more: "
      + ", ".join(f"{c} {n}" for c, n in long_cols.items()))
o = sum(1 for col, *_ in BLOCKS if col not in long_cols for t in txt[col].values() if len(t) == 10)
n_nonlong = sum(len(txt[col]) for col, *_ in BLOCKS if col not in long_cols)
print(f"   in the columns without longer cells, {o} of {n_nonlong} cells have exactly 10 characters")

print("7. Layout")
per = defaultdict(int)
for c in DATA:
    per[NAME[c].split("(")[1].rstrip(")")] += 1
print(f"   {len(per)} conditions, value columns per condition: {sorted(set(per.values()))}; "
      f"time points per column: {len(ROWS)} (t = 0 ... {int(values('A')[ROWS[-1]])} s)")
t0 = [values(c).get(3) for c in DATA if 3 in values(c)]
print(f"   at t = 0 (sheet row 3) {sum(1 for v in t0 if v != 0)} of {len(t0)} value columns are not 0")

print("8. Coverage of the 45 value columns")
total = sum(len(txt[c]) for c in DATA)
inblock = sum(1 for col, off, r0, r1, m, s in BLOCKS for r in txt[col] if r0 <= r <= r1)
print(f"   {total} non-empty cells in the value columns; {inblock} lie in the {len(BLOCKS)} blocks that replay.py "
      f"compares; {total - inblock} (cells above a block) are not reproduced")
ends61 = [col for col, off, r0, r1, m, s in BLOCKS if r1 == 61]
print(f"   {len(ends61)} columns end at sheet row 61, so the 60th draw of a 60-draw block has no cell")

print("9. Mean of the first column of a triple equals the mean used for the next two (all published values, within the printed precision)")
ORDER = [("B", "C"), ("F", "G"), ("N", "O"), ("AC", "AD"), ("AL", "AM"), ("AP", "AQ")]
for a_, b_ in ORDER:
    mean_a = np.mean(list(values(a_).values()))
    print(f"   mean of all {len(values(a_))} values of {a_} = {mean_a:.9f}; mean used for {b_} = {BLK[b_][4]:.9f}; "
          f"difference {mean_a - BLK[b_][4]:.1e}")
print("   AV and AW use one pair (M, S) = (%.9f, %.9f); the mean of all AV values is %.9f"
      % (BLK["AV"][4], BLK["AV"][5], np.mean(list(values("AV").values()))))

print("10. Why a rounded linear map a + b*z only nearly reproduces the cells")
z = np.random.RandomState(42).standard_normal(600)
nmiss = ntot = 0
for col, off, r0, r1, m, s in BLOCKS:
    ch = z[off:off + 60]
    b = s / ch.std(ddof=1)
    a = m - b * ch.mean()
    a10, b10 = float(f"{a:.10g}"), float(f"{b:.10g}")
    for r, t in cells(col).items():
        if r0 <= r <= r1:
            ntot += 1
            step = 10.0 ** -max(9 - (len(t.lstrip("-").split(".")[0]) + t.startswith("-")),
                                -Decimal(t).as_tuple().exponent)
            if abs(float(t) - (a10 + b10 * ch[r - r0])) > 0.5 * step * (1 + 1e-9) and step > 1e-12:
                nmiss += 1
print(f"   with a and b of the exact recipe rounded to 10 significant digits, {nmiss} of {ntot} cells "
      f"in the 10-character columns fall outside half a unit of the last printed digit")

print("11. Do the cells above a block continue the stream? (best Pearson r with any window of the same length in 20,000 seed-42 draws)")
z_long = np.random.RandomState(42).standard_normal(20000)
for col, off, r0, r1, m, s in BLOCKS:
    if r0 > 3:
        top = np.array([values(col)[r] for r in range(3, r0) if r in values(col)])
        k = len(top)
        win = np.lib.stride_tricks.sliding_window_view(z_long, k)
        wc = win - win.mean(axis=1, keepdims=True)
        tc = top - top.mean()
        r = (wc @ tc) / (np.sqrt((wc ** 2).sum(axis=1)) * np.sqrt((tc ** 2).sum()))
        print(f"   {col}: {k} cells, best |r| = {np.abs(r).max():.3f}")

print("12. Other sheets of the workbook (optional; needs sources/42003_2025_9432_MOESM4_ESM.xlsx and openpyxl)")
xlsx = HERE / "sources" / "42003_2025_9432_MOESM4_ESM.xlsx"
try:
    import openpyxl
    from openpyxl.utils import column_index_from_string as ci
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    w6 = wb["Figure 6a"]
    t0row = next(r for r in range(1, 12) if w6.cell(r, 1).value == 0)
    vals = [w6.cell(t0row, c).value for c in range(3, w6.max_column + 1)
            if isinstance(w6.cell(t0row, c).value, (int, float))]
    print(f"   Figure 6a, t = 0: {sum(1 for v in vals if v == 0)} of {len(vals)} Mean/SE cells are 0 "
          f"(Figure S8a: {sum(1 for v in t0 if v != 0)} of {len(t0)} value columns are not 0 at t = 0)")
    # Figure 6a mean columns by condition and cell line
    lines = ["BCO 154", "BCO 270", "BCO 319", "RT4", "SV-HUC 1"]
    f6 = {"0mM": "C E G I K".split(), "2mM": "O Q S U W".split(), "5mM": "AA AC AE AG AI".split()}
    time6 = {w6.cell(r, 1).value: r for r in range(t0row, w6.max_row + 1)
             if isinstance(w6.cell(r, 1).value, (int, float))}
    s8 = defaultdict(list)
    for c in DATA:
        cond, line = NAME[c].split("(")[1].rstrip(")").split(", ")
        s8[(cond.replace(" Ca", ""), line)].append(c)
    cors = []
    print("   condition, line: Figure 6a mean at 590 s | mean of the three Figure S8a columns at 590 s | "
          "correlation over time of the two")
    for cond, cols6 in f6.items():
        for line, c6 in zip(lines, cols6):
            m6 = []
            m8 = []
            for r in range(3, 63):
                tt = values("A").get(r) if cond == "0mM" else None
                tcol = {"0mM": "A", "2mM": "X", "5mM": "AU"}[cond]
                tt = values(tcol).get(r)
                if tt in time6 and isinstance(w6.cell(time6[tt], ci(c6)).value, (int, float)):
                    v8 = [values(c).get(r) for c in s8[(cond, line)] if values(c).get(r) is not None]
                    if len(v8) == 3:
                        m6.append(w6.cell(time6[tt], ci(c6)).value)
                        m8.append(np.mean(v8))
            if len(m6) > 10:
                cors.append(np.corrcoef(m6, m8)[0, 1])
                print(f"   {cond} {line:9s}: {m6[-1]:6.2f} | {m8[-1]:6.2f} | r = {cors[-1]:+.2f}")
    print(f"   correlations: median {np.median(cors):+.2f}, range {min(cors):+.2f}..{max(cors):+.2f} over {len(cors)} groups")
    # AUC of the Figure S8a time courses against the AUC values of Figure S8b
    w8b = wb["Figure S8b"]
    starts = [ci(c) for c in ("B", "Q", "AF", "AU", "BJ")] + [w8b.max_column + 1]
    auc_b = {}
    for k, cond_row in enumerate((4, 5, 6)):
        cond = ("0mM", "2mM", "5mM")[k]
        for g, line in enumerate(lines):
            auc_b[(cond, line)] = [w8b.cell(cond_row, c).value for c in range(starts[g], starts[g + 1])
                                   if isinstance(w8b.cell(cond_row, c).value, (int, float))]
    ok_time = all(values(t).get(r) == 10 * (r - 3) for t in ("A", "X", "AU") for r in range(3, 63))
    n_close = n_neg = n_all = 0
    for key, cols in s8.items():
        for c in cols:
            pts = sorted(values(c).items())
            x = np.array([10.0 * (r - 3) for r, _ in pts])
            y = np.array([v for _, v in pts])
            auc = float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))
            n_all += 1
            n_neg += auc < 0
            n_close += any(abs(auc - v) <= 0.01 * abs(v) for v in auc_b[key])
    print(f"   time columns A, X, AU equal 10*(row-3) s: {ok_time}")
    print(f"   trapezoid AUC of the {n_all} Figure S8a columns: {n_neg} negative; {n_close} lie within 1% of an AUC value "
          f"of Figure S8b for the same condition and cell line (S8b: {min(min(v) for v in auc_b.values()):.0f}"
          f" to {max(max(v) for v in auc_b.values()):.0f}; "
          f"{sum(1 for v in auc_b.values() for y in v if y < 0)} negative)")
except Exception as e:  # workbook or openpyxl not available
    print(f"   skipped ({type(e).__name__}: {e}); place the workbook in sources/ and install openpyxl")
