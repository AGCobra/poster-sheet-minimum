"""Sheet count bounds for axis-aligned poster tiling. Python 3, standard library only."""
import argparse
import csv
from fractions import Fraction
from math import ceil, floor
import sys


def lower_bound(w, h, short, long):
    """Cover a w by h box with short by long rectangles, allowing 90° rotation."""
    def nets(span):
        for n in range(2, 81):
            # Include both edges. A closed interval of length s holds at most
            # floor(s / spacing) + 1 grid points, up to the full set of n.
            yield (n, *(min(n, 1 + floor(s * (n - 1) / span)) for s in (short, long)))

    xs, ys = list(nets(w)), list(nets(h))
    lower = ceil(w * h / (short * long))
    witness = None
    for nx, ax, bx in xs:
        for ny, ay, by in ys:
            capacity = max(ax * by, bx * ay)
            required = (nx * ny + capacity - 1) // capacity
            if required > lower:
                lower = required
                witness = (nx, ny, capacity)
    return lower, witness


def cover(w, h, short, long):
    """Try all splits into parallel strips, then repeat with the axes swapped."""
    best = None
    for transpose, across, down in ((False, w, h), (True, h, w)):
        for thin in range(ceil(across / short) + 1):
            wide = max(0, ceil((across - thin * short) / long))
            count = thin * ceil(down / long) + wide * ceil(down / short)
            # Prefer fewer strips, then portrait columns where counts tie.
            option = (count, thin + wide, transpose, -thin, wide)
            if best is None or option < best:
                best = option
    _, _, transpose, neg_thin, wide = best
    across, down = (h, w) if transpose else (w, h)
    x = 0
    for i in range(wide - neg_thin):
        a, b = (short, long) if i < -neg_thin else (long, short)
        dx = min(a, across - x)
        for j in range(ceil(down / b)):
            y = j * b
            dy = min(b, down - y)
            orientation = 'portrait' if (a <= b) != transpose else 'landscape'
            yield (orientation, y, x, dy, dx) if transpose else (orientation, x, y, dx, dy)
        x += dx


def solve(width, height, paper_w, paper_h, margin, overlap):
    width, height, paper_w, paper_h, margin, overlap = map(
        lambda x: Fraction(str(x)), (width, height, paper_w, paper_h, margin, overlap))
    w, h = width - overlap, height - overlap
    short, long = sorted(s - 2 * margin - overlap for s in (paper_w, paper_h))
    if min(margin, overlap) < 0 or min(w, h, short, long) <= 0:
        raise ValueError('Use nonnegative margins and overlap smaller than every usable side.')
    lower, witness = lower_bound(w, h, short, long)
    # Restore half an overlap on all sides. Top left is relative to the original
    # poster, so the translation cancels the expansion on the top and left.
    crops = [(o, x, y, dx + overlap, dy + overlap) for o, x, y, dx, dy in cover(w, h, short, long)]
    return lower, witness, crops


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--poster', nargs=2, default=['24', '36'], metavar=('W', 'H'))
    p.add_argument('--paper', nargs=2, default=['8.5', '11'], metavar=('W', 'H'))
    p.add_argument('--margin', default='0.25')
    p.add_argument('--overlap', default='0.5')
    args = p.parse_args()
    lower, grid, crops = solve(*args.poster, *args.paper, args.margin, args.overlap)
    print(f'Lower bound {lower}. Strip plan {len(crops)} sheets.', file=sys.stderr)
    if grid:
        print(f'{grid[0]} by {grid[1]} test points, at most {grid[2]} per sheet.', file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['sheet', 'orientation', 'left', 'top', 'width', 'height'])
    for i, (o, *values) in enumerate(crops, 1):
        out.writerow([i, o, *(format(float(x), '.12g') for x in values)])


if __name__ == '__main__':
    main()
