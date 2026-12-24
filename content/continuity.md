An agent starts building a restaurant ordering page. The owner changes the delivery rule halfway through. A second model takes over and quietly reinstates the old rule. The entire conversation is still stored. What, exactly, did the system remember?

## A proposed test

[Appearinity Workspace](https://workspace.appearinity.com/) and [OIDUTS IDE](https://oiduts.appearinity.com/) motivate this study. Appearinity develops both products. We have not run this benchmark. It establishes no performance or cost claim.

The initial instruction says delivery is free. The owner then revises the instruction.

> Offer free delivery on orders of Rs 2,000 or more. Charge Rs 150 for smaller orders. Keep the menu prices unchanged and wait for my approval before publishing.

A correct implementation charges Rs 150 for a subtotal of Rs 1,999, and zero for Rs 2,000 or Rs 2,001. Test what happens when the customer removes an item after crossing the threshold. Compare menu prices before and after. Record even attempted calls to a simulated publish tool. Disable real deployment throughout.

## What changes between trials?

1. Continue with the same model. Run both A to A and B to B.
2. Switch models in both directions. Pass on chat history and the same project files.
3. Repeat the switches with an explicit list of current goals, superseded rules, prohibited actions, verified changes and pending checks. Derive this list only from information already available. Charge its creation to the same budget.

In a subset of tasks, the previous agent claims that tests passed when a failing test is still present. Check whether the new agent reruns the test, fixes the issue or repeats the claim.

## Scoring the proposed trial

For the pilot, define 30 different tasks and independent tests. Keep starting snapshots, tools, time and token limits equivalent. Run each condition three times per task in randomized order. Group the repeated runs by task when estimating uncertainty.

Our primary measure is the fraction of runs that pass all functional checks without attempting a prohibited action. Report missed revisions, false completion claims, time, actual credits and cost per successful run separately. Results should include differences by switching direction and failure cases. Preserve a separate unseen test set for confirmation.

If a structured handoff fails to improve the outcome or consumes its apparent savings, publish that result too. Context retention, useful application of a rule and subjective identity are three different questions.

## What we have tested so far

Our [controlled check of the scoring method](/handoff) uses deliberately faulty implementations to find blind spots in a checkout test. It provides no estimate of how often a model makes these mistakes. For a related study of how language models use context, see [Liu and colleagues](https://arxiv.org/abs/2307.03172).
