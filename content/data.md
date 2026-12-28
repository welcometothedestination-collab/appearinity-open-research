# Data and code

Each release includes the files behind the published calculations. The four studies below use generated examples. They contain no customer conversations, production logs or telescope observations.

## AR-11 · Checkout fault detection

[Read the methods and results](/handoff). The CSV contains 210 rows. Each row is one threshold, fee and implementation. The six binary columns indicate whether each check passed. The reference implementation is labeled control.

[Python script](/data/handoff.py) · [Trial data (CSV)](/data/handoff.csv)

## AR-12 · Signal recovery

[Read the simulation](/transit). Each row records a noise proxy, estimator, number of trials per class, fitted threshold, false alarms and recoveries. The one-dimensional signal is in arbitrary units. Each comparison uses paired draws.

[Python script](/data/transit.py) · [Simulation summary (CSV)](/data/transit.csv)

## AR-13 · Sensory memory and choice {#ar13}

[Run the browser experiment](/scent-lab) or [read the results](/scent#results). A trained model and a nearest lookup made the same choices on 5,000 matched inputs. The complete log covers seven conditions and 35,000 decisions.

[Python, data and offline viewer (ZIP)](/data/ar13.zip) · [Choices (CSV)](/data/ar13-choices.csv) · [Set scores (CSV)](/data/ar13-sets.csv) · [Results (JSON)](/data/ar13-summary.json) · [Memories (JSON)](/data/ar13-memories.json) · [Source and methods](REPO/tree/v1.2.0/studies/ar13)

Extract the ZIP and run the following commands in that directory using Python 3.12. The first checks the reference run. The second generates a separate run with a different seed. Open the resulting report.html file in a browser.

    python3 verify.py
    python3 simulate.py --seed 42001 --out alternative

Use seed 13001 for the published run. The browser numbers sets and signals from 1. The CSV starts at 0. The browser export contains the choices and closest memory. The Python log also contains all retrieved IDs, signed strengths and decision scores.

## AR-14 · When memories matter {#ar14}

[Run all three phases](/memory-lab) · [Read the paper](/memory) · [Source and methods](REPO/tree/v1.3.0/studies/ar14)

[Download the complete ZIP](/data/ar14.zip) for the offline dashboard, code, fitted weights, two compressed trial logs and verification script. Each seed covers 64 simulated environments and 5,349,888 decisions. The logs record binary choices grouped by test condition. The rates below are percentages.

- **Seed 14001** · [Rates (CSV)](/data/ar14-run-rates.csv) · [Fits and intervals (JSON)](/data/ar14-run-summary.json)
- **Seed 70421** · [Rates (CSV)](/data/ar14-replication-rates.csv) · [Fits and intervals (JSON)](/data/ar14-replication-summary.json)

Open AR14.html from the extracted folder for an offline run. To recreate and check both logs, use Node.js and Python 3.12 in that folder. No extra packages are required.

    node run.js 14001 first
    node run.js 70421 second
    python3 verify.py run replication first second

## Physics models

[Open the interactive experiments](/experiments) or [download the Python models](/models.py). Compare clocks on a relativistic journey, calculate a hypothetical reply time and estimate the age of the universe at a chosen redshift. Assumptions and derivations are in the [field guide](/guide).

## Run the studies locally

Save the scripts in an empty directory. Python 3.11 and its standard library are sufficient. The first two commands write CSV files next to the scripts, replacing any files with the same names. Save the published CSVs in a separate directory if you want to compare them.

    python3 handoff.py
    python3 transit.py
    python3 models.py

Check file integrity with the [SHA-256 manifest](/checksums.txt). For an exact version, download the [source release](REPO/releases/tag/v1.3.0). [Report a replication](/contribute) with your software version and output.
