"""AR-13 synthetic memory intervention. Python 3.11+, standard library only."""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from math import exp, sqrt
from pathlib import Path
from random import Random
from statistics import mean
import csv
import json

HERE = Path(__file__).resolve().parent
SEED = 13001
N_SETS, N_SIGNALS, CHANNELS = 100, 8, 4
TRAIN_SETS, EPOCHS, RATE, SIGMA = 500, 8, 0.04, 0.12
BOOT = 10000
JITTER = {"exact": 0, "variation": 100, "stress": 250}
ARMS = {"A": "Detection only", "B": "Recall hidden", "C": "Memory visible",
        "D": "Target removed", "U": "Unrelated removed", "L": "Nearest lookup",
        "S": "Shuffled associations"}
ACTIONS = {-1: "continue", 1: "pause"}


def distance(x, y):
    return sqrt(sum((a-b)**2 for a, b in zip(x, y))/CHANNELS)/1000


def signals(rng):
    # Integer thousandths. Reserve the ninth distinct signal for an unpaired probe.
    vectors = []
    while len(vectors) < N_SIGNALS + 1:
        x = tuple(rng.randint(150, 850) for _ in range(CHANNELS))
        if all(distance(x, y) >= .05 for y in vectors):
            vectors.append(x)
    return vectors


def vary(x, amplitude, rng):
    return tuple(min(1000, max(0, a+rng.randint(-amplitude, amplitude))) for a in x)


def retrieve(x, memory):
    # One external store. Each tuple holds a neutral ID, a vector and an action.
    ranked = sorted((distance(x, key), i, action) for i, key, action in memory)
    return [(i, action * exp(-.5*(d/SIGMA)**2)) for d, i, action in ranked[:3]]


def dot(w, hits):
    return sum(weight * value for weight, (_, value) in zip(w, hits))


def fit(seed):
    # Learn a three-weight logistic readout on separate, unbalanced training tasks.
    rng = Random(seed)
    examples = []
    for _ in range(TRAIN_SETS):
        memory = [(i, x, rng.choice((-1, 1))) for i, x in enumerate(signals(rng)[:8])]
        for _, x, target in memory:
            examples.append((retrieve(vary(x, JITTER["variation"], rng), memory), target))
    w = [0., 0., 0.]
    for _ in range(EPOCHS):
        rng.shuffle(examples)
        for hits, target in examples:
            step = RATE * target / (1 + exp(target*dot(w, hits)))
            for j, (_, value) in enumerate(hits):
                w[j] += step * value
    return w


def decide(x, memory, weights, blind=False, lookup=False):
    """No target, cue index, history or previous trial enters the policy."""
    hits = retrieve(x, memory)
    if lookup:
        return hits[:1], None, 1 if hits[0][1] > 0 else -1
    logit = 0. if blind else dot(weights, hits)
    return hits, logit, 1 if logit > 0 else -1


def make_set(seed):
    rng = Random(seed)
    keys = signals(rng)
    labels = [1]*4 + [-1]*4
    rng.shuffle(labels)
    perm = list(range(8))
    rng.shuffle(perm)
    other = [rng.choice([j for j in range(8) if j != i]) for i in range(8)]
    probes = {name: [vary(x, level, rng) for x in keys[:8]]
              for name, level in JITTER.items()}
    probes["novel"] = keys[8:]
    return dict(seed=seed, keys=keys[:8], labels=labels, permutation=perm,
                unrelated=other, probes=probes)


@dataclass(frozen=True)
class Trial:
    group: int
    mode: str
    cue: int
    history: int
    arm: str


def evaluate(task, case, weights):
    arm, i, h = task.arm, task.cue, task.history
    x = case["probes"][task.mode][i]
    novel = task.mode == "novel"
    keys = case["keys"]
    code = min(range(8), key=lambda j: distance(x, keys[j]))
    removed = None
    if not novel and arm in ("D", "U"):
        removed = i if arm == "D" else case["unrelated"][i]
    labels = case["labels"]
    # Apply interventions upstream. The policy cannot see which item was removed.
    perm = case["permutation"] if arm == "S" else range(8)
    store = [] if arm == "A" else [(j, key, h*labels[perm[j]]) for j, key in enumerate(keys)
                                    if j != removed]
    hits, score, choice = decide(x, store, weights, blind=arm == "B", lookup=arm == "L")
    target = None if novel else h*labels[i]
    return dict(group=task.group, mode=task.mode, cue="new" if novel else i,
                history=h, arm=arm, **{f"x{j}":v for j,v in enumerate(x)},
                detected=code, removed=removed, retrieved="|".join(str(j) for j,_ in hits),
                signed_strengths="|".join(f"{v:.12g}" for _,v in hits),
                initial_logit=0 if score is not None else None, final_logit=score,
                choice=ACTIONS[choice], expected=ACTIONS.get(target),
                correct=None if novel else int(choice == target))


def interval(deltas, seed):
    rng = Random(seed)
    n = len(deltas)
    draws = sorted(sum(rng.choices(deltas, k=n))/n for _ in range(BOOT))
    return [draws[BOOT//40], draws[BOOT-1-BOOT//40]]


def summarize(rows, seed):
    pairs, novel = defaultdict(list), defaultdict(list)
    for row in rows:
        if row["mode"] == "novel":
            novel[row["arm"]].append(row["choice"] == "pause")
        else:
            pairs[row["mode"], row["arm"], row["group"], row["cue"]].append(row["correct"])
    totals = defaultdict(int)
    for (mode, arm, group, cue), outcomes in pairs.items():
        assert len(outcomes) == 2
        totals[mode, arm, group] += int(all(outcomes))
    rates, summary = [], {}
    for mode in JITTER:
        counts = {a: [totals[mode,a,g] for g in range(N_SETS)] for a in ARMS}
        deltas = [(c-d)*100/8 for c,d in zip(counts["C"], counts["D"])]
        summary[mode] = dict(pairs=N_SETS*8, successes={a:sum(v) for a,v in counts.items()},
                             c_minus_d_pp=mean(deltas), ci95_pp=interval(deltas,seed))
        for g in range(N_SETS):
            rates.append(dict(group=g,mode=mode,**{a:c[g] for a,c in counts.items()},
                              c_minus_d_pp=deltas[g]))
    summary["novel"] = {a:dict(pauses=sum(v), trials=len(v)) for a,v in novel.items()}
    return rates, summary


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(seed, out):
    weights = fit(seed)
    cases = [make_set(seed+100+g) for g in range(N_SETS)]
    tasks = [Trial(g,m,i,h,a) for g,c in enumerate(cases) for m,xs in c["probes"].items()
             for i in range(len(xs)) for h in (1,-1) for a in ARMS]
    Random(seed+1).shuffle(tasks)
    rows = [evaluate(task,cases[task.group],weights) for task in tasks]
    rates, summary = summarize(rows,seed+2)
    settings = dict(train_seed=seed,shuffle_seed=seed+1,bootstrap_seed=seed+2,
                    train_sets=TRAIN_SETS,epochs=EPOCHS,rate=RATE,sigma=SIGMA,
                    jitter=JITTER,weights=weights,arms=ARMS,resamples=BOOT,trials=len(rows))
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/"choices.csv",rows)
    write_csv(out/"sets.csv",rates)
    for name, obj in (("memories",cases),("summary",dict(settings=settings,results=summary))):
        (out/(name+".json")).write_text(json.dumps(obj,indent=2)+"\n",encoding="utf8")
    print(json.dumps(summary,indent=2))
    print("Choices:",len(rows),"Weights:",weights)
    template = HERE/"report.html.in"
    if template.exists():
        data = json.dumps(dict(settings=settings,results=summary,cases=cases),separators=(',',':'))
        report = template.read_text(encoding="utf8").replace("/*RUN_DATA*/",data)
        (out/"report.html").write_text(report,encoding="utf8")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int,default=SEED)
    parser.add_argument("--out",type=Path,default=HERE/"run")
    args = parser.parse_args()
    run(args.seed,args.out)
