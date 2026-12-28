## The smell of home {#home}

**Founder’s perspective.** Imagine walking past a kitchen and suddenly stopping. Someone is cooking something that smells exactly like the food your mother used to make.

You were on your way somewhere. You had no plans to think about your childhood. Yet here you are, remembering which chair you used to sit in and how her voice sounded from the next room.

Now imagine a machine passing the same kitchen. It detects the familiar mixture, retrieves a memory and pauses. Its internal state changes. A moment later, it changes direction. I want to know what made it stop. I also want to know why I am so sure I understand what happened inside one of us.

*Adapted from a discussion with [Muqarrab Ali](/muqarrab-ali), founder of Appearinity.*

## What travels when we send a smell?

A camera can send a picture of the dish. A microphone can pick up the sound of oil sizzling. What would have to cross the network for someone far away to smell the cooking?

**Company demonstration.** In its [October 2024 account of scent reconstruction](https://www.osmo.ai/blog/update-scent-teleportation-we-did-it), Osmo describes sampling the air around a fruit, analyzing the chemicals in it and estimating a formula. Equipment at the receiving end can use a formula to make a new mixture. The network carries information. The molecules that reach the second person’s nose come from the mixture prepared there.

Osmo reports that some compounds are difficult to detect or reproduce. A successful recreation would still leave a personal question. Would the same smell bring back the same kitchen for two different people?

## Detection and experience

**Scientific evidence.** In [a study of autobiographical memory](https://pubmed.ncbi.nlm.nih.gov/11868193/), participants first recalled an event using a verbal label. They rated the memory as more emotional in the presence of a related odor than with a picture or the label. The order matters. Researchers were measuring how a cue affected a memory that had already been recalled.

An instrument can identify a chemical. A person can recognize a meal. Someone else can remember a particular evening. Each claim needs different evidence.

## When a machine has a past

Give two copies of the same agent different histories. In one, a particular signal has meant “pause.” In the other, the same signal has meant “keep going.” Remove all instructions about that particular signal from the current task. Now present it again.

**Open hypothesis.** If the agent uses a stored association to guide its choice, changing that association should change the choice in a predictable direction. A program with a simple lookup table might do just as well. That possibility is worth testing alongside a more complex agent.

## The experiment {#experiment}

**Synthetic pilot · Completed.** [Run the experiment in your browser](/scent-lab) or [download the Python package](/data/ar13.zip). Seed 13001 reproduces the reference run. The [original proposal](REPO/blob/v1.1.0/content/scent.md) describes the question before we ran the simulation.

Imagine four dials, each numbered from 0 to 1,000. A signal is just four readings. We gave it no odor name or emotional meaning. No chemicals, people, physical sensors or language models took part.

### How the model learns

We trained a small logistic model on 500 sets of eight signals. Each stored signal had a randomly assigned action. For a new input, the model retrieved the three closest signals. Each contributed a positive value for pause or a negative value for continue. The closer the signal, the larger its contribution in magnitude. The model learned how much weight to give each rank. A positive total meant pause. A zero or negative total meant continue.

For testing, we generated 100 fresh sets of eight signals. We assigned four to each action, then made a second history with every assignment reversed. We tested the same inputs in both histories, shuffled the trials and reset the decision state each time. **A pair passes only if both choices match their assigned actions.** That gives 800 pairs per condition for each level of variation.

### Four conditions and three checks

- **A · Detection only.** Identify the signal without access to the stored associations.
- **B · Recall hidden.** Retrieve memories but keep their values out of the decision.
- **C · Memory visible.** Let the model use the three closest memories.
- **D · Target removed.** Remove the association for the tested signal before retrieval.
- **U · Unrelated removed.** Remove one of the other seven memories instead.
- **L · Nearest lookup.** Use the action of the closest stored signal directly.
- **S · Shuffled associations.** Randomly rearrange the labels while keeping the original answer key.

We also tested small changes of up to 100 units per channel and an exploratory stress test of up to 250. We clipped readings to the dial range. The stress test and shuffled labels extend the original proposal. Each set also included one unfamiliar signal with no assigned action. Across all tests we recorded 35,000 individual decisions.

## Results {#results}

For the original signals, the model passed **800 of 800 pairs with the relevant memory and 349 of 800 without it**. Removing an unrelated memory preserved all 800 successes. The difference between C and D was 56.375 percentage points, with a 95% bootstrap interval from 52 to 60.625 points. We resampled whole sets 10,000 times. The interval reflects variation across synthetic sets with the fitted model held fixed.

| Condition | Original | ±100 | ±250 |
| --- | ---: | ---: | ---: |
| A · Detection only | 0 | 0 | 0 |
| B · Recall hidden | 0 | 0 | 0 |
| C · Memory visible | 800 | 791 | 666 |
| D · Target removed | 349 | 349 | 359 |
| U · Unrelated removed | 800 | 792 | 676 |
| L · Nearest lookup | 800 | 791 | 666 |
| S · Shuffled labels | 396 | 392 | 415 |

Every cell counts successful pairs out of 800. The C minus D difference was 55.25 points for small changes (95% interval 51.125 to 59.375) and 38.375 points under stress (34.625 to 42.25).

### Why did some pairs pass without the right memory?

In A and B the model always continued. One individual decision in every pair was correct, giving zero complete pairs. In D, three of the seven remaining memories shared the target action. A nearest match could therefore succeed about three times in seven by chance. The two histories are opposites, so their successes are linked.

On the 200 unfamiliar inputs, A and B never paused. Each other condition paused 100 times. Reversing the signs of the memories reverses a nonzero decision score. The resulting symmetry tells us little about whether the system recognized a new signal.

### What the simple lookup revealed

The lookup and trained model agreed on **all 5,000 matched choices**, including unfamiliar signals. The learned weight for the closest signal was about 6.67, greater than the other two weights combined (3.45 and 0.01). Because the closest signal also has the strongest similarity, it always decides the sign of the score in this run.

Access to a memory changed decisions in a system designed to use memory. A simple rule explains the result. Testing real mixtures would require physical sensors and evidence that their readings reliably distinguish the mixtures.

[Inspect a missed pair](/scent-lab) · [Get the data and settings](/data#ar13) · [Read the implementation notes](REPO/tree/v1.2.0/studies/ar13)

## What we still cannot know

When I stop outside that kitchen, I can tell you that I miss someone. A machine could say the same thing. Even a perfect score leaves us with a question about the difference between changing direction and missing home.

## Open questions

What observation would make you take the machine’s report more seriously? Would you use the same test for a child, an animal and a machine? Which differences between them matter to your answer?
