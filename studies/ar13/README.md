# AR-13 · A synthetic test of memory and choice

This synthetic pilot implements phase one of [Can a machine remember a scent?](https://research.appearinity.com/scent#experiment). The original [proposal, version 1.0](https://github.com/welcometothedestination-collab/appearinity-open-research/blob/v1.1.0/content/scent.md), predates the pilot. No chemical sensor, human participant, large language model or real odor was used. AI assisted the design, programming and analysis. The results have not undergone external review.

[Run the full simulation online](https://research.appearinity.com/scent-lab) or [read the paper](https://research.appearinity.com/scent#results). The browser worker in public/ar13.js retrains the model, generates the sets and resamples the results locally. Its integer seed range is 0 to 999999999. The main browser export contains decisions and the closest retrieved signal. Python retains the full retrieval details. Floating-point weights can differ in the last digits across runtimes.

Open **run/report.html** in a browser. It works offline. Keep set 1 and signal 3 selected and compare C, D and U. Choose “Find a missed pair” for a failure. The viewer numbers sets and signals from 1. The files use zero-based indices.

## Reproduce

Run from this directory using standard Python 3.12. No packages or network needed. The default run writes to run/. Use another output directory to preserve the existing files.

    python3 verify.py
    python3 simulate.py --out rerun
    python3 simulate.py --seed 42001 --out alternative

The verification script rebuilds the default outputs in a temporary directory and checks agreement, intervention masks, paired scoring and the independent lookup baseline. The HTML viewer recalculates each choice using embedded data and the learned weights. All 35,000 browser choices were checked against Python in the reference run.

## Reference run

A success requires both histories to produce their assigned opposite choices. Each cell counts successes out of 800 pairs. This differs from accuracy on individual choices.

| Condition | Original | Small variation | Stress |
|---|---:|---:|---:|
| A · No memory | 0 | 0 | 0 |
| B · Hidden recall | 0 | 0 | 0 |
| C · Available memory | 800 | 791 | 666 |
| D · Target removed | 349 | 349 | 359 |
| U · Unrelated removed | 800 | 792 | 676 |
| L · Nearest stored signal | 800 | 791 | 666 |
| S · Shuffled associations | 396 | 392 | 415 |

The primary C minus D difference was **56.375 percentage points** for original signals. The 95% paired bootstrap interval was 52.000 to 60.625 points. We sampled 100 sets with replacement 10,000 times and took the 250th and 9,749th zero-based sorted values. This measures variability across synthetic sets conditional on a fixed trained model. Small variations gave a 55.25-point difference (51.125 to 59.375). The exploratory stress test gave 38.375 points (34.625 to 42.25).

C and L made identical choices in all 5,000 matched decisions including novel probes. In fact the fitted weight for the closest signal exceeds the sum of the absolute weights of the other two. With decreasing similarity and no bias, that mathematically guarantees the nearest signal wins. This task demonstrates memory-dependent behavior with no observed advantage from training over nearest lookup.

## Design and limitations

- Each set uses eight unique four-channel vectors plus one unpaired probe. Integer intensities start uniformly in [150, 850] with pairwise RMS distance at least 50 units. Variation adds independently sampled integers in [−100, 100] per channel. The extra stress condition uses [−250, 250]. Clip to [0, 1000]. These are arbitrary signal units with no calibration to a nose.
- Assign four actions of each kind randomly and reverse all eight for history −1. Retain the same inputs, removals and permutation across histories. A shared neutral detector records the closest original code without labels. An external memory retrieves up to three episodes by RMS distance. Masking removes an episode before retrieval. U removes a randomly selected other episode. S permutes assignments without conditioning on whether the permutation has fixed points.
- Train one logistic readout on 500 separate sets with independent random labels, one small variation per signal, eight shuffled passes of stochastic gradient descent and learning rate 0.04. Each input is an action sign times exp(−0.5 × (distance / 0.12)²), using normalized RMS distance. The readout starts at zero each trial. Positive scores pause, ties continue. No online updates. There are no prompts or tools.
- A and B have zero decision input by design. They always continue and achieve 50% individual accuracy but zero paired successes. After target removal, three of the remaining seven entries share its action. With nearest retrieval and balanced groups a pair can pass by chance about 42.86% of the time. Opposite histories are dependent. A 25% independent-guess baseline would be misleading.
- Novel probes have no assigned action or relevant memory to remove. In A and B there were zero pauses out of 200 decisions each. Each other condition produced 100 pauses. Reversing the labels forces this symmetry for a nonzero readout. It gives no evidence of novelty recognition.
- The study measures choices in a deliberately memory-dependent design. The weights, noise and additional controls are implementation choices for this pilot. It does not establish subjective experience, model human emotion or demonstrate physical scent transfer.

## Files

- run/memories.json records each set seed, vectors, assignments for history +1, interventions and probes. Reverse the signs for history −1.
- run/choices.csv records shuffled decisions, scores, retrieved IDs, signed strengths and evaluation labels. The direct lookup has no logit. New probes have no target.
- run/sets.csv records paired success counts out of eight and the C minus D difference per set.
- run/summary.json records the training, test order and bootstrap settings, learned weights, scores and intervals.

Code follows the repository MIT license. Original research text and generated data are CC BY 4.0. See the included license and rights files in the ZIP.
