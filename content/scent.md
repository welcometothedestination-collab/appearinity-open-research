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

**Proposed study · No results yet.** The first phase uses simulated sensor readings. Each reading is a list of numbers standing in for intensities on different sensor channels. It carries no odor name, emotional word or cue to the desired action. A later study would need real sensors and independent checks on how well readings distinguish actual mixtures.

### Four conditions

- **A · Detection only.** The system identifies a signal by a neutral code and has no access to past episodes.
- **B · Recall.** It can retrieve an associated episode. Log the retrieval separately while keeping the action policy blind to it.
- **C · Memory guides action.** The same policy receives the retrieved episode and can choose to pause or continue.
- **D · Memory removed.** Start again from C’s saved state. Withhold the relevant association before retrieval, keeping the other memories available.

### How to run a comparison

1. Generate 100 independent sets of eight distinguishable signals. Within each set randomly assign four to each action. Create a paired history by reversing every assignment. Keep the agent version, prompt, tools and budget fixed.
2. Store the assignments only in an external memory. Use fresh contexts for every test. Shuffle the trials and hide the answer key from the agent. Record the retrieved episode ID, any change in the decision state and a forced choice before requesting any explanation. Reset the agent between trials so earlier test choices cannot become extra memories.
3. Present identical readings to both histories in all four conditions. Also test unseen variations with small, predefined changes to intensity. Score those separately to distinguish exact recall from generalization.
4. Repeat C after removing an unrelated memory instead. Compare with a lookup table using the nearest stored signal. Include a novel, unpaired signal to measure the tendency to pause without a learned association.

### What would count as a result?

For each signal, score one success only if **both** choices match their respective histories. A system that always pauses scores zero. Average the eight scores within each set. Our primary comparison is the mean difference between C and D across the 100 paired sets. Report a 95% bootstrap interval by resampling whole sets. Publish the seeds, signal generator, model settings, memory records and all choices, including failures.

We predict that C will score higher than D and that removing an unrelated memory will preserve the advantage. If the interval includes zero, the primary test is inconclusive. If D matches C consistently, check for leaked labels or hidden state. If removing any memory disrupts the task equally, the result gives weak support for a specific association.

## What the results could mean

An advantage for C would support the claim that access to a particular memory changes an action in this setup. A strong lookup table result would show how little machinery the task can require. A failed test would tell us about this design, with these signals and these agents.

## What we still cannot know

When I stop outside that kitchen, I can tell you that I miss someone. A machine could say the same thing. Even a perfect score leaves us with a question about the difference between changing direction and missing home.

## Open questions

What observation would make you take the machine’s report more seriously? Would you use the same test for a child, an animal and a machine? Which differences between them matter to your answer?
