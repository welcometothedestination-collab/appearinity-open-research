# Data and code

Each release includes the files behind the published calculations. The two studies below use generated examples. They contain no customer conversations, production logs or telescope observations.

## AR-11 · Checkout fault detection

[Read the methods and results](/handoff). The CSV contains 210 rows. Each row is one threshold, fee and implementation. The six binary columns indicate whether each check passed. The reference implementation is labeled control.

[Python script](/data/handoff.py) · [Trial data (CSV)](/data/handoff.csv)

## AR-12 · Signal recovery

[Read the simulation](/transit). Each row records a noise proxy, estimator, number of trials per class, fitted threshold, false alarms and recoveries. The one-dimensional signal is in arbitrary units. Each comparison uses paired draws.

[Python script](/data/transit.py) · [Simulation summary (CSV)](/data/transit.csv)

## Physics models

[Open the interactive experiments](/experiments) or [download the Python models](/models.py). Compare clocks on a relativistic journey, calculate a hypothetical reply time and estimate the age of the universe at a chosen redshift. Assumptions and derivations are in the [field guide](/guide).

## Run the studies locally

Save the scripts in an empty directory. Python 3.11 and its standard library are sufficient. The first two commands write CSV files next to the scripts, replacing any files with the same names. Save the published CSVs in a separate directory if you want to compare them.

    python3 handoff.py
    python3 transit.py
    python3 models.py

Check file integrity with the [SHA-256 manifest](/checksums.txt). For an exact version, download the [source release](REPO/releases/tag/v1.0.0). [Report a replication](/contribute) with your software version and output.
