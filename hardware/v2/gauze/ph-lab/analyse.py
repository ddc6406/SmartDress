"""Slope, offset and up/down gap for each pH strip pair. Columns: pair, direction (up/down), true_pH, mV."""
import csv, sys, collections
def analyse(rows):
    out = {}
    d = collections.defaultdict(list)
    for r in rows: d[r["pair"].strip()].append((r["direction"].strip().lower(), float(r["true_pH"]), float(r["mV"])))
    for pair, v in d.items():
        x = [a[1] for a in v]; y = [a[2] for a in v]; n = len(v); mx, my = sum(x)/n, sum(y)/n
        sxx = sum((a-mx)**2 for a in x)
        if n < 3 or sxx == 0: out[pair] = None; continue
        m = sum((a-mx)*(b-my) for a, b in zip(x, y))/sxx; c = my-m*mx
        syy = sum((b-my)**2 for b in y); r2 = 1-sum((b-m*a-c)**2 for a, b in zip(x, y))/syy if syy else 0
        up = [(p, e) for k, p, e in v if k == "up"]; dn = [(p, e) for k, p, e in v if k == "down"]
        gaps = [abs(e-f) for p, e in up for q, f in dn if abs(p-q) < .1]
        out[pair] = dict(slope=m, offset7=m*7+c, r2=r2, gap=max(gaps) if gaps else None)
    return out
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit("Use: python3 analyse.py results.csv")
    res = analyse(csv.DictReader(open(sys.argv[1], newline="", encoding="utf-8-sig")))
    if not res: sys.exit("No readings yet: fill in the file first.")
    for pair, r in res.items():
        if r is None: print(f"Pair {pair}: needs at least 3 readings at different pH"); continue
        gap = "not measured" if r["gap"] is None else f"{r['gap']:.1f} mV {'PASS' if r['gap'] <= 6 else 'FAIL'}"
        print(f"Pair {pair}: slope {r['slope']:.1f} mV/pH {'PASS' if 45 <= abs(r['slope']) <= 60 else 'FAIL'} | at pH 7 {r['offset7']:.1f} mV | fit R2 {r['r2']:.3f} | up/down gap {gap}")
