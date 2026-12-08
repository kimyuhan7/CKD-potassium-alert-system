"""Check fixtures, explanation invariants, and hand-labeled boundary pairs."""
import csv
from collections import Counter
import clips
from run import ROOT, environment, evaluate

def rows(name):
    with (ROOT / 'examples' / name).open(newline='') as stream:
        return list(csv.DictReader(stream))

def main():
    cases = rows('cases.csv')
    expected = {r['id']: r['label'] for r in rows('expected.csv')}
    assert len(cases) == len(expected) == len({r['id'] for r in cases})
    env = environment()
    covered = set()
    counts = Counter()
    for case in cases:
        result = evaluate(case)
        assert result['label'] == expected[case['id']], case
        covered.update(result['trace'])
        counts[result['label']] += 1
        assert result['trace'].count('select-disposition') == 1
        repeated = evaluate(case, clips.Strategy.BREADTH)
        for field in ('label', 'findings', 'candidates'):
            assert result[field] == repeated[field], (case, field)
        if case['specimen'] == 'hemolyzed':
            assert 'hemolysis' in result['findings']
        if case['reconciliation'] == 'partial':
            assert 'partial-list' in result['findings']
    assert covered == {rule.name for rule in env.rules()}
    print('Passed:', len(cases), 'cases;', len(covered), 'distinct rules fired.')
    print(dict(sorted(counts.items())))

if __name__ == '__main__':
    main()
