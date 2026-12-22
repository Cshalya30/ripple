"""Independent version of the "How it works" sum, written from the description, not from the page's code."""
import json, sys
start, limit, lot = 3520000, 4000000, 320000
flow = {12: 62000, 13: 48000, 14: 36000, 16: 4550, 18: 4000, 20: -210000, 21: 30000, 22: 26000, 25: -260000, 27: 40000, 29: -60000}
def balance(day, amount, late, buy):
    u = start + sum(v for d, v in flow.items() if d <= day) + (lot if day >= buy else 0)
    return u + (amount if 15 <= day < 15 + late else 0)
rows = json.load(open(sys.argv[1])); bad = 0; slips = set()
for a, n, over, buy, wait in rows:
    o = balance(18, a, n, 18) - limit
    b = next(x for x in range(18, 32) if all(balance(d, a, n, x) <= limit for d in range(x, 32)))
    w = max(balance(d, a, n, b) for d in range(11, 32)); slips.add(b - 18)
    if (o, b, w) != (over, buy, wait) or w > limit or (o <= 0) != (b == 18): bad += 1; print('MISMATCH', a, n, (over, buy, wait), (o, b, w))
print(len(rows), 'slider positions,', bad, 'mismatches, order slips of', sorted(slips), 'days; default', balance(18, 145000, 12, 18) - limit)
