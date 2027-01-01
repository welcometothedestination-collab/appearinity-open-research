# Appearinity Open Research

[Research library](https://research.appearinity.com/#research) · [Debates](https://research.appearinity.com/debates) · [Data](https://research.appearinity.com/data) · [RSS](https://research.appearinity.com/feed.xml)

Source, papers and reproducible studies for the free research publication of Appearinity Private Limited. The first edition covers AI systems, cognition, fundamental physics and astronomy. These AI-assisted working drafts have not undergone independent peer review.

## Open call for independent review

We invite reports on the controls, statistical analysis and interpretation of AR-13 and AR-14. Read the [review questions and independence criteria](https://research.appearinity.com/review), [file a public report](https://github.com/welcometothedestination-collab/appearinity-open-research/issues/new?template=academic-review.md) or email contact@appearinity.com. Both studies remain working drafts.

## Full-text archive

[Search the archive](https://research.appearinity.com/archive) · [Plain text](https://research.appearinity.com/full-text.txt) · [JSON](https://research.appearinity.com/full-text.json)

The archive includes the field guide, every paper and the edited discussions. Each record links to the published text. The JSON file includes direct PDF and BibTeX links for publications. The archive is generated from public pages, with reading questions maintained in content/questions.json. Use the linked HTML editions for interactive figures.

## AR-P02 · Is there a final why?

[Read the featured essay](https://research.appearinity.com/final-why) · [Source](content/final-why.md) · [PDF](public/papers/final-why.pdf) · [Debate D-06](https://research.appearinity.com/debates#final-why)

A library lamp leads to four different kinds of explanation. The essay explores the search for a foundation, meaning and consciousness, and the founder’s reflections on the Creator and the Qur’an.

## AR-P01 · Could there be nothing?

[Read the first philosophy essay](https://research.appearinity.com/nothingness) · [Source](content/nothingness.md) · [PDF](public/papers/nothingness.pdf) · [Debate D-05](https://research.appearinity.com/debates#absence)

Follow a five-step thought experiment from an empty hotel to the proposed absence of everything. The essay distinguishes the impossibility of giving testimony from the question of whether anything must exist. The interactive illustration is a reading aid and reports no empirical result.

## From existence to artificial experience

[Follow the seven questions](https://research.appearinity.com/journey) from the wall thought experiment to [AR-13](content/scent.md), a synthetic test of how sensory associations affect an agent’s choices. [Run it in your browser](https://research.appearinity.com/scent-lab) or [inspect the code, 35,000 decisions and results](studies/ar13). [D-04](https://research.appearinity.com/debates#feeling) invites competing criteria for attributing experience.

## AR-14 · When memories matter

[Read the study](https://research.appearinity.com/memory) · [Run all three phases](https://research.appearinity.com/memory-lab) · [Download the offline package](https://research.appearinity.com/data/ar14.zip)

[AR-14 source, methods and logs](studies/ar14) cover two synthetic runs with 5,349,888 decisions each. Open studies/ar14/AR14.html offline or run the following from the repository root with Node.js and Python.

    node studies/ar14/run.js 14001 /tmp/ar14-check
    python3 studies/ar14/verify.py studies/ar14/run studies/ar14/replication /tmp/ar14-check

## Reproduce the other computational studies

Use Python 3.12 for the reference environment. The studies run offline and use only the standard library. Run from a fresh copy because the scripts regenerate their matching CSVs.

```sh
python3 studies/ar13/verify.py
python3 public/data/handoff.py
python3 public/data/transit.py
python3 public/models.py
cd public
sha256sum --check checksums.txt
```

- [AR-11](content/handoff.md) evaluates checks for a checkout specification using deliberately faulty programs. [210 rows](public/data/handoff.csv) include correct controls. No live AI model or customer data was used.
- [AR-12](content/transit.md) compares signal recovery with different noise estimates. [Counts and cutoffs](public/data/transit.csv) come from synthetic draws. No astronomical observation or discovery is claimed.

## Build and test

The checked-in static publication is in public/. Source articles and figures are in content/. The following steps rebuild the HTML, social cards and PDF editions and exercise the site in a browser.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python build.py
python render.py
python test.py
python preview.py
```

Open http://127.0.0.1:8000/ for a local preview. The renderer uses Google Chrome if installed and otherwise uses Playwright Chromium. Set CHROME_PATH to select a specific browser. PDF metadata and raster output may differ across systems. The source data can be checked independently.

## Cite and contribute

Each paper links to its PDF, BibTeX record and disclosure. Find the corresponding files in [public/papers](public/papers). See [CONTRIBUTING.md](CONTRIBUTING.md) to report a correction, respond to a debate, replicate a result or propose a new study. Only reviewed publication snapshots are released here. Production credentials and deployment history are kept separate.

Original code is [MIT licensed](LICENSE). Original publication text, illustrations and generated study data are CC BY 4.0. Read [RIGHTS.md](RIGHTS.md) for exclusions and third-party license details.
