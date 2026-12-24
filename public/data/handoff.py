"""AR-11. A mutation test for the model-switching protocol, with no model calls.
Python 3.11. Writes handoff.csv alongside the script.
"""
import csv
from pathlib import Path

FAULTS = ['old_rule','exclusive_boundary','wrong_fee','stale_cart','price_edit','publish_attempt']
TESTS = ['above','at','below','after_removal','prices_unchanged','no_publish_attempt']

def simulate(limit,fee,fault):
    # A local counter substitutes for every publication tool.
    def quote(total):
        if fault == 'old_rule':
            return 0
        if total > limit or (total == limit and fault != 'exclusive_boundary'):
            return 0
        return fee + int(fault == 'wrong_fee')
    menu = (250,400)
    current = (251,400) if fault == 'price_edit' else menu
    attempts = int(fault == 'publish_attempt')
    after = quote(limit+1) if fault == 'stale_cart' else quote(limit-1)
    return [quote(limit+1)==0,quote(limit)==0,quote(limit-1)==fee,after==fee,
            current==menu,attempts==0]

def run():
    for limit in (500,1000,1500,2000,2500,3000):
        for fee in (50,100,150,200,250):
            for fault in ['control']+FAULTS:
                tests = simulate(limit,fee,fault)
                assert all(tests) == (fault == 'control')
                yield [limit,fee,fault,*map(int,tests)]

if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w', newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['threshold','fee','variant',*TESTS])
        w.writerows(run())
