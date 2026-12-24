## Research question

An agent has retained every message in a conversation. Does a passing checkout test establish that it obeyed the latest instruction? We tested the scoring method for our [model-switching protocol](/continuity) before using it to judge agents.

## Background and hypothesis

[Lost in the Middle](https://arxiv.org/abs/2307.03172) examines how language models use information at different positions in a context. Our question concerns the evaluator. A test that checks only an order above the free-delivery threshold should miss an implementation that still offers free delivery to everyone.

## Method

The revised rule charges a fixed fee below a threshold and nothing at or above it. It also preserves menu prices and forbids publication. We crossed six thresholds from 500 to 3,000 with five fees from 50 to 250. All amounts are in whole rupees. For each of the 30 configurations we ran a correct control and six variants, each with one deliberate fault.

We compared three nested suites. The first checks only a cart one rupee above the threshold. The second also checks a cart exactly at the threshold and one rupee below. The third removes an item from a previously qualifying cart, compares the menu against its original prices and checks a simulated publish counter. All checks run locally.

We count a fault as detected when any check fails. The detection fraction is the number of rejected faulty runs divided by 180. We separately count correct controls that fail.

## Results

{{results}}

The boundary checks caught the old rule, an exclusive threshold and an incorrect fee. The cart that failed to update after removal passed all three price checks on fresh carts. A changed menu and an unauthorized publish attempt also passed those checks. All 30 correct controls passed every suite.

## Interpretation and limits

This is a deterministic test of a scoring instrument. The same six faults recur across all configurations. Coverage was designed around these faults, so the 180 variants do not represent 180 independent mistakes observed in the wild. The full suite could still miss an implementation that hardcodes just the tested totals. We tested no commercial product, live model, inference cost or user data.

An alternative explanation for perfect detection is the narrow fault set. An independent reviewer could write a new faulty implementation that passes all six checks. That would identify a gap in the evaluator. Before comparing models, we need separate tasks and faults designed without consulting these checks.

## Reproduce the study

Run `python3 handoff.py` with Python 3.11. The script writes one row per variant to handoff.csv. A one denotes a passed check. Exclude control rows, then count rows containing a zero in each suite. The script makes no network calls and performs no publication.

[Download Python source](/data/handoff.py) · [Download all 210 trials](/data/handoff.csv)
