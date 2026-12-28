"""Independently aggregate the archived binary choices. Standard Python 3.11+."""
import csv
import gzip
import json
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
from math import isclose
import sys

def verify(path):
    folder=Path(path)
    doc=json.loads((folder/'summary.json').read_text())
    counts=Counter()
    per_world=defaultdict(dict)
    with gzip.open(folder/'trials.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            world=int(row['world'])
            bits=row['choices']
            metric,model,condition,step=[row[k] for k in ('metric','model','condition','step')]
            n=int(row['n'])
            assert len(bits)==n and set(bits)<={'1','0'}
            assert bits.count('1')==int(row['yes'])
            key='/'.join((metric,model,condition,step))
            assert world not in per_world[key]
            per_world[key][world]=100*bits.count('1')/n
            if metric in ('retained','interrupt') and model=='A': assert '1' not in bits
            counted=metric not in ('task','retained') and (metric!='interrupt' or condition in ('neutral','positive','negative'))
            assert int(row['decisions'])==(n if counted else 0)
            counts[row['phase']]+=int(row['decisions'])
    assert counts==doc['counts']=={'A':64*7*3*1000,'B':64*7*64*(6*6+5*2+27*2),'C':64*7*64*7*2+64*3*5*3*256}
    assert set(doc['rates'])==set(per_world.keys())
    for key,values in per_world.items():
        assert set(values)==set(range(64))
        assert isclose(mean(values.values()),doc['rates'][key],abs_tol=1e-9)
    for entry in doc['contrasts'].values():
        paired=[per_world[entry['left']][g]-per_world[entry['right']][g] for g in range(64)]
        assert isclose(mean(paired),entry['pp'],abs_tol=1e-9)
    for step in (0,1,3,5,10,20):
        assert per_world[f'tag_only/C/positive/{step}']==per_world[f'tag_only/C/negative/{step}']
    for step in (0,5,20,50,100):
        assert per_world[f'context/Reset/positive/{step}']==per_world[f'context/Reset/negative/{step}']
    with (folder/'rates.csv').open() as f:
        table={'/'.join(row[:4]):float(row[4]) for row in list(csv.reader(f))[1:]}
        assert table==doc['rates']
    print(folder,doc['seed'],sum(counts.values()),'decisions;',len(table),'rates and',len(doc['contrasts']),'paired estimates verified')

if __name__=='__main__':
    for folder in sys.argv[1:] or ['run','replication']:
        verify(folder)
