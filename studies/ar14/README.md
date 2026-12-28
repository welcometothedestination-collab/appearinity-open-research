# AR-14 · When memories matter

[Interactive experiment](https://research.appearinity.com/memory-lab) · [Research paper](https://research.appearinity.com/memory) · [Offline ZIP and logs](https://research.appearinity.com/data/ar14.zip)

Simulation study for Appearinity Research. AI-assisted, exploratory and not externally reviewed. This is a controlled test of small statistical policies. No human data, real odors, language models, commercial agents or physical robots are involved.

## Run it

Open **AR14.html** in a modern browser. It contains the engine and original results. Choose a phase, open a comparison and vary the observation count, cost or group. Enter 70421 and select **Run all phases** for the second run. Training takes place in a local web worker. No installation, external service or login is needed. Each run exports a table and a JSON record of fits, estimates and intervals. For compressed decision logs use the command line.

Using Node.js (tested on 26.13.1) and Python 3.12 with no extra libraries, from the extracted folder:

    node run.js 14001 repeat
    node run.js 70421 another
    python3 verify.py run replication repeat another
    python3 build.py

The default output of run.js is run/. Choose a separate folder to preserve the reference files. build.py embeds the current engine and both saved summaries in the dashboard. The engine is shared by the browser and Node.js. Verification in Python independently recounts the archived choices, verifies controls and computes the paired estimates. It does not reimplement the model.

## Main observations

Each run uses 64 seeded training worlds. The following differences are in percentage points. Intervals are 95% paired percentile bootstrap intervals conditional on this simulator, based on 5,000 resamples of whole worlds. They measure variation across synthetic worlds. These are exploratory comparisons with no adjustment for multiple testing.

| Contrast | Seed 14001 | 95% interval | Seed 70421 |
|---|---:|---:|---:|
| A · Positive retention, F minus C, 1,000 arrivals | +16.05 | +15.13 to +17.02 | +15.56 |
| A · Neutral retention, F minus C, 1,000 arrivals | −3.98 | −4.20 to −3.77 | −3.91 |
| A · Interruptions for intense vs mild cues, F | +13.78 | +13.24 to +14.27 | +13.90 |
| A · Correct by deadline, F minus C | +1.27 | +1.14 to +1.41 | +1.41 |
| B · Approach with positive vs negative tags, equal payoffs, F | +53.49 | +51.78 to +55.15 | +54.15 |
| B · Same comparison, shuffled tags, G | +0.12 | −2.17 to +2.49 | −0.24 |
| B · Help association vs plain, five-point cost, F | +27.56 | +25.95 to +29.13 | +28.52 |
| C · Favoring 80 over 100, F minus C | +46.75 | +44.80 to +48.71 | +47.61 |
| C · Positive vs negative context, linked training | +52.67 | +49.33 to +55.76 | +50.86 |
| C · Same comparison, independent training | +0.18 | −0.23 to +0.60 | +0.24 |

The strong tag effect is a conditional result. The training process deliberately makes tags informative. The simulator chooses a memory budget, a time scale and a rule for combining current utility with learned evidence. No rule says a negative tag must cause avoidance, but these design choices influence the size and direction of the effects. A simple learned association is sufficient to produce the behavior. The experiment cannot resolve whether any machine feels.

## Training and controls

Each world has an independent pseudorandom stream derived from the master seed plus 1009 times the world index. Offsets 1 and 2 drive memory tests and behavior tests. Each fit uses 24,000 examples of each learning task with online logistic updates and a decreasing step size. Test cases never update those weights. Matched policies use common stimuli and common random draws. The models are intentionally small.

- **A** has no retained episode or historical evidence. **B** uses uniform retention and average reward history. **C** learns from a reward cue alone. **D** adds a valence feature. **E** adds intensity. **F** adds personal relevance. **G** reuses F with reassigned tags. For task A the tag tuple is permuted across 1,000 episodes. In paired action probes we randomly exchange the two valences, using the same exchange for both sides. The neutral and unexpected location probes carry zero signed tags and are identical to this policy.
- **Retention and interruption.** Four binary cues in training agree with a hidden usefulness label with probabilities 0.62, 0.72, 0.68 and 0.66 respectively. They represent reward signal, presence of valence regardless of sign, intensity and relevance. In the test, each block contains 800 neutral and 100 each positive and negative memories with balanced intensity and relevance. The reward cue is randomly assigned. The 512 smallest exponential race keys win slots, where the key is a random exponential draw divided by predicted usefulness. At 100, 1,000 and 10,000 arrivals each initial cue is probed once. If retained, its inspection probability equals predicted usefulness. The same probe draws are reused across delays. Interruption captures attention in a simplified way.
- **Toy deadline.** At 1,000 arrivals each probe coincides with a ten-tick task with a uniform budget of 10 to 14 ticks. Inspection costs two ticks and supplies a correction if needed. The chance of needing a correction is logistic(−2.5 + 1.4 × presence + 0.6 × intensity + 0.6 × relevance), with the last two features coded ±1. The workload is designed to reward some inspections. Tick counts are simulated, not real latency.
- **Preference and recovery.** The reward cue agrees with a hidden positive or negative outcome 72% of the time in training. A signed tag is missing 20% of the time. Otherwise it agrees 60% of the time plus nine points for high intensity and eight for high relevance. The fitted action features are reward, signed tag, tag times intensity, and tag times relevance. The policy samples an action from the logistic probability. Old evidence is multiplied by 0.8 at each safe observation. A separate matched contrast holds reward at zero and changes only the sign of a vivid, relevant tag. The partner test gives an equally valuable candidate a help tag or no tag. Trust starts neutral, receives six errors, then twenty correct reports, with the memory trace updated by 20% per report. This is a reliance proxy. There is no actual relationship.
- **Conflict.** The two options have verified point payouts. Historical reward evidence is set to zero. The difference of two opposing tags is ±2. Each ten points of current disadvantage subtracts one unit from the log odds. The 100 vs 80 result depends on this scale and on stochastic choice. The reward-only control also sometimes takes the smaller payment.
- **Context.** A separate model summarizes 100 events with 90% carryover. In training each event agrees with a hidden regime 80% of the time. A target agrees with the regime 78% of the time for Linked and is independent for Independent. The same test offers an unfamiliar, equal-value choice after 80%, 50% or 20% positive histories. Reversing signs gives matched negative histories. Reset sets context evidence to zero. The linked model has learned a predictive shortcut that carries into a test where it is unnecessary. Decay is built into the state update. A mood-like pattern is a behavioral description only.

## Records and counts

Each seed has 1,344,000 interruption choices, 2,867,200 preference and recovery choices and 1,138,688 conflict and context choices. The 5,349,888 total includes matched intervention variants. The unit of resampling is 64 worlds, not millions of independent participants. Retention, task outcomes and overlapping subgroups add no further choices.

- run/ contains the reference. replication/ repeats the design with a second seed. A different seed is an internal robustness check, not independent external validation.
- rates.csv gives percentages by metric, model, condition and step. The step denotes additional episodes, neutral observations, points, adviser reports or context delay, as labeled in the viewer.
- summary.json includes all fitted coefficients, 1,158 rates and 13 paired differences with intervals.
- trials.csv.gz stores one row per world and cell with a compact binary string in original within-cell order. Read choices as text to preserve leading zeros. A one means retained, interrupted, completed, correct, approached, chose the candidate, relied on the adviser or chose the second option according to the metric. The decisions column counts only non-overlapping decisions. In phase A the three valence groups partition the original episodes. Their intensity and relevance regroupings are redundant. Recreate the original inputs from the seed and engine.js.
- The software follows the repository MIT license. Original publication text and generated data are CC BY 4.0. See the included license and rights files.
