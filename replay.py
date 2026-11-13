"""Regenerate the values of supplementary sheet "Figure S8a" that equal seeded NumPy draws.

Recipe (NumPy only; no detection tool needed):

    np.random.seed(42)
    z = np.random.standard_normal(600)           # legacy RandomState stream
    chunk = z[offset:offset + 60]                # 60 consecutive draws
    value = M + S * (chunk - chunk.mean()) / chunk.std(ddof=1)

The first cell of a column's block is the first row listed in BLOCKS, so a column that starts
below sheet row 3 uses the first draws of its chunk from that row down. M and S are shared by
all columns of a condition that are listed with the same pair of numbers.

Reads s8a_published.csv, writes compare.csv (published, generated, diff for each column),
prints a short summary and exits non-zero unless every claimed cell equals the generated value
at the printed precision.

Printed precision. In 42 of the 45 columns every value is written with at most 10 characters
(sign, digits and decimal point), the width of Excel's default "General" display, so the last
printed digit is the one that fits in 10 characters. The columns AH, AI and AJ carry 15
significant digits, and their cells are compared at their own printed digits. A cell is
"reproduced" when |published - generated| <= half a unit of that last digit. Cells that miss by
less than 1e-13 in absolute terms (float64 rounding of a result of that size; applies only
to cells printed with 15 digits) are reported separately and not counted as reproduced.
"""
import csv
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 42
CHUNK = 60
FLOAT64_SLACK = 1e-13     # absolute; for 15-digit cells a miss below this is float64 rounding, not counted

# (column letter, stream offset, first sheet row, last sheet row, mean M, standard deviation S)
BLOCKS = [
    ('B'  ,   0, 12, 61, 0.097014660022, 6.5940213341),   # 0mM Ca, BCO 154, column 1
    ('C'  ,   0,  3, 61, -0.41698930938, 6.7673989954),   # 0mM Ca, BCO 154, column 2
    ('D'  ,  60,  3, 61, -0.41698930938, 6.7673989954),   # 0mM Ca, BCO 154, column 3
    ('F'  ,   0, 12, 61, 13.906129013, 4.7657842508),   # 0mM Ca, BCO 270, column 1
    ('G'  , 120,  3, 61, 13.5346361285, 7.57882404856),   # 0mM Ca, BCO 270, column 2
    ('H'  , 180,  3, 61, 13.5346361285, 7.57882404856),   # 0mM Ca, BCO 270, column 3
    ('J'  ,   0,  3, 62, 2.618923239, 7.446867539),   # 0mM Ca, BCO 319, column 1
    ('K'  ,  60,  3, 62, 2.618923239, 7.446867539),   # 0mM Ca, BCO 319, column 2
    ('L'  , 120,  3, 62, 2.618923239, 7.446867539),   # 0mM Ca, BCO 319, column 3
    ('N'  ,   0, 13, 61, 10.5928249782, 12.0067815856),   # 0mM Ca, RT4, column 1
    ('O'  , 360,  3, 61, 10.001304484, 12.898094548),   # 0mM Ca, RT4, column 2
    ('P'  , 420,  3, 61, 10.001304484, 12.898094548),   # 0mM Ca, RT4, column 3
    ('S'  , 480,  3, 61, 9.9235443467, 12.167235654),   # 0mM Ca, SV-HUC 1, column 2
    ('T'  , 540,  3, 61, 9.9235443467, 12.167235654),   # 0mM Ca, SV-HUC 1, column 3
    ('Z'  ,   0,  3, 61, -3.29116004647, 12.1686504951),   # 2mM Ca, BCO 154, column 2
    ('AA' ,  60,  3, 61, -3.29116004647, 12.1686504951),   # 2mM Ca, BCO 154, column 3
    ('AC' ,   0, 11, 61, -2.5049292802, 11.901889605),   # 2mM Ca, BCO 270, column 1
    ('AD' ,   0,  3, 61, -2.6816356416, 11.7340523254),   # 2mM Ca, BCO 270, column 2
    ('AE' ,  60,  3, 61, -2.6816356416, 11.7340523254),   # 2mM Ca, BCO 270, column 3
    ('AH' ,   0,  3, 62, 19.579018754762714, 19.617336411852303),   # 2mM Ca, BCO 319, column 1
    ('AI' ,  60,  3, 62, 19.579018754762714, 19.617336411852303),   # 2mM Ca, BCO 319, column 2
    ('AJ' , 120,  3, 62, 19.579018754762714, 19.617336411852303),   # 2mM Ca, BCO 319, column 3
    ('AL' ,   0, 12, 61, -0.162541421, 3.30220145),   # 2mM Ca, RT4, column 1
    ('AM' ,   0,  3, 61, -0.38068261143, 3.3762147554),   # 2mM Ca, RT4, column 2
    ('AN' ,  60,  3, 61, -0.38068261143, 3.3762147554),   # 2mM Ca, RT4, column 3
    ('AP' ,  60, 10, 61, -1.9581085224, 5.2898210957),   # 2mM Ca, SV-HUC 1, column 1
    ('AQ' ,   0,  3, 61, -2.2768270757, 5.1521772224),   # 2mM Ca, SV-HUC 1, column 2
    ('AR' ,  60,  3, 61, -2.2768270757, 5.1521772224),   # 2mM Ca, SV-HUC 1, column 3
    ('AV' ,   0, 12, 61, 1.0212027923, 5.8784917208),   # 5mM Ca, BCO 154, column 1
    ('AW' ,  60,  3, 61, 1.0212027923, 5.8784917208),   # 5mM Ca, BCO 154, column 2
    ('AX' , 120,  3, 61, 1.0212027923, 5.8784917208),   # 5mM Ca, BCO 154, column 3
    ('BA' ,  60,  3, 61, 0.48472444873, 5.0529712788),   # 5mM Ca, BCO 270, column 2
    ('BB' , 120,  3, 61, 0.48472444873, 5.0529712788),   # 5mM Ca, BCO 270, column 3
    ('BE' ,   0,  3, 62, 0.48472444873, 5.0529712788),   # 5mM Ca, BCO 319, column 1
    ('BF' ,  60,  3, 62, 0.48472444873, 5.0529712788),   # 5mM Ca, BCO 319, column 2
    ('BG' , 120,  3, 62, 0.48472444873, 5.0529712788),   # 5mM Ca, BCO 319, column 3
    ('BI' ,   0,  3, 62, 21.091016824, 32.947453099),   # 5mM Ca, RT4, column 1
    ('BJ' ,  60,  3, 62, 21.091016824, 32.947453099),   # 5mM Ca, RT4, column 2
    ('BK' , 120,  3, 62, 21.091016824, 32.947453099),   # 5mM Ca, RT4, column 3
    ('BM' ,   0,  3, 62, 2.618923239, 7.446867539),   # 5mM Ca, SV-HUC 1, column 1
    # copies of other columns, shifted down or up by some rows; the cells above are not reproduced
    ('R'  ,   0, 14, 61, 10.5928249782, 12.0067815856),   # 0mM Ca, SV-HUC 1, column 1 (= N shifted by one row)
    ('Y'  ,   0, 12, 61, -2.5049292802, 11.901889605),   # 2mM Ca, BCO 154, column 1 (= AC shifted by one row)
    ('AZ' ,   0, 11, 61, 0.48472444873, 5.0529712788),   # 5mM Ca, BCO 270, column 1 (= BE shifted by eight rows)
    ('BN' ,  60,  3, 62, 2.618923239, 7.446867539),   # 5mM Ca, SV-HUC 1, column 2 (= K)
    ('BO' , 120,  3, 62, 2.618923239, 7.446867539),   # 5mM Ca, SV-HUC 1, column 3 (= L)
]


def printed_decimals(text):
    """Decimals of the last printed digit: the 10-character rule, or the cell's own digits."""
    neg = text.startswith("-")
    int_part = text.lstrip("-").split(".")[0]
    d10 = 9 - (len(int_part) + (1 if neg else 0))
    own = -Decimal(text).as_tuple().exponent
    return max(d10, own)


def generate():
    z = np.random.RandomState(SEED).standard_normal(600)
    gen = {}
    for col, off, r0, r1, m, s in BLOCKS:
        chunk = z[off:off + CHUNK]
        y = (chunk - chunk.mean()) / chunk.std(ddof=1)
        gen[col] = {r0 + i: m + s * y[i] for i in range(r1 - r0 + 1)}
    return gen


def main():
    with open(HERE / "s8a_published.csv", newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        header = next(rd)
        table = list(rd)
    letters = [h.split(" ")[0] for h in header]
    col_ix = {l: i for i, l in enumerate(letters)}
    gen = generate()
    out_cols = [b[0] for b in BLOCKS]
    n_ok = n_noise = n_zero = 0
    bad = []
    noise = []
    out_rows = []
    for rec in table:
        row = int(rec[0])
        out = [row]
        for col in out_cols:
            text = rec[col_ix[col]]
            g = gen[col].get(row)
            if text == "":
                out += ["", "", ""]
                continue
            pub = float(text)
            if g is None:
                out += [text, "", ""]
                continue
            d = pub - g
            tol = 0.5 * 10.0 ** (-printed_decimals(text))
            diff = "0" if d == 0 else f"{d:.2e}"
            out += [text, repr(float(g)), diff]
            if pub == 0 and g <= 0:
                n_zero += 1            # a value held at 0 where the draw is negative
            elif abs(d) <= tol * (1 + 1e-9):
                n_ok += 1
            elif tol < 1e-12 and abs(d) <= FLOAT64_SLACK:
                n_noise += 1
                noise.append((col, row, d))
            else:
                bad.append((col, row, text, g, d))
        out_rows.append(out)
    head = ["sheet_row"]
    for col in out_cols:
        name = header[col_ix[col]]
        head += [f"{name}_published", f"{name}_generated", f"{name}_diff"]
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(out_rows)
    total = n_ok + len(bad)
    print(f"{len(BLOCKS)} columns, {n_ok + n_noise + n_zero + len(bad)} cells compared")
    if n_zero:
        print(f"{n_zero} cells equal 0 where the draw is negative (held at 0), not counted")
    if n_noise:
        cols = sorted({c for c, _, _ in noise})
        print(f"{n_noise} cells in {','.join(cols)} differ by at most "
              f"{max(abs(d) for _, _, d in noise):.1e} (float64 rounding at 15 digits), not counted")
    for col, row, text, g, d in bad[:20]:
        print(f"MISMATCH {col}{row}: published {text} generated {g!r} diff {d:.2e}")
    print(f"{n_ok} of {total} claimed cells reproduced at the printed precision")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
