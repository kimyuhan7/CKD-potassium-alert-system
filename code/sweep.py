"""Factorial verification on synthetic measured snapshots, separate from fixtures."""
from collections import Counter
from itertools import product
from run import evaluate

def main():
    counts = Counter()
    drugs = ('', 'arb', 'arb k-sparing')
    for k, egfr, illness, quality, meds, reconciliation in product(
            ('4.8', '5.5', '6.0', '6.5'), ('29', '30', ''),
            ('yes', 'no', 'unknown'), ('clear', 'hemolyzed', 'unknown'),
            drugs, ('partial', 'complete')):
        case = dict(id='grid', potassium=k, egfr=egfr, illness=illness,
                    specimen=quality, medications=meds, reconciliation=reconciliation)
        result = evaluate(case)
        label = result['label']
        findings = result['findings']
        assert ('hemolysis' in findings) == (quality == 'hemolyzed')
        assert ('combined-exposure' in findings) == (meds == 'arb k-sparing')
        assert ('partial-list' in findings) == (reconciliation == 'partial')
        assert ('low-egfr' in findings) == (egfr == '29')
        assert ('egfr-missing' in findings) == (egfr == '')
        assert (label == 'severe-review') == (k == '6.5')
        assert (label == 'urgent-review') == (illness == 'yes' and k in ('5.5', '6.0'))
        assert result['trace'].count('select-disposition') == 1
        counts[k, label] += 1
    print('Verified', sum(counts.values()), 'synthetic combinations.')
    for (k, label), count in sorted(counts.items()):
        print(k, label, count)

if __name__ == '__main__':
    main()
