from pathlib import Path
from html import escape
import markdown
base='https://research.appearinity.com'
out=Path('public')
for directory in ("papers","social"):
    (out/directory).mkdir(exist_ok=True)
items=[
('experience','mind','Mind','Hypothesis','Can experiences combine into a single point of view?','A thought experiment explores what a simple sum leaves out of a theory of consciousness.'),
('continuity','agent','AI systems','Protocol','Memory across AI model switches','Can an agent switch models, apply a revised instruction and respect the limits of its authority?'),
('light','space','Physics','Field note','How cosmic expansion changes light','A distant helium signal reveals how light can lose energy while retaining evidence of its source.'),
('time','time','Physics','Thought experiment','One journey, two clocks','Compare the time aboard a spacecraft with the time on Earth over a journey of a million light-years.'),
('silence','belief','Mind','Essay','The limits of an outside observer','What can an observer infer about another system’s experience from its physical response?'),
('gravity','cosmos','Physics','Field note','Testing the quantum nature of gravity','A wave, a detector click and an entanglement experiment answer three different questions.'),
('water','water','Mind','Critical review','What ice crystal studies measured','How experimental controls affect the interpretation of human judgments about ice crystals.'),
('life','life','Physics','Research proposal','The search for an atmosphere on TRAPPIST-1 e','Can we separate a rocky planet’s atmosphere from the changing surface of its star?'),
('loop','loop','AI systems','Essay','A system that studies itself','How the study of self-reference suggests a test for an AI agent’s ability to detect its own mistakes.')]
arrow='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'
brand='<a class="brand" href="/"><img alt="" src="/mark.svg">Appearinity <span>Research</span></a>'

import csv, json, hashlib, re
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
repo='https://github.com/welcometothedestination-collab/appearinity-open-research'
release=repo+'/tree/v1.0.0'
date='2026-12-24'
stamp='24 December 2026'
items.extend([
 ('consciousness','inner','Mind','Essay','Consciousness and the limits of observation','Could experience exist without change? The last guest in a hotel helps us examine the limits of observation.'),
 ('handoff','checks','AI systems','Computational study','Which mistakes survive a passing test?','We compared three test suites on 180 faulty checkout implementations. Only the suite that checked state and permissions detected all six fault types.'),
 ('transit','signal','Astronomy','Simulation','When weighting a signal backfires','In a simulation of 12 visits, accurate noise estimates improved signal recovery by 43.59 percentage points. Reversing the estimates reduced it by 34.39 points.')])
programs={
 'AI systems':('Artificial intelligence','Can an agent preserve a revised instruction, detect a false report and respect the limits of its authority? We study these questions with controlled handoffs and independent checks.'),
 'Mind':('Consciousness and cognition','What can we infer about another system from the outside? We separate the ability to report a state from the question of what that state feels like.'),
 'Physics':('Fundamental physics','We follow light between observers, compare clocks and ask what evidence could distinguish competing accounts of gravity.'),
 'Astronomy':('Astrobiology and cosmology','How can we recover a faint signal from a moving, changing star? We explore the evidence needed to infer a planet’s atmosphere and the limits of claims about life.') }
items=[(s,k,'Astronomy' if s in ('life','light') else c,t,h,d) for s,k,c,t,h,d in items]
def render_guide():
    references = Path('content/references.md').read_text()
    source = Path('content/guide.md').read_text()
    chapters = source.split('\n## ')
    assert len(chapters) == 13
    links, sections = [], []
    for i, chapter in enumerate(chapters, 1):
        title, body = chapter.removeprefix('## ').split('\n', 1)
        links.append(f'<a href="#h{i}"><span>{i:02}</span>{escape(title)}</a>')
        html = markdown.markdown(body+'\n\n'+references,extensions=['tables'])
        sections.append(f'<section class="chapter" id="h{i}"><div class="row"><span class="idx">Chapter {i:02}</span><a class="back" href="#contents">Contents ↑</a></div><h2>{escape(title)}</h2>{html}</section>')
    body = ''.join(sections)
    for name in ['redshift','flight','cone','reply']:
        placeholder = '<p>{{'+name+'}}</p>'
        assert placeholder in body
        body = body.replace(placeholder,Path('content/figures/'+name+'.html').read_text())
    body = body.replace('<table>', '<div class="table-scroll" tabindex="0" role="region" aria-label="Comparative data"><table>').replace('</table>','</table></div>')
    return f'''<article class="article guide">
      <div class="label">Field guide · Physics and perception</div>
      <h1>A field guide to the universe</h1>
      <p class="intro">How do we learn about a galaxy from a few photons? This guide follows the evidence from the first measurement to the conclusions we draw about space, time and life.</p>
      <div class="by">Appearinity Research &nbsp; · &nbsp; 13 chapters &nbsp; · &nbsp; December 2026</div>
      <div id="fehrist"></div><div id="contents"><div class="row"><h2>Contents</h2><a class="back" href="/models.py" download>Python models ↓</a></div>
      <div class="contents-list">{''.join(links)}</div></div>
      <p class="reading"><strong>Reading the evidence.</strong> Measurements come from observations. Models explain them under stated assumptions. Thought experiments explore the consequences of those assumptions. Chapter 12 outlines proposed tests. Some linked papers are preprints and may change after review.</p>
      {body}<div class="end"><a class="txt" href="#contents">Contents ↑</a><a class="txt" href="/#research">Research library →</a></div></article>'''

head=f'''<a class="skip" href="#main">Skip to content</a><header><div class="wrap">{brand}
<button class="menu" aria-expanded="false" aria-controls="nav">Menu ☰</button>
<nav id="nav" aria-label="Primary"><a href="/#research">Library</a><a href="/programs">Programs</a><a href="/experiments">Experiments</a><a href="/debates">Debates</a><a href="/guide">Field guide</a><a href="/about">About</a><a class="navlink" href="/contribute">Contribute {arrow}</a></nav></div></header>'''
foot=f'''<footer><div class="wrap">
<div class="bottom"><div>{brand}<p>An open research publication of<br><a href="https://appearinity.com/">Appearinity Private Limited ↗</a></p></div>
<div><b>Explore</b><a href="/#research">Research library</a><a href="/programs">Research programs</a><a href="/guide">Field guide</a><a href="/experiments">Experiments</a></div>
<div><b>Participate</b><a href="/debates">Open debates</a><a href="/contribute">Contribute</a><a href="/data">Data and code</a><a href="{repo}">GitHub ↗</a></div>
<div><b>Journal</b><a href="/about">Research standards</a><a href="/muqarrab-ali">Founder profile</a><a href="/updates">Revision history</a><a href="/feed.xml">RSS feed ↗</a></div></div>
<div class="row legal"><span>© 2026 Appearinity Private Limited</span><a href="/contribute#reuse-and-attribution">Text and data · CC BY 4.0</a><a href="/LICENSE.txt">Code · MIT</a><a href="mailto:contact@appearinity.com">Contact ↗</a></div></div></footer>'''
catalog={}
company={"@type":"Organization","@id":"https://appearinity.com/#organization",
         "name":"Appearinity Private Limited","url":"https://appearinity.com/"}
org={"@type":"Organization","@id":base+"/#organization","name":"Appearinity Research",
     "url":base+"/","parentOrganization":company,"sameAs":[repo]}
css_version=hashlib.sha256((out/'site.css').read_bytes()).hexdigest()[:10]
js_version=hashlib.sha256((out/'figures.js').read_bytes()).hexdigest()[:10]
def page(slug,title,desc,body,ident=None,kind='mind',typ=''):
    path='' if slug=='index' else slug
    url=base+'/'+path
    image=base+'/social/'+slug+'.jpg'
    meta={"@context":"https://schema.org","@type":"WebPage","name":title,"url":url,"description":desc,"image":image,"publisher":org,"inLanguage":"en","isAccessibleForFree":True}
    tags={'description':desc,'twitter:card':'summary_large_image','twitter:title':title,'twitter:description':desc,'twitter:image':image}
    if slug=='index':
        meta.update({'@type':'WebSite','name':'Appearinity Research'})
    if slug=='muqarrab-ali':
        meta.update({'@type':'ProfilePage','mainEntity':{'@type':'Person','name':'Muqarrab Ali','jobTitle':'Founder','worksFor':company}})
    if ident:
        meta.update({'@type':'ScholarlyArticle' if slug in ['transit','handoff','continuity','life'] else 'Article','headline':title,'author':org,'identifier':ident,'datePublished':date,'dateModified':date,'version':'1.0','articleSection':typ,'license':'https://creativecommons.org/licenses/by/4.0/','encoding':{'@type':'MediaObject','encodingFormat':'application/pdf','contentUrl':base+'/papers/'+slug+'.pdf'}})
        tags.update({'citation_title':title,'citation_author':org['name'],'citation_publication_date':date.replace('-','/'),'citation_technical_report_institution':'Appearinity Private Limited','citation_technical_report_number':ident,'citation_pdf_url':base+'/papers/'+slug+'.pdf','citation_abstract_html_url':url,'citation_language':'en'})
    if slug=='404':
        image=base+'/social/index.jpg'
        meta['image']=image
        tags.update({'robots':'noindex','twitter:image':image})
    else:
        catalog[slug]=dict(title=title,desc=desc,ident=ident,kind=kind,typ=typ,url=url)
    og={'title':title+' · Appearinity Research','url':url,'description':desc,'image':image,'image:width':'1200','image:height':'630','image:alt':title,'type':'article' if ident else 'website','site_name':'Appearinity Research'}
    fields=''.join(f'<meta name="{k}" content="{escape(v)}">' for k,v in tags.items())+''.join(f'<meta property="og:{k}" content="{escape(v)}">' for k,v in og.items())
    (out/(slug+'.html')).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} — Appearinity Research</title>{fields}
<link rel="canonical" href="{url}"><link rel="alternate" type="application/rss+xml" title="Appearinity Research" href="/feed.xml"><link rel="icon" href="/mark.svg"><link rel="stylesheet" href="/site.css?v={css_version}"><script type="application/ld+json">{json.dumps(meta,ensure_ascii=False)}</script><script src="/figures.js?v={js_version}" defer></script></head>
<body>{head}<main id="main">{body}</main>{foot}</body></html>''')

def md(slug):
    text=Path('content/'+slug+'.md').read_text().replace('REPO',repo)
    return markdown.markdown(text,extensions=['attr_list','toc','tables'])

def record(slug,ident,title):
    bib='@techreport{Appearinity'+ident.replace('-','')+'2026,\n  author = {{Appearinity Research}},\n  title = {'+title+'},\n  institution = {Appearinity Private Limited},\n  year = {2026},\n  number = {'+ident+'},\n  note = {Version 1.0, working draft},\n  url = {'+base+'/'+slug+'}\n}\n'
    (out/'papers'/(slug+'.bib')).write_text(bib)
    return f'''<div class="by"><a href="/about">Appearinity Research</a> · {stamp} · {ident} · v1.0</div>
<div class="tools"><a class="download" href="/papers/{slug}.pdf" download>Download PDF ↓</a><a href="#cite">Cite</a><a href="{release}/blob/content/{slug}.md">Source ↗</a><a href="/updates">History</a></div>
<div class="status">Working draft · AI-assisted · No external peer review</div>'''.replace('/tree/v1.0.0/blob/','/blob/v1.0.0/')

def notes(slug,ident,title,body):
    links={}
    for a in BeautifulSoup(body,'html.parser').select('a[href^="https://"]'):
        u=a['href']
        if 'appearinity.com' not in u and not u.startswith(repo):
            links.setdefault(u,a.get_text(' ',strip=True))
    refs=''
    if links:
        refs='<h2 id="references">References</h2><ol class="refs">'+''.join(f'<li><a href="{escape(u)}">{escape(label)}</a> <small>{urlsplit(u).netloc} · {escape(urlsplit(u).path.strip("/").split("/")[-1])}</small></li>' for u,label in links.items())+'</ol>'
    data='The source text and revision record are available above. This publication reports no new measurements.'
    if slug in ['transit','handoff']:
        data=f'<a href="/data/{slug}.csv">Results CSV</a> · <a href="/data/{slug}.py">Python script</a> · <a href="/data">Replication instructions</a>. The inputs are synthetic.'
    elif slug in ['guide','time','light']:
        data='<a href="/models.py">Download Python models</a> for the illustrative calculations.'
    credit='Muqarrab Ali contributed the founding questions. Appearinity Research is the institutional author. AI assisted drafting and editing.'
    if slug in ['handoff','transit']:
        credit+=' AI also assisted programming and analysis.'
    return f'''{refs}<section class="disclosure"><h2>Publication record</h2><p><strong>Contributions.</strong> {credit} <a href="/muqarrab-ali">Contributor profile</a>.</p>
<p><strong>Interests.</strong> Appearinity develops commercial AI tools, including Workspace and OIDUTS IDE. The company publishes this journal.</p>
<p><strong>Data and code.</strong> {data}</p>
<p>Original text and data · <a href="/contribute#reuse-and-attribution">CC BY 4.0</a> · <a href="/contribute">Review or correct this publication</a></p></section>
<section id="cite"><h2>Cite this work</h2><p class="citation">Appearinity Research (2026). {escape(title)} {ident}, version 1.0. Working draft. {base}/{slug}</p><div class="tools"><button id="copycite">Copy citation</button><a href="/papers/{slug}.bib" download>BibTeX ↓</a><a href="/papers/{slug}.pdf" download>PDF ↓</a><a href="{repo}/issues/new?template=correction.md&amp;title={ident}%20">Report an issue ↗</a></div><span role="status" id="copymsg"></span></section>'''

def results(slug):
    rows=list(csv.DictReader((out/'data'/(slug+'.csv')).open()))
    if slug=='handoff':
        faults=[r for r in rows if r['variant']!='control']
        counts=[sum('0' in list(r.values())[3:3+i] for r in faults) for i in (1,3,6)]
        assert counts==[0,90,180] and len(rows)==210
        vals=[(label,v/180*100,f'{v} / 180') for label,v in zip(['Above threshold','Three price checks','All six checks'],counts)]
        caption='Faulty variants detected'
    else:
        assert [int(r['recovered']) for r in rows]==[8770,17487,8084,8084,8554,1676]
        vals=[]
        for r in rows:
            pct=int(r['recovered'])/200
            vals.append((r['proxy']+' · '+r['method'],pct,f'{pct:.2f}%'))
        caption='Injected signals recovered'
    chart=''.join(f'<div class="measure"><span>{label}</span><span class="track"><i style="width:{pct}%"></i></span><b>{v}</b></div>' for label,pct,v in vals)
    if slug=='transit':
        chart+='<small>Held-out false alarms per 20,000 trials, in chart order: '+', '.join(r['false_positives'] for r in rows)+'.</small>'
    return f'<figure class="chart"><figcaption>{caption}</figcaption>{chart}</figure>'
home=f'''<div class="hero"><div class="wrap"><div class="copy"><div class="label">Open research journal</div>
<h1>The nature of<br><em>intelligence.</em></h1>
<p>We study how physical systems give rise to perception, reasoning and action, from the human mind to artificial agents.</p>
<div class="actions"><a class="btn" href="#research">Explore research {arrow}</a><a class="txt" href="/experiments"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M8 3h8M10 3v7l-6 9q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8"/></svg>Experiments</a></div></div>
<figure class="labart"><canvas id="hero" tabindex="0" aria-label="A rotating mathematical surface made of points. Drag or use the arrow keys to rotate."></canvas><figcaption class="fig">Fig. 01 &nbsp; / &nbsp; Parametric field <button id="motion" aria-label="Pause figure">Ⅱ</button></figcaption></figure></div></div>
<section class="wrap" id="research"><div class="row"><h2>Research library</h2><label class="lookup"><span class="sr">Search papers</span><input id="query" type="search" placeholder="Search publications" autocomplete="off"></label></div><div class="row filter"><div class="options" aria-label="Filter by topic">'''
for topic in ['All', *programs]:
    home+=f'<button data-topic="{topic}" aria-pressed="{str(topic=="All").lower()}">{topic}</button>'
home+=f'</div><span id="count" role="status">{len(items)} publications</span></div><div class="grid">'
order=range(1,len(items)+1)
for i,num in enumerate(order):
    slug,kind,cat,typ,title,desc=items[num-1]
    ident=f'AR-{num:02}'
    art=f'<canvas aria-hidden="true" data-shape="{kind}"></canvas>'
    m=f'<div class="meta">{cat}<span>{typ}</span></div>'
    home+=f'<a href="/{slug}" class="tile" data-cat="{cat}"><figure>{art}<span class="idx">{ident}</span></figure>{m}<h3>{escape(title)}</h3><p>{escape(desc)}</p><div class="paper-date"><time datetime="{date}">{stamp}</time><span>Working draft</span></div><span class="txt">Read {typ.lower()} {arrow}</span></a>'
    body=md(slug)
    if slug in ('handoff','transit'):
        body=body.replace('<p>{{results}}</p>',results(slug))
    nxt=items[order[(i+1)%len(order)]-1][0]
    abstract='<h2 class="abstract">Abstract</h2>' if num in (2,8,11,12) else ''
    page(slug,title,desc,f'''<article class="article"><a class="back" href="/#research">← Research library</a>{m}<h1>{escape(title)}</h1>{record(slug,ident,title)}
    {abstract}<p class="intro">{escape(desc)}</p><figure class="cover">{art}</figure>{body}
    {notes(slug,ident,title,body)}<div class="end"><a class="txt" href="/#research">← All research</a><a class="txt" href="/{nxt}">Next publication {arrow}</a></div></article>''',ident,kind,typ)
home+='''</div><p hidden id="empty">No matches in this selection. <button>Clear search and filters</button></p></section>
<div class="band"><section class="wrap"><div class="label">Field guide · 13 chapters</div><div class="row"><div><h2>A field guide to the universe</h2><p>Follow light from a distant galaxy, compare clocks in motion and explore how astronomers search for life beyond Earth.</p></div><a class="btn" href="/guide">Read the guide →</a></div></section></div>
<section class="wrap participate"><div class="label">Participate</div><h2>Research in the open</h2><div class="grid">
<a href="/data"><h3>Reproduce a result ↗</h3><p>Run the Python studies and compare your output with our published data.</p></a>
<a href="/debates"><h3>Challenge an idea ↗</h3><p>Examine a premise, follow the objections and propose a way to settle the question.</p></a>
<a href="/contribute"><h3>Contribute a study ↗</h3><p>Suggest a protocol, submit a correction or review the source on GitHub.</p></a></div></section>'''
page('index','The nature of intelligence','Explore intelligence, physics and perception through free studies, open debates and reproducible models.',home)
page('experiments','Interactive experiments','Adjust speed, distance and redshift to compare clocks, photon energies and the order of events.',Path('content/lab.html').read_text(),'','time')
page('404','Page not found','Return to the library.','<article class="article"><h1>Page not found</h1><a class="btn" href="/">Return home</a></article>')
for slug,title,desc,shape in [
 ('about','About the journal','Our standards for publication, review and corrections.','mind'),
 ('data','Data and code','Download scripts and reproducible tables for each computational study.','agent'),
 ('contribute','Contribute to the research','Submit a correction, propose a test or replicate a published result.','loop'),
 ('updates','Publication history','Review changes, editions and published corrections.','water'),
 ('muqarrab-ali','Muqarrab Ali','Founder of Appearinity Private Limited and originator of the journal’s research questions.','belief'),
 ('debates','Open questions and debates','Explore competing arguments and propose a response.','loop')]:
    page(slug,title,desc,'<article class="article prose"><div class="label">Appearinity Research</div>'+md(slug)+'</article>',None,shape)
body='<article class="article prose"><div class="label">Four programs</div><h1>Research programs</h1><p class="intro">How do physical systems represent the world and act on what they learn? Our programs approach this question through computation, philosophy and observation.</p>'
for n,(cat,(name,detail)) in enumerate(programs.items(),1):
    links=''.join(f'<li><a href="/{s}">{escape(h)}</a> · {t}</li>' for s,k,c,t,h,d in items if c==cat)
    body+=f'<section class="program"><div class="label">Program 0{n}</div><h2>{name}</h2><p>{detail}</p><ul>{links}</ul></section>'
page('programs','Research programs','Explore our work on AI, consciousness, fundamental physics and astronomy.',body+'</article>',None,'cosmos')
guide=render_guide()
title='A field guide to the universe'
guide=re.sub('<div class="by">.*?</div>',record('guide','AR-G01',title),guide,count=1)
guide=guide.replace('<div class="end">',notes('guide','AR-G01',title,guide)+'<div class="end">')
page('guide',title,'Explore light, spacetime, quantum physics and the search for life in 13 chapters with interactive models and primary sources.',guide,'AR-G01','cosmos','Field guide')
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{p["url"]}</loc><lastmod>{date}</lastmod></url>' for p in catalog.values())+'</urlset>')
feed=''.join(f'<item><title>{escape(r["title"])}</title><link>{r["url"]}</link><description>{escape(r["desc"])}</description><guid>{r["url"]}</guid><pubDate>Thu, 24 Dec 2026 00:00:00 GMT</pubDate></item>' for r in catalog.values() if r['ident'])
(out/'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Appearinity Research</title><link>{base}/</link><description>Working papers, simulations and open questions</description><atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/>{feed}</channel></rss>')
(out/'catalog.json').write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+'\n')
assets=sorted((out/'data').glob('*.*'))+[out/'models.py']
(out/'checksums.txt').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(out))+'\n' for p in assets))
