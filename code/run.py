"""Run the classroom CKD alert on one synthetic snapshot per CSV row."""
import argparse
import csv
import json
import math
from pathlib import Path

import clips

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('id', 'potassium', 'egfr', 'illness', 'specimen', 'reconciliation', 'medications')
DRUGS = {'acei', 'arb', 'k-sparing', 'k-supplement'}
MESSAGES = {
    'severe-review': 'Severe measured potassium. Seek immediate clinical assessment.',
    'urgent-review': 'Elevated potassium with acute illness. Seek urgent clinical assessment.',
    'priority-review': 'Moderately elevated potassium. Prioritize clinical review.',
    'elevated-review': 'Mildly elevated potassium. Review the result and clinical context.',
    'verify-specimen': 'Hemolysis reported. Verify the potassium measurement.',
    'missing-result': 'Current potassium unavailable. Review the laboratory record.',
    'monitoring-review': 'Low eGFR and combined exposures. Review potassium monitoring.',
    'no-k-alert': 'No hyperkalemia alert under the project rules.',
}

def numeric(value):
    if value == '':
        return clips.Symbol('unknown')
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError('numeric measurements must be positive and finite')
    return number

def choice(value, choices):
    if value not in choices:
        raise ValueError(f'{value!r} must be one of {sorted(choices)}')
    return clips.Symbol(value)

def add_snapshot(env, row):
    medications = sorted(set(row['medications'].split()))
    specimen = choice(row['specimen'], {'unknown', 'hemolyzed', 'clear'})
    if not row['potassium'] and specimen != 'unknown':
        raise ValueError('missing potassium requires unknown specimen quality')
    env.find_template('snapshot').assert_fact(
        potassium=numeric(row['potassium']), egfr=numeric(row['egfr']),
        illness=choice(row['illness'], {'yes', 'no', 'unknown'}),
        specimen=specimen, reconciliation=choice(row['reconciliation'], {'partial', 'complete'}),
        medications=tuple(choice(m, DRUGS) for m in medications))


def evaluate(row, strategy=clips.Strategy.DEPTH):
    env = environment()
    env.reset()
    env.strategy = strategy
    add_snapshot(env, row)

    # Run one rule at a time so we can show how the decision was reached.
    trace = []
    activation = next(env.activations(), None)
    while activation is not None:
        trace.append(activation.name)
        env.run(1)
        activation = next(env.activations(), None)

    findings = []
    candidates = []
    decisions = []
    for fact in env.facts():
        if fact.template.name == "finding":
            findings.append(str(fact["name"]))
        elif fact.template.name == "candidate":
            candidates.append((fact["rank"], str(fact["label"])))
        elif fact.template.name == "decision":
            decisions.append(str(fact["label"]))

    if len(decisions) != 1:
        raise RuntimeError(f"Expected one decision for {row['id']}, got {decisions}")
    label = decisions[0]
    return {
        "id": row["id"],
        "label": label,
        "message": MESSAGES[label],
        "findings": sorted(findings),
        "candidates": [name for rank, name in sorted(candidates)],
        "trace": trace,
    }

def environment():
    env = clips.Environment()
    env.load(str(ROOT / 'code' / 'knowledge.clp'))
    return env

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--id', help='show one case')
    args = parser.parse_args()
    seen = set()
    with args.csv.open(newline='') as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            parser.error('expected columns ' + ','.join(FIELDS))
        for row in reader:
            case = row['id']
            if not case or case in seen or None in row or None in row.values():
                parser.error(f'invalid row or duplicate identifier near {case!r}')
            seen.add(case)
            if args.id is None or args.id == case:
                try:
                    print(json.dumps(evaluate(row)))
                except ValueError as exc:
                    parser.error(f'{case}: {exc}')
    if args.id and args.id not in seen:
        parser.error('unknown case ID')

if __name__ == '__main__':
    main()
