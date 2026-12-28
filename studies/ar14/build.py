"""Package the exact same model and dashboard for offline and hosted use."""
from pathlib import Path
import hashlib
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text(encoding='utf8')

def results():
    elements=[]
    for tag,folder in [('pilot','run'),('repeat','replication')]:
        data=json.dumps(json.loads(read(folder+'/summary.json')),separators=(',',':'))
        elements.append(f'<script id="{tag}-data" type="application/json">{data}</script>')
    return ''.join(elements)

def offline():
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AR-14 · When memories matter | Appearinity Research</title>
<style>*{{box-sizing:border-box}}body{{margin:0;font:16px/1.55 system-ui;background:#f6f8fd}}{read('viewer.css')}</style>
<main id="ar14"><small>Appearinity Research · AR-14 · Synthetic pilot</small>
{read('panel.html')}
<p>Offline simulation · AI-assisted draft · No external review</p></main>
{results()}
<script id="source" type="text/plain">{read('engine.js')}</script>
<script>{read('engine.js')}
{read('viewer.js')}</script></html>
"""

def hosted(out,repo):
    def asset(name,content):
        data=content.encode('utf8')
        (out/name).write_bytes(data)
        return '/'+name+'?v='+hashlib.sha256(data).hexdigest()[:10]
    engine=read('engine.js')
    worker=asset('ar14-worker.js',engine+'\nself.onmessage=e=>postMessage(AR14.run(e.data,null,n=>postMessage(n)));\n')
    ui=asset('memory-lab.js',engine+'\n'+read('viewer.js'))
    css=asset('memory-lab.css',read('viewer.css'))
    package=['README.md','engine.js','run.js','verify.py','build.py','panel.html','viewer.js','viewer.css','AR14.html']
    for folder in ['run','replication']:
        for name in ['rates.csv','summary.json','trials.csv.gz']:
            path=folder+'/'+name
            package.append(path)
            if name!='trials.csv.gz':
                (out/'data'/('ar14-'+folder+'-'+name)).write_bytes((root/path).read_bytes())
    with ZipFile(out/'data/ar14.zip','w') as archive:
        for name in package+['LICENSE','RIGHTS.md']:
            file=root/name if name in package else root.parent.parent/name
            data=offline().encode('utf8') if name=='AR14.html' else file.read_bytes()
            archive.writestr(ZipInfo(name,(2026,12,29,0,0,0)),data,compress_type=ZIP_DEFLATED)
    return f"""<link rel="stylesheet" href="{css}">
<article id="ar14"><a href="/memory">← AR-14 · Read the study</a>
<noscript>Enable JavaScript to run the experiment, or <a href="/memory#results">read the results</a>.</noscript>
{read('panel.html')}
<div class="links"><a href="/memory#results">Published results</a><a download href="/data/ar14.zip">Code, logs and offline lab (ZIP) ↓</a><a href="/data#ar14">Reproduce the study</a><a href="{repo}/tree/v1.3.0/studies/ar14">GitHub ↗</a></div>
</article>{results()}<script src="{ui}" data-worker="{worker}" defer></script>"""

if __name__=='__main__':
    (root/'AR14.html').write_text(offline(),encoding='utf8')
