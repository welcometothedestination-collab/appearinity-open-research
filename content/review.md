# Independent review

We invite researchers to examine a claim, rerun an analysis or challenge an interpretation. A focused report on one result is welcome. The studies below use simulated inputs and small computational models.

**Review status as of 1 January 2027.** Both studies are open for review. No independent report has been accepted. The authors’ own checks are listed separately below.

## AR-13 · Can a machine remember a scent? {#ar13}

**Version 1.1 · Associative memory and model evaluation**

Two simulated histories assign opposite actions to the same input. A pair succeeds only when both actions are correct. Removing the relevant association reduced the score from 800 to 349 pairs out of 800. A nearest-neighbour rule matched the trained model.

1. Can you reproduce the result using the decision log and your own scoring code? Explain the appropriate chance comparison after removing one of eight associations.
2. Does the dominance of the closest signal explain the agreement with lookup? Try to find a case that breaks it, accounting for ties and numerical precision.
3. Does the study draw an appropriate boundary between artificial signals, physical odours and subjective experience?

[Paper](/scent) · [PDF](/scent.pdf) · [Methods and logs](/data/ar13.zip) · [Run online](/scent-lab) · [Review AR-13](REPO/issues/new?template=academic-review.md&title=Review%20AR-13%20v1.1)

## AR-14 · When memories matter {#ar14}

**Version 1.0 · Computational learning and decision-making**

The model allocates memory slots, learns which cues to act on and trades past associations against current rewards. Across two runs we varied the seed while retaining the same design.

1. How much of each result follows from the way the simulated environment assigns usefulness? Suggest a control that could separate the effect of a tag from the training objective.
2. Recalculate the matched differences using the 64 environments in each run. Do the uncertainty estimates use the right unit of analysis?
3. In phase B, compare the positive and negative conditions before and after shuffling. In phase C, check whether a change of context can explain the preference. Which claims about emotion, if any, would these comparisons support?

[Paper](/memory) · [PDF](/memory.pdf) · [Methods and logs](/data/ar14.zip) · [Run online](/memory-lab) · [Review AR-14](REPO/issues/new?template=academic-review.md&title=Review%20AR-14%20v1.0)

## Review an argument

For [Could there be nothing?](/nothingness#truthmakers), test the assumption that every true statement of absence needs something to make it true. For [Is there a final why?](/final-why#reason), give a case in which a second question exposes a missing premise. Distinguish logical objections from disagreements about theology. Reviews of other [publications](/archive) are also welcome.

## Send a report

Use the [public review form on GitHub](REPO/issues/new?template=academic-review.md) or email [contact@appearinity.com](mailto:contact@appearinity.com) for private correspondence. Include the work and version, your relevant expertise, any relationship with the authors or company, what you checked, the evidence for your findings and the changes you recommend. Disclose any AI assistance. Do not put private contact details or confidential material in a public issue.

## How we assess independence

The editors check expertise, identity and conflicts before describing a report as independent. Authors, Appearinity staff and people involved in designing or funding the study may contribute comments but cannot independently review their own work. Reviewers should disclose close collaborations and financial interests. An editor with a relevant conflict should recuse themselves.

We welcome negative results. With permission, we will link the dated report, the exact version examined, a response and any corrections in the [publication history](/updates). A public comment or a successful rerun alone cannot establish peer review. Appearinity publishes this collection and develops commercial AI tools.

## Internal checks

On 1 January 2027, we extracted the published packages and reran the AR-13 verification script and both AR-14 seeds (14001 and 70421). The AR-13 replay checked 35,000 decisions. For AR-14, the rate tables, summaries and decompressed trial logs matched the archived outputs for both seeds. These checks test reproducibility under the published assumptions. An outside reviewer can challenge those assumptions or write a separate implementation.

[Reproduction instructions](/data) · [Versioned source](REPO/tree/v1.6.0/studies) · [File checksums](/checksums.txt)
