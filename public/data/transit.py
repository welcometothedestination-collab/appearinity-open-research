"""AR-12 synthetic sensitivity study. Python 3.11, standard library only.
Run in any directory. Writes transit.csv alongside the script.
"""
from math import sqrt
from pathlib import Path
from random import Random
import csv

SEED, N, SIGNAL = 1729, 20000, 1.2
SCATTER = (1,) * 8 + (3,) * 4

def run():
    rng = Random(SEED)
    rows = []
    for quality, proxy in [('Aligned', SCATTER), ('Uninformative', (1,)*12),
                           ('Reversed', (3,)*8+(1,)*4)]:
        # The same draws are used across both estimators within each scenario.
        weights = [1/s**2 for s in proxy]
        samples = [[], []]
        for _ in range(2*N):
            values = [rng.gauss(0, s) for s in SCATTER]
            samples[0].append(sum(values)/len(values))
            samples[1].append(sum(w*x for w,x in zip(weights,values))/sum(weights))
        paired = []
        for method, scores in zip(['Equal','Weighted'], samples):
            threshold = sorted(scores[:N])[N*99//100-1]
            test = scores[N:]
            false = sum(x > threshold for x in test)
            recovered = [int(x+SIGNAL > threshold) for x in test]
            paired.append(recovered)
            rows.append([quality,method,N,round(threshold,6),false,sum(recovered)])
        diff = [w-e for e,w in zip(*paired)]
        avg = sum(diff)/N
        se = sqrt(sum((x-avg)**2 for x in diff)/(N*(N-1)))
        print(quality, 'change in percentage points, conditional SE', 100*avg, 100*se)
    assert rows[2][3:] == rows[3][3:]
    return rows

if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w', newline='') as out:
        w = csv.writer(out, lineterminator='\n')
        w.writerow(['proxy','method','trials_per_class','threshold','false_positives','recovered'])
        w.writerows(run())
