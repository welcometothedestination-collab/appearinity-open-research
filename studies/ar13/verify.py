"""Reproduce the reference run and independently score its recorded choices."""
import csv
import json
from collections import Counter,defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
import io
import simulate as sim


def verify():
    base=sim.HERE/"run"
    with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
        rerun = Path(temp)
        sim.run(sim.SEED, rerun)
        for name in ("choices.csv","sets.csv","summary.json","memories.json","report.html"):
            assert (rerun/name).read_bytes()==(base/name).read_bytes(), name
    summary=json.loads((base/"summary.json").read_text())["results"]
    memories=json.loads((base/"memories.json").read_text())
    assert len(memories)==100
    assert all(sum(c["labels"])==0 and len(c["labels"])==8 for c in memories)
    scores=Counter()
    pauses=Counter()
    trials=defaultdict(dict)
    with (base/"choices.csv").open() as data:
        for row in csv.DictReader(data):
            g,m,i,h,a=int(row["group"]),row["mode"],row["cue"],int(row["history"]),row["arm"]
            c=memories[g]
            x=tuple(int(row["x"+str(j)]) for j in range(4))
            assert list(x)==c["probes"][m][0 if i=="new" else int(i)]
            group=trials[g,m,i]
            assert (h,a) not in group
            group[h,a]=row
            if m=="novel":
                assert not row["correct"] and not row["expected"] and not row["removed"]
                pauses[a]+=int(row["choice"]=="pause")
            else:
                i=int(i)
                assert row["expected"]==sim.ACTIONS[h*c["labels"][i]]
                assert int(row["correct"])==(row["expected"]==row["choice"])
                if a in ("D","U"):
                    assert row["removed"]==str(i if a=="D" else c["unrelated"][i])
                    assert row["removed"] not in row["retrieved"].split("|")
                    assert (int(row["removed"])==i)==(a=="D")
                else:
                    assert not row["removed"]
            if a=="L":
                j=min(range(8),key=lambda k:sum((v-w)**2 for v,w in zip(x,c["keys"][k])))
                assert row["choice"]==sim.ACTIONS[h*c["labels"][j]]
    assert len(trials)==2500
    different=0
    for (g,m,i),rows in trials.items():
        assert len(rows)==14
        for h in (1,-1):
            assert not rows[h,"A"]["retrieved"]
            assert rows[h,"B"]["retrieved"]==rows[h,"C"]["retrieved"]
            assert rows[h,"B"]["choice"]==rows[h,"A"]["choice"]=="continue"
            different+=int(rows[h,"C"]["choice"]!=rows[h,"L"]["choice"])
        if m!="novel":
            for a in sim.ARMS:
                scores[m,a]+=int(all(rows[h,a]["correct"]=="1" for h in (1,-1)))
    for m in sim.JITTER:
        assert summary[m]["successes"]=={a:scores[m,a] for a in sim.ARMS}
        assert summary[m]["c_minus_d_pp"]==(scores[m,"C"]-scores[m,"D"])/8
    assert all(summary["novel"][a]["pauses"]==pauses[a] for a in sim.ARMS)
    print("Verified deterministic replay, 35,000 decisions, masks and paired scores.")
    print("Different C and lookup choices across 5,000 inputs:",different)


if __name__=="__main__":
    verify()
