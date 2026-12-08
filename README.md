# Hyperkalemia review in chronic kidney disease

A CLIPS course project that assigns one potassium review message to each synthetic CKD case.

## Start with the notebook

Open Kim_CKD_Project.ipynb in Jupyter or Colab and run the cells from the top. The notebook contains the rules and all 24 example cases.

## Reproduce the demonstration from the command line

From the directory containing this README, use Python 3.12 and run the following commands in a virtual environment. The only direct dependency is clipspy, which provides the CLIPS engine.

    python -m pip install -r requirements.txt
    python code/run.py examples/cases.csv --id C10
    python code/run.py examples/cases.csv
    python code/check.py
    python code/compare.py
    python code/sweep.py

The full run prints one JSON object per row. The saved run is in examples/results.jsonl. Each record contains the primary label and message, all derived findings, candidates ordered from lowest to highest rank, and the actual firing sequence. Depth and breadth agenda strategies can order equally eligible rules differently. The check.py script compares findings, candidates, and decisions under both strategies.

## Files

| Path | Contents |
| --- | --- |
| code/knowledge.clp | Templates and 28 production rules |
| code/run.py | Validated CSV input, CLIPS execution, JSON output |
| code/check.py | Verification against the 24 expected labels, explanation checks, coverage, and agenda-strategy comparison |
| code/compare.py | Potassium-only comparator and case-level differences |
| code/sweep.py | 648 synthetic combinations with checks on selection and preserved findings |
| examples/cases.csv, examples/expected.csv | Synthetic inputs and independently stored project expectations |
| examples/results.jsonl | Output of the full 24-case demonstration |

## Run a new synthetic case

Copy examples/cases.csv and edit its rows, preserving the header. Use a unique nonempty ID. Potassium is in mmol/L and eGFR is in mL/min/1.73 m². A blank numeric field means unavailable. Both measurements, when present, must be positive and finite. The parser assumes the stated units.

Use yes, no, or unknown for illness. Use clear, hemolyzed, or unknown for specimen. A missing potassium result requires unknown specimen status. Use complete or partial for reconciliation. List any recorded drug classes separated by spaces, using acei, arb, k-sparing, and k-supplement. Leave medications blank when none of the supported classes are recorded. A partial list can contain any number of known classes. Invoke the runner with your CSV path as its first argument.

## Expected verification results

All 24 fixtures should match, with all 28 rules exercised. The potassium-only comparator should agree on 18/24. The sweep should report 648 verified combinations. The checks use Python assertions and should be run without the optimization flag.

