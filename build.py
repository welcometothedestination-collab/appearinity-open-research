from pathlib import Path
from html import escape
import markdown, shutil
from archive import ABSTRACTS, build_archive
base='https://research.appearinity.com'
out=Path('public')
for directory in ("papers","social"):
    (out/directory).mkdir(exist_ok=True)
items=[
('experience','mind','Mind','Hypothesis','Can experiences combine into a single point of view?','A thought experiment explores what a simple sum leaves out of a theory of consciousness.'),
('continuity','agent','AI systems','Protocol','Memory across AI model switches','Can an agent switch models, apply a revised instruction and respect the limits of its authority?'),
('light','space','Physics','Field note','How cosmic expansion changes light','A distant helium signal reveals how light can lose energy while retaining evidence of its source.'),
('time','time','Physics','Thought experiment','One journey, two clocks','Compare the time aboard a spacecraft with the time on Earth over a journey of a million light-years.'),
('silence','belief','Mind','Essay','The limits of an outside observer','A collision leaves a mark on a wall. What can a witness say about the experience on either side of the impact?'),
('gravity','cosmos','Physics','Field note','Testing the quantum nature of gravity','A wave, a detector click and an entanglement experiment answer three different questions.'),
('water','water','Mind','Critical review','What ice crystal studies measured','How experimental controls affect the interpretation of human judgments about ice crystals.'),
('life','life','Physics','Research proposal','The search for an atmosphere on TRAPPIST-1 e','Can we separate a rocky planet’s atmosphere from the changing surface of its star?'),
('loop','loop','AI systems','Essay','A system that studies itself','From the atoms in a brain to a machine checking its own work, what does it mean for the universe to study itself?')]
arrow='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'
brand='<a class="brand" href="/"><img alt="" src="/mark.svg">Appearinity <span>Research</span></a>'

import csv, json, hashlib, re
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
repo='https://github.com/welcometothedestination-collab/appearinity-open-research'
from datetime import datetime, timezone
from email.utils import format_datetime

edition='v1.5.0'
why_date='2026-12-31'
feature_date='2026-12-30'
pilot='2026-12-29'
initial='2026-12-24'
current='2026-12-28'
revisions={'nothingness','silence','loop','consciousness','scent'}
updated=revisions | {'scent','index','journey','programs','updates','debates','about','muqarrab-ali','experience'}
review_date='2027-01-01'
def modified(slug):
    if slug in {'review','contribute','updates','archive','index'}:
        return review_date
    if slug in {'archive','final-why','index','updates','programs','about','debates','muqarrab-ali'}:
        return why_date
    if slug in {'nothingness','journey'}:
        return feature_date
    if slug in {'memory','memory-lab','muqarrab-ali','scent','scent-lab','experiments','index','data','debates','about','updates','programs'}:
        return pilot
    return current if slug in updated else initial

def publication(slug):
    if slug=='final-why':
        return why_date
    return feature_date if slug=='nothingness' else pilot if slug=='memory' else current if slug=='scent' else initial

def version(slug):
    return '1.1' if slug in revisions else '1.0'

def stamp(day):
    return datetime.fromisoformat(day).strftime('%d %B %Y')

def rss_date(day):
    return format_datetime(datetime.fromisoformat(day).replace(tzinfo=timezone.utc),usegmt=True)

items.extend([
 ('consciousness','inner','Mind','Essay','Consciousness and the limits of observation','How do we recognize pain in another person, an animal or a machine? A question about the last observer leads to the problem of other minds.'),
 ('handoff','checks','AI systems','Computational study','Which mistakes survive a passing test?','We compared three test suites on 180 faulty checkout implementations. Only the suite that checked state and permissions detected all six fault types.'),
 ('transit','signal','Astronomy','Simulation','When weighting a signal backfires','In a simulation of 12 visits, accurate noise estimates improved signal recovery by 43.59 percentage points. Reversing the estimates reduced it by 34.39 points.'),
 ('scent','scent','AI systems','Simulation','Can a machine remember a scent?','In a simulation of sensory memory, removing one association reduced success from 800 to 349 pairs. A simple lookup matched the trained model.'),
 ('memory','memory','AI systems','Simulation','When memories matter','With equal payoffs, a model approached a positive cue 76.90% of the time and a negative one 23.41%. Explore three experiments on memory, trust and choice.')])
feature_title='Could there be nothing?'
feature_desc='Is absolute nothingness possible? A hotel thought experiment explores whether absence depends on existence, even when no one is there to observe it.'
items.append(('nothingness','absence','Philosophy','Essay',feature_title,feature_desc))
why_title='Is there a final why?'
why_desc='What would count as a complete explanation? A library lamp leads from reason and consciousness to questions about the Creator, purpose and the Qur’an.'
items.append(('final-why','spiral','Philosophy','Essay',why_title,why_desc))
philosophy={
    'nothingness':('AR-P01','Could there be nothing? A thought experiment on absolute absence',
        ('Absolute nothingness','Existence','Truthmaker maximalism'),'absence'),
    'final-why':('AR-P02','Is there a final why? Reason, purpose and the Creator',
        ('Principle of sufficient reason','Consciousness','Purpose','Islamic philosophy','Fitrah'),'final-why')
}
programs={
 'Philosophy':('Existence and reality','What would remain if every observer disappeared? We examine the difference between what we can know and what must exist, with space for philosophical objections and theological reflection.'),
 'AI systems':('Artificial intelligence','Can an agent preserve a revised instruction, detect a false report and respect the limits of its authority? We study these questions with controlled handoffs and independent checks.'),
 'Mind':('Consciousness and cognition','What can we infer about another system from the outside? We separate the ability to report a state from the question of what that state feels like.'),
 'Physics':('Fundamental physics','We follow light between observers, compare clocks and ask what evidence could distinguish competing accounts of gravity.'),
 'Astronomy':('Astrobiology and cosmology','How can we recover a faint signal from a moving, changing star? We explore the evidence needed to infer a planet’s atmosphere and the limits of claims about life.') }
items=[(s,k,'Astronomy' if s in ('life','light') else c,t,h,d) for s,k,c,t,h,d in items]
journey_title='From existence to artificial experience'
steps=[
 ('/silence#wall','The wall and the observer','If I feel no pain, what can a witness still know?'),
 ('/experience','The silence of matter','Could the parts of a stone share a point of view?'),
 ('/loop#stars','The universe looking back','How did matter come to ask where it came from?'),
 ('/consciousness#pain','The problem of other minds','How much of someone else’s pain can I know?'),
 ('/consciousness#image','Artificial intelligence','Would I recognize a feeling in a machine?'),
 ('/scent#home','The smell of home','Why can a familiar smell make me stop?'),
 ('/scent#experiment','The open experiment','Can changing a memory change a choice?')]
def trail(number):
    if number == len(steps):
        href,question='/debates#feeling','Join D-04 · What would count as evidence of feeling?'
    else:
        href,_,question=steps[number]
    return f'<aside class="trail"><a href="/journey">Reading path · {number} of {len(steps)}</a><a href="{href}">{question} →</a></aside>'

def reading_links(slug,body):
    for n,(path,_,_) in enumerate(steps,1):
        if path.split('#')[0] != '/'+slug:
            continue
        if n<len(steps) and steps[n][0].startswith('/'+slug+'#'):
            marker='<h2 id="'+steps[n][0].split('#')[1]+'">'
            assert marker in body
            body=body.replace(marker,trail(n)+marker)
        else:
            body+=trail(n)
    return body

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
<div><b>Explore</b><a href="/archive">Full-text archive</a><a href="/#research">Research library</a><a href="/programs">Research programs</a><a href="/guide">Field guide</a><a href="/experiments">Experiments</a></div>
<div><b>Participate</b><a href="/review">Independent review</a><a href="/debates">Open debates</a><a href="/contribute">Contribute</a><a href="/data">Data and code</a><a href="{repo}">GitHub ↗</a></div>
<div><b>Journal</b><a href="/about">Research standards</a><a href="/muqarrab-ali">Founder profile</a><a href="/updates">Revision history</a><a href="/feed.xml">RSS feed ↗</a></div></div>
<div class="row legal"><span>© 2026–2027 Appearinity Private Limited</span><a href="/contribute#reuse-and-attribution">Text and data · CC BY 4.0</a><a href="/LICENSE.txt">Code · MIT</a><a href="mailto:contact@appearinity.com">Contact ↗</a></div></div></footer>'''
catalog={}
company={"@type":"Organization","@id":"https://appearinity.com/#organization",
         "name":"Appearinity Private Limited","url":"https://appearinity.com/"}
org={"@type":"Organization","@id":base+"/#organization","name":"Appearinity Research",
     "url":base+"/","parentOrganization":company,"sameAs":[repo]}
css_version=hashlib.sha256((out/'site.css').read_bytes()).hexdigest()[:10]
js_version=hashlib.sha256((out/'figures.js').read_bytes()).hexdigest()[:10]
def page(slug,title,desc,body,ident=None,kind='mind',typ='',extra=None):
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
        date=publication(slug)
        meta.update({'@type':'ScholarlyArticle' if slug in ['transit','handoff','continuity','life','scent','memory'] else 'Article','headline':title,'author':org,'identifier':ident,'datePublished':date,'dateModified':modified(slug) if slug in revisions else date,'version':version(slug),'articleSection':typ,'license':'https://creativecommons.org/licenses/by/4.0/','encoding':{'@type':'MediaObject','encodingFormat':'application/pdf','contentUrl':base+'/'+slug+'.pdf'}})
        tags.update({'citation_title':title,'citation_author':org['name'],'citation_publication_date':date.replace('-','/'),'citation_technical_report_institution':'Appearinity Private Limited','citation_technical_report_number':ident,'citation_pdf_url':base+'/'+slug+'.pdf','citation_abstract_html_url':url,'citation_language':'en'})
        soup=BeautifulSoup(body,'html.parser')
        meta.update({'@id':url+'#article','mainEntityOfPage':url,
                     'isPartOf':{'@type':'WebSite','name':'Appearinity Research','url':base+'/'},
                     'contributor':{'@type':'Person','name':'Muqarrab Ali','url':base+'/muqarrab-ali'},
                     'citation':list(dict.fromkeys(a['href'] for a in soup.select('ol.refs a[href],.chapter a[href^="https://"]'))),
                     'abstract':ABSTRACTS.get(slug,desc)})
        tags.update({'citation_abstract':meta['abstract'],'robots':'max-image-preview:large'})
    if extra:
        meta.update(extra)
    search_title=title
    if slug in philosophy:
        _,search_title,topics,debate=philosophy[slug]
        meta.update({'articleSection':'Philosophy',
                     'about':[{'@type':'Thing','name':topic} for topic in topics],
                     'discussionUrl':base+'/debates#'+debate})
        tags.update({'twitter:title':search_title,'twitter:image:alt':title,'robots':'max-image-preview:large'})
    if slug=='404':
        image=base+'/social/index.jpg'
        meta['image']=image
        tags.update({'robots':'noindex','twitter:image':image})
    else:
        catalog[slug]=dict(title=title,desc=desc,ident=ident,kind=kind,typ=typ,url=url)
        if ident:
            catalog[slug].update(version=version(slug),published=date,modified=meta['dateModified'])
    og={'title':title+' · Appearinity Research','url':url,'description':desc,'image':image,'image:width':'1200','image:height':'630','image:alt':title,'type':'article' if ident else 'website','site_name':'Appearinity Research'}
    if slug in philosophy:
        og.update({'title':search_title})
    if ident:
        og.update({'article:published_time':date,'article:modified_time':meta['dateModified'],'article:section':meta['articleSection']})
    og={k if k.startswith('article:') else 'og:'+k:v for k,v in og.items()}
    fields=''.join(f'<meta name="{k}" content="{escape(v)}">' for k,v in tags.items())+''.join(f'<meta property="{prop}" content="{escape(v)}">' for prop,v in og.items())
    (out/(slug+'.html')).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(search_title)} — Appearinity Research</title>{fields}
<link rel="canonical" href="{url}"><link rel="alternate" type="application/rss+xml" title="Appearinity Research" href="/feed.xml"><link rel="icon" href="/mark.svg"><link rel="stylesheet" href="/site.css?v={css_version}"><script type="application/ld+json">{json.dumps(meta,ensure_ascii=False)}</script><script src="/figures.js?v={js_version}" defer></script></head>
<body>{head}<main id="main">{body}</main>{foot}</body></html>''')

def md(slug):
    text=Path('content/'+slug+'.md').read_text().replace('REPO',repo)
    html=markdown.markdown(text,extensions=['attr_list','toc','tables'])
    for name,label in [('founder','Founder’s perspective'),('evidence','Scientific evidence'),('hypothesis','Open hypothesis'),('demo','Company demonstration')]:
        html=html.replace(f'<strong>{label}.</strong>',f'<strong class="{name}">{label}.</strong>')
    return html

def record(slug,ident,title):
    v=version(slug)
    dates=stamp(publication(slug))
    if slug in revisions and modified(slug)!=publication(slug):
        dates+=' · Revised '+stamp(modified(slug))
    tag=edition if slug=='final-why' else 'v1.4.1' if slug=='nothingness' else 'v1.3.0' if slug=='memory' else 'v1.2.0' if slug=='scent' else 'v1.1.0' if slug in revisions else 'v1.0.0'
    bib='@techreport{Appearinity'+ident.replace('-','')+'2026,\n  author = {{Appearinity Research}},\n  title = {'+title+'},\n  institution = {Appearinity Private Limited},\n  year = {2026},\n  number = {'+ident+'},\n  note = {Version '+v+', working draft},\n  url = {'+base+'/'+slug+'}\n}\n'
    (out/'papers'/(slug+'.bib')).write_text(bib)
    return f'''<div class="by"><a class="citation_author" href="/about">Appearinity Research</a> · {dates} · {ident} · v{v}</div>
<div class="tools"><a class="download" href="/{slug}.pdf" download>Download PDF ↓</a><a href="#cite">Cite</a><a href="{repo}/blob/{tag}/content/{slug}.md">Source ↗</a><a href="/updates">History</a></div>
<div class="status">Working draft · AI-assisted · No external peer review</div>'''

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
    elif slug=='memory':
        data='<a href="/memory-lab">Browser experiment</a> · <a href="/data/ar14.zip">Source and logs (ZIP)</a> · <a href="/data#ar14">Replication instructions</a>. Both runs use synthetic inputs.'
    elif slug=='scent':
        data='<a href="/scent-lab">Browser experiment</a> · <a href="/data/ar13.zip">Python and data (ZIP)</a> · <a href="/data#ar13">Replication instructions</a>. All signals are synthetic.'
    elif slug in ['guide','time','light']:
        data='<a href="/models.py">Download Python models</a> for the illustrative calculations.'
    credit='Muqarrab Ali contributed the founding questions. Appearinity Research is the institutional author. AI assisted drafting and editing.'
    if slug=='final-why':
        credit='Muqarrab Ali contributed the questions, the courtroom and circle analogies, and the personal reflections on the Creator. Appearinity Research is the institutional author. AI assisted with drafting, editing and critical responses. The founder’s perspectives are paraphrases.'
    if slug=='nothingness':
        credit='Muqarrab Ali proposed the observer-independent hypothesis and the two-point diagram. Appearinity Research is the institutional author. AI assisted in reconstructing, challenging and editing the argument.'
    if slug in revisions and slug!='nothingness':
        credit+=' First-person passages are edited adaptations of the founder’s reflections.'
    if slug in ['handoff','transit','scent','memory']:
        credit+=' AI also assisted programming and analysis.'
    return f'''{refs}<section class="disclosure"><h2>Publication record</h2><p><strong>Contributions.</strong> {credit} <a href="/muqarrab-ali">Contributor profile</a>.</p>
<p><strong>Interests.</strong> Appearinity develops commercial AI tools, including Workspace and OIDUTS IDE. The company publishes this journal.</p>
<p><strong>Data and code.</strong> {data}</p>
<p>Original text and data · <a href="/contribute#reuse-and-attribution">CC BY 4.0</a> · <a href="/review">Review this publication</a> · <a href="/contribute">Report a correction</a></p></section>
<section id="cite"><h2>Cite this work</h2><p class="citation">Appearinity Research (2026). {escape(title)} {ident}, version {version(slug)}. Working draft. {base}/{slug}</p><div class="tools"><button id="copycite">Copy citation</button><a href="/papers/{slug}.bib" download>BibTeX ↓</a><a href="/{slug}.pdf" download>PDF ↓</a><a href="{repo}/issues/new?template=correction.md&amp;title={ident}%20">Report an issue ↗</a></div><span role="status" id="copymsg"></span></section>'''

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
path_banner=f'<a class="path-banner" href="/journey"><span class="label">Guided reading · 7 steps</span><strong>{journey_title}</strong><span class="txt">Explore the path {arrow}</span></a>'
home=f'''<div class="hero"><div class="wrap"><div class="copy"><div class="label">Featured essay · Philosophy · AR-P02</div>
<h1>Is there a<br>final <em>why?</em></h1>
<p>Imagine a book that explains the entire universe. You turn to the last page. Would you still have a question?</p>
<div class="actions"><a class="btn" href="/final-why">Read the essay {arrow}</a><a class="txt" href="#research">Explore the library ↓</a></div></div>
<figure class="labart"><canvas id="hero" tabindex="0" aria-label="A spiral of points returning at a different radius on each turn. Drag or use the arrow keys to rotate."></canvas><figcaption class="fig">Fig. 01 &nbsp; / &nbsp; Spiral of inquiry <button id="motion" aria-label="Pause figure">Ⅱ</button></figcaption></figure></div></div>
<div class="wrap"><div class="entryways"><a href="/programs"><b>Explore the universe {arrow}</b><span>Philosophy, physics, astronomy and the mind</span></a><a href="/experiments"><b>Run an experiment {arrow}</b><span>Interactive models of light, time and AI memory</span></a></div>{path_banner}</div>
<section class="wrap" id="research"><div class="row"><h2>Research library</h2><label class="lookup"><span class="sr">Search papers</span><input id="query" type="search" placeholder="Search publications" autocomplete="off"></label></div><a class="archive-link" href="/archive">Search full articles and open questions →</a><div class="row filter"><div class="options" aria-label="Filter by topic">'''
for topic in ['All', *programs]:
    home+=f'<button data-topic="{topic}" aria-pressed="{str(topic=="All").lower()}">{topic}</button>'
home+=f'</div><span id="count" role="status">{len(items)} publications</span></div><div class="grid">'
order=range(1,len(items)+1)
for i,num in enumerate(order):
    slug,kind,cat,typ,title,desc=items[num-1]
    ident=philosophy[slug][0] if slug in philosophy else f'AR-{num:02}'
    date=publication(slug)
    revision=f'<span>Revised {stamp(modified(slug))}</span>' if slug in revisions and modified(slug)!=date else ''
    art=f'<canvas aria-hidden="true" data-shape="{kind}"></canvas>'
    m=f'<div class="meta">{cat}<span>{typ}</span></div>'
    home+=f'<a href="/{slug}" class="tile" data-cat="{cat}"><figure>{art}<span class="idx">{ident}</span></figure>{m}<h3>{escape(title)}</h3><p>{escape(desc)}</p><div class="paper-date"><time datetime="{date}">{stamp(date)}</time><span>Working draft</span>{revision}</div><span class="txt">Read {typ.lower()} {arrow}</span></a>'
    body=reading_links(slug,md(slug))
    if slug=='nothingness':
        # Keep the complete thought experiment readable on paper and without JavaScript.
        scene=Path('content/hotel.html').read_text()
        assert body.count('<ol>')==1
        body=body.replace('<ol>',scene+'<ol class="stages" aria-live="polite">').replace('</ol>','</ol></section>')
        art=''
    if slug in ('handoff','transit'):
        body=body.replace('<p>{{results}}</p>',results(slug))
    nxt=items[order[(i+1)%len(order)]-1][0]
    if slug in ('scent','memory'):
        body=body.replace('<table>', '<div class="table-scroll" tabindex="0" role="region" aria-label="Results by condition"><table class="result-table">').replace('</table>','</table></div>')
    lab_links='<div class="tools"><a class="download" href="/scent-lab">Run experiment →</a><a href="#results">View results</a><a href="/data/ar13.zip" download>Code and data ↓</a></div>' if slug=='scent' else ''
    if slug=='memory':
        lab_links='<div class="tools"><a class="download" href="/memory-lab">Run all three phases →</a><a href="#results">View results</a><a href="/data/ar14.zip" download>Code and logs ↓</a></div>'
    abstract='<h2 class="abstract">Abstract</h2>' if slug in ABSTRACTS else ''
    back='<a class="back" href="/#research">← Research library</a>'
    lead=f'<p class="intro">{escape(ABSTRACTS.get(slug,desc))}</p>'
    cover=f'<figure class="cover">{art}</figure>'
    if slug in philosophy:
        back='<div class="crumbs" aria-label="Breadcrumb" itemscope itemtype="https://schema.org/BreadcrumbList">'
        for pos,(label,href) in enumerate([('Research library','/#research'),('Philosophy','/programs#philosophy'),(ident,'/'+slug)],1):
            back+=f'<span itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem"><a itemprop="item" href="{href}"><span itemprop="name">{label}</span></a><meta itemprop="position" content="{pos}"></span>'
        back+='</div>'
        lead='<div class="essay-links"><a href="#answer">Short answer</a><a href="#hotel">Try the experiment</a><a href="#model">The hypothesis</a><a href="#truthmakers">The disputed premise</a><a href="#faith">Islamic reflection</a></div>'
        if slug=='final-why':
            lead='<div class="essay-links"><a href="#answer">The lamp</a><a href="#reason">Reasons</a><a href="#meaning">Meaning</a><a href="#court">The courtroom</a><a href="#circle">The circle</a><a href="#creator">The Creator</a><a href="#fitrah">Fitrah</a></div>'
        body+='<div class="tools" id="share" hidden><button type="button" class="download">Share this essay ↗</button><span role="status"></span></div>'
        cover=''
    page(slug,title,desc,f'''<article class="article{' '+slug if slug in philosophy else ''}">{back}{m}<h1>{escape(title)}</h1>{record(slug,ident,title)}
    {abstract}{lead}{lab_links}{cover}{body}
    {notes(slug,ident,title,body)}<div class="end"><a class="txt" href="/#research">← All research</a><a class="txt" href="/{nxt}">Next publication {arrow}</a></div></article>''',ident,kind,typ)
home+='''</div><p hidden id="empty">No matches in this selection. <button>Clear search and filters</button></p></section>
<div class="band"><section class="wrap"><div class="label">Field guide · 13 chapters</div><div class="row"><div><h2>A field guide to the universe</h2><p>Follow light from a distant galaxy, compare clocks in motion and explore how astronomers search for life beyond Earth.</p></div><a class="btn" href="/guide">Read the guide →</a></div></section></div>
<section class="wrap participate"><div class="label">Participate</div><h2>Research in the open</h2><div class="grid">
<a href="/data"><h3>Reproduce a result ↗</h3><p>Run the Python studies and compare your output with our published data.</p></a>
<a href="/debates"><h3>Challenge an idea ↗</h3><p>Examine a premise, follow the objections and propose a way to settle the question.</p></a>
<a href="/review"><h3>Review a study ↗</h3><p>Check a result or challenge a claim in our memory simulations. We welcome independent reports.</p></a></div></section>'''
page('index','Philosophy, the universe and intelligence','Explore philosophy, physics and intelligence. Begin with a question about the limits of explanation, human curiosity and the Creator.',home,None,'spiral')
rows=''.join(f'<li><a href="{path}"><span class="idx">{i:02}</span><span><b>{label}</b><small>{question}</small></span>{arrow}</a></li>' for i,(path,label,question) in enumerate(steps,1))
journey=f'''<article class="article journey"><div class="label">Guided reading · 7 steps</div>
<h1>{journey_title}</h1>
<p class="intro">Start with a wall, follow a memory into a kitchen and design a test for a machine. Each question takes you to a passage in the research library.</p>
<a class="btn" href="{steps[0][0]}">Start reading {arrow}</a>
<ol class="steps">{rows}</ol>
<p>Follow a different path from the hotel to <a href="/nothingness">the possibility of absolute nothingness</a>.</p>
<h2>How to read the arguments</h2>
<p><strong>Scientific evidence</strong> links to observations or published work. The <strong>founder’s perspective</strong> presents Muqarrab Ali’s reflections in edited form. An <strong>open hypothesis</strong> is a possibility we are considering. Some questions about purpose or experience have no agreed test.</p>
<p>Have a different test in mind? <a href="/debates#feeling">Respond to the open debate on machine feelings</a>.</p></article>'''
page('journey',journey_title,'Follow seven questions about existence, perception and machine memory, from a wall to the smell of home.',journey,None,'scent')
def build_scent_lab():
    from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
    source=Path('studies/ar13')
    data=out/'data'
    files=['choices.csv','memories.json','sets.csv','summary.json']
    for name in files:
        (data/('ar13-'+name)).write_bytes((source/'run'/name).read_bytes())
    package=['README.md','simulate.py','verify.py','report.html.in','run/report.html']+['run/'+name for name in files]
    with ZipFile(data/'ar13.zip','w') as archive:
        for name in package+['LICENSE','RIGHTS.md']:
            file=source/name if name in package else Path(name)
            archive.writestr(ZipInfo(name, (2026,12,29,0,0,0)),file.read_bytes(),compress_type=ZIP_DEFLATED)
    html=Path('content/scent-lab.html').read_text().replace('REPO',repo)
    for key,name in [('UI_HASH','scent-lab.js'),('ENGINE_HASH','ar13.js')]:
        html=html.replace(key,hashlib.sha256((out/name).read_bytes()).hexdigest()[:10])
    html=html.replace('REFERENCE_JSON',(source/'run/summary.json').read_text())
    page('scent-lab','Same signal, different memories','Train a model on artificial signals, remove a memory and compare 35,000 decisions in your browser.',html,None,'scent')
build_scent_lab()
from studies.ar14.build import hosted
page('memory-lab','When memories matter · Interactive lab','Rerun three phases on memory, trust and choice in your browser. Compare two saved seeds or generate new results.',hosted(out,repo),None,'memory')
page('experiments','Interactive experiments','Run a memory simulation, compare clocks and photon energies or explore the order of events.',Path('content/lab.html').read_text(),'','time')
page('404','Page not found','Return to the library.','<article class="article"><h1>Page not found</h1><a class="btn" href="/">Return home</a></article>')
for slug,title,desc,shape in [
 ('review','Independent review','Review the AR-13 and AR-14 simulations, check the evidence or challenge an argument. Find the methods, logs and report form.','checks'),
 ('about','About the journal','Our standards for publication, review and corrections.','mind'),
 ('data','Data and code','Download scripts and reproducible tables for each computational study.','agent'),
 ('contribute','Contribute to the research','Submit a correction, propose a test or replicate a published result.','loop'),
 ('updates','Publication history','Review changes, editions and published corrections.','water'),
 ('muqarrab-ali','Muqarrab Ali','Founder of Appearinity Private Limited and originator of the journal’s research questions.','belief'),
 ('debates','Open questions and debates','Explore competing arguments and propose a response.','loop')]:
    page(slug,title,desc,'<article class="article prose"><div class="label">Appearinity Research</div>'+md(slug)+'</article>',None,shape)
body='<article class="article prose"><div class="label">Five programs</div><h1>Research programs</h1><p class="intro">What exists, who experiences it and how are the two connected? Follow a question through philosophy, the physical sciences, the study of minds and experiments with artificial intelligence.</p>'
body+='<p><a href="/final-why">Featured essay · Is there a final why? →</a></p>'
for n,(cat,(name,detail)) in enumerate(programs.items(),1):
    links=''.join(f'<li><a href="/{s}">{escape(h)}</a> · {t}</li>' for s,k,c,t,h,d in items if c==cat)
    body+=f'<section class="program" id="{cat.lower().replace(" ","-")}"><div class="label">Program 0{n}</div><h2>{name}</h2><p>{detail}</p><ul>{links}</ul></section>'
page('programs','Research programs','Explore our work on philosophy, consciousness, fundamental physics, astronomy and AI.',body+'</article>',None,'cosmos')
guide=render_guide()
title='A field guide to the universe'
guide=re.sub('<div class="by">.*?</div>',record('guide','AR-G01',title),guide,count=1)
guide=guide.replace('<div class="end">',notes('guide','AR-G01',title,guide)+'<div class="end">')
page('guide',title,'Explore light, spacetime, quantum physics and the search for life in 13 chapters with interactive models and primary sources.',guide,'AR-G01','cosmos','Field guide')
build_archive(out,catalog,base,page)
header=out/'_headers'
common=header.read_text().split('# Article canonical URLs')[0].rstrip()
header.write_text(common+'\n# Article canonical URLs\n'+''.join(
    f'/{prefix}{slug}.pdf\n  Link: <{r["url"]}>; rel="canonical"\n'
    for slug,r in catalog.items() if r['ident'] for prefix in ('','papers/')))
# Scholar expects a PDF beside its HTML page. Keep the previous public paths working.
for slug,r in catalog.items():
    source=out/'papers'/(slug+'.pdf')
    if r['ident'] and source.is_file():
        shutil.copyfile(source,out/source.name)
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{p["url"]}</loc><lastmod>{max(review_date,modified(slug)) if p["ident"] else modified(slug)}</lastmod></url>' for slug,p in catalog.items())+'</urlset>')
feed=''.join(f'<item><title>{escape(r["title"])}</title><link>{r["url"]}</link><description>{escape(r["desc"])}</description><guid>{r["url"]}</guid><pubDate>{rss_date(r["published"])}</pubDate></item>' for r in sorted(catalog.values(),key=lambda p:p.get('published',''),reverse=True) if r['ident'])
(out/'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Appearinity Research</title><link>{base}/</link><description>Working papers, simulations and open questions</description><atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/>{feed}</channel></rss>')
(out/'catalog.json').write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+'\n')
assets=sorted((out/'data').glob('*.*'))+[out/'models.py']
(out/'checksums.txt').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(out))+'\n' for p in assets))
