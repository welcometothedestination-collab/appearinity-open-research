Imagine choosing between two advisers. Their records are identical. One once helped you through a difficult moment. Would you still choose that adviser if doing so cost you five points?

[AR-13](/scent) asked whether a stored association could change a decision. Here we ask what happens when an artificial system also learns which memories to prioritize. Our three experiments use numerical tags for **valence** (positive or negative), **intensity** (strong or mild) and **relevance** to a simulated goal. Calling a tag positive describes an input to the model. Whether the system feels anything remains open.

[Run all three phases](/memory-lab) · [Download the code, raw logs and offline lab](/data/ar14.zip)

## Results {#results}

Each run used 64 separately seeded training environments. The reference run used seed 14001. We repeated the design with seed 70421. Each run contained 5,349,888 decisions across matched versions of the models. The following percentages come from the reference run unless stated otherwise.

### AR-14A · What stays in memory? {#phase-a}

We gave the model 512 slots for 1,000 initial episodes. Of these, 800 had neutral tags, 100 had positive tags and 100 had negative tags. We checked which initial episodes remained as more arrived. The model learned to estimate usefulness from noisy cues. A higher estimate improved an episode’s chance of keeping a slot.

| Episodes added | Positive | Negative | Neutral |
| --- | ---: | ---: | ---: |
| 100 | 69.62% | 69.48% | 40.77% |
| 1,000 | 41.98% | 40.50% | 21.77% |
| 10,000 | 7.89% | 7.77% | 3.91% |

After 1,000 arrivals, the reward-only model retained 25.94% of positive episodes and 25.75% of neutral ones. Using all three tags increased positive retention by **16.05 percentage points** while reducing neutral retention by 3.98 points. The cache had a fixed size. Giving one kind of memory more space left less room for others.

At that checkpoint, intense cues interrupted a task 20.58% of the time, compared with 6.81% for mild cues. A task took ten simulated ticks. Inspecting a signal cost two more and could reveal a needed correction. The share of tasks completed on time fell from 94.65% to 94.46%, while the share completed correctly and on time rose from 82.85% to 84.12%. This workload deliberately made some alerts useful.

[Explore retention, attention and task cost](/memory-lab#phase-a)

### AR-14B · Can a tag change a choice? {#phase-b}

We held the past reward and current payoff fixed, then changed only the sign of a vivid, relevant tag. The model approached an option **76.90%** of the time with a positive tag and **23.41%** with a negative tag. When we randomly reassigned tags within matched pairs, the rates were 50.22% and 50.10%. The original association mattered.

We also tested three ways a preference might persist or change.

- **Avoidance.** A previously harmful location was now safe. Its approach rate rose from 10.42% initially to 49.12% after twenty safe observations.
- **Partner preference.** When choosing a candidate cost five points, the model chose that candidate 64.92% of the time with a help tag and 37.35% without it. Past payoffs were equal.
- **Reliance.** After six incorrect reports, the model relied on an adviser 16.99% of the time. That rose to 55.54% after three correct reports and 89.01% after twenty. Each new observation contributed 20% to the recent evidence estimate. This chosen update rate affects recovery speed.

[Explore avoidance, tags, partners and trust](/memory-lab#phase-b)

### AR-14C · What is a preference worth? {#phase-c}

Both payouts were known. The first option paid 100 points and had a negative history. The second had a positive history. We varied the second payout and measured how often the model chose it.

| Second payout | All tags | Reward only |
| --- | ---: | ---: |
| 100 | 91.85% | 50.15% |
| 90 | 78.52% | 24.73% |
| 80 | 59.30% | 12.55% |
| 60 | 16.46% | 1.78% |
| 10 | 0.12% | 0.00% |

The reward-only model sometimes chose the smaller payout because choices were probabilistic. Each ten-point disadvantage reduced the second option’s log odds by one. The trade-off depends on that scale.

In a separate context test, we offered a new, equal-value choice after a sequence of 100 events. A positive history contained 80 positive events. A negative history contained 20. The model carried 90% of the previous context estimate into each new step.

| Training or intervention | Positive history | Negative history |
| --- | ---: | ---: |
| Context predicted outcomes | 76.31% | 23.64% |
| Context was unrelated | 50.03% | 49.85% |
| Context was reset | 49.97% | 49.97% |

The first model had learned a useful shortcut and carried it into a situation where history was irrelevant. After 50 neutral steps its gap fell to 0.31 percentage points. The simulator sets the decay rate. These numbers describe a context effect, leaving the question of subjective mood unresolved.

[Explore reward conflict and context](/memory-lab#phase-c)

## How stable were the comparisons? {#replication}

Each row below is a difference in percentage points. Intervals use 5,000 bootstrap resamples of the 64 environments, keeping paired comparisons together. They capture variation inside this simulation. The millions of decisions share training histories and do not represent independent participants.

| Comparison | 14001 | 95% interval | 70421 |
| --- | ---: | ---: | ---: |
| Positive retention gain | 16.05 | 15.13 to 17.02 | 15.56 |
| Neutral retention change | −3.98 | −4.20 to −3.77 | −3.91 |
| Positive vs. negative tag | 53.49 | 51.78 to 55.15 | 54.15 |
| Shuffled tags | 0.12 | −2.17 to 2.49 | −0.24 |
| Choosing 80 over 100, gain with tags | 46.75 | 44.80 to 48.71 | 47.61 |
| Predictive context gap | 52.67 | 49.33 to 55.76 | 50.86 |
| Unrelated context gap | 0.18 | −0.23 to 0.60 | 0.24 |

The second seed is an internal repeat. These comparisons are exploratory, with no adjustment for multiple testing.

## How the models learned

Each environment trained small logistic models on 24,000 synthetic examples per learning task. We compared no memory, equal memory, reward alone, reward plus valence, added intensity, added relevance and randomly reassigned tags. We shared test inputs and random draws across comparable conditions. The context test used separate models with predictive or unrelated training histories and a reset control.

The training design gave some tags predictive value. In the action task the reward cue agreed with a hidden outcome 72% of the time. When present, a signed tag agreed 60% to 77% of the time, depending on intensity and relevance. The models learned weights for those cues. A different training distribution, memory budget or choice rule could change the results.

[Source and full methods](REPO/tree/v1.3.0/studies/ar14) · [Both sets of data and verification instructions](/data#ar14)

## What remains open

The simulation shows how changing learned priorities can influence behavior. No people, biological samples, commercial AI agents or large language models took part. We obtained no direct evidence of felt emotion. What further observation would distinguish a preference learned from useful cues from an experience of caring about the outcome?

[Join the debate on evidence for machine experience](/debates#feeling)
