"""Compare actual CLIPS outputs to a potassium-only lookup, on the same cases."""
from collections import Counter
from check import rows
from run import evaluate

def baseline(raw):
    if not raw:
        return 'missing-result'
    k = float(raw)
    for threshold, label in [(6.5, 'severe-review'), (6.0, 'priority-review'), (5.5, 'elevated-review')]:
        if k >= threshold:
            return label
    return 'no-k-alert'

if __name__ == '__main__':
    pairs = Counter()
    for row in rows('cases.csv'):
        simple = baseline(row['potassium'])
        full = evaluate(row)['label']
        pairs[simple, full] += 1
        if simple != full:
            print(row['id'], simple, '->', full)
    print('Agreement:', sum(v for (a, b), v in pairs.items() if a == b), '/', sum(pairs.values()))
