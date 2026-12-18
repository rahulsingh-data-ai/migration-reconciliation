# Migration reconciliation

Two transaction extracts each contain four rows and total 2,600 cents. A migration check based on either figure would pass. Comparing transactions by ID reveals a duplicate, a missing transaction, and a payment assigned to the wrong account.

## Run the comparison

From this directory, run with Python 3.9 or later. All data is synthetic. Python's standard library supplies SQLite and the CSV reader.

```sh
python3 reconcile.py
python3 -m unittest -v
```

The JSON report includes both control totals and the following exceptions.

| Transaction | Finding | Target copies |
| --- | --- | ---: |
| TX-102 | Duplicate in target | 2 |
| TX-103 | Missing in target | 0 |
| TX-104 | Account changed | 1 |

## Design

`data/source.csv` is the reference snapshot. Its transaction ID must be unique. The target staging table permits duplicates so the comparison can report them. [The SQL query](discrepancies.sql) checks key coverage and multiplicity, then compares amounts and account assignments for one-to-one matches. Signed integer cents preserve exact totals for payments and reversals.

To use another pair of same-currency extracts, keep the sample headers and pass `--source source.csv --target target.csv`. Add `--fail-on-difference` to return exit status 1 when discrepancies exist. Both snapshots must represent the same cutoff time. Each run rebuilds disposable staging tables in memory.
