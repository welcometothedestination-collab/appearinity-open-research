"""Build the public reading index from the same HTML that readers receive."""
import json
from html import escape
from pathlib import Path
from bs4 import BeautifulSoup

QUESTIONS=json.loads(Path('content/questions.json').read_text())
ABSTRACTS={
    'continuity':'We propose a test of instruction retention during a model switch. A second agent inherits a revised delivery rule and a restriction on publishing. We would compare a transcript with a structured record of the active rules, scoring behavior, permissions and cost. The benchmark has yet to run.',
    'life':'We propose using paired transits of TRAPPIST-1 e and b to estimate changes in the star. A blind comparison would test whether weighting visits improves recovery of injected atmospheric signals at a fixed false-alarm rate. This proposal reports no detection.',
    'handoff':'We tested three ways to check a revised checkout rule on 180 deliberately faulty implementations and 30 correct controls. A single price check caught no faults. Three price checks caught 90. Six checks including state and permissions caught all 180. These results apply to the six fault types we designed.',
    'transit':'We simulated 12 observing visits to test how errors in noise estimates affect signal recovery. Relative to equal weighting, accurate estimates improved recovery by 43.59 percentage points. Reversing the estimates reduced it by 34.39 points. Applying this method to telescope data requires an independent check on the estimates.',
    'scent':'We compared how models used synthetic sensory associations across 35,000 decisions. Removing one association reduced successful matches from 800 to 349 pairs. A simple lookup matched the trained model. This test measures the use of stored associations and leaves subjective experience open.',
    'memory':'We tested how learned priorities affect retention, choice and trust in three simulations. Each of two runs contained 5,349,888 decisions. At equal payoffs in the reference run, the model approached a positive cue 76.90% of the time and a negative cue 23.41% of the time. These choices alone cannot establish felt emotion.'
}

def plain_text(node):
    for el in node.select('svg,script,style,canvas,button,select,.tools,.trail,.end,.crumbs,.essay-links,.back,.hotel-screen,.meta,.by,.status,#copymsg,#contents'):
        if el.parent:
            el.decompose()
    for el in node.select('a[href]'):
        if el['href'].startswith('https://'):
            el.append(' <'+el['href']+'>')
    for el in node.select('p,h1,h2,h3,h4,li,summary,figcaption,tr,div,section,aside,br'):
        el.insert_before('\n')
        el.insert_after('\n')
    for el in node.select('td,th'):
        el.insert_after(' | ')
    return '\n'.join(' '.join(line.split()) for line in node.get_text().splitlines() if line.strip())

def build_archive(out, catalog, base, page):
    records=[]
    for slug,item in catalog.items():
        if not item['ident']:
            continue
        article=BeautifulSoup((out/(slug+'.html')).read_text(),'html.parser').article
        records.append(dict(item,question=QUESTIONS[slug],text=plain_text(article),
                            pdf=base+'/papers/'+slug+'.pdf',bib=base+'/papers/'+slug+'.bib'))
    assert set(QUESTIONS)=={row['url'].split('/')[-1] for row in records}
    records.sort(key=lambda row:row['published'],reverse=True)
    debates=BeautifulSoup((out/'debates.html').read_text(),'html.parser').article
    headings=list(debates.find_all('h2'))
    for heading in headings:
        section=BeautifulSoup('','html.parser')
        for sibling in list(heading.next_siblings):
            if sibling.name=='h2':
                break
            section.append(sibling.extract())
        text=plain_text(section)
        code,_,status=text.splitlines()[0].partition(' · ')
        records.append(dict(ident=code,title=heading.get_text(strip=True),typ=status,
                            url=base+'/debates#'+heading['id'],text=text))
    terms='AI-assisted working drafts and editorial discussions. No external peer review. Original text licensed under CC BY 4.0.'
    export=dict(publisher='Appearinity Research',url=base+'/archive',notice=terms,
                license='https://creativecommons.org/licenses/by/4.0/',records=records)
    (out/'full-text.json').write_text(json.dumps(export,indent=2,ensure_ascii=False)+'\n')
    lines=['Appearinity Research',base+'/archive',terms,export['license']]
    cards=[]
    for rec in records:
        code,title,url=rec['ident'],rec['title'],rec['url']
        lines+=['','='*64,code+' · '+title,url]
        links=''
        if 'pdf' in rec:
            lines.extend([rec['published']+' · v'+rec['version'],rec['pdf'],rec['question']])
            slug=url.split('/')[-1]
            links=f'<a href="/papers/{slug}.pdf">PDF</a><a href="/papers/{slug}.bib" download>BibTeX</a>'
            label=rec['typ']+' · '+rec['published']
            detail=f'<p>{escape(rec["desc"])}</p><p><b>Question</b> {escape(rec["question"])}</p>'
        else:
            label=rec['typ']
            detail='<p>'+escape(rec['text'].splitlines()[1])+'</p>'
        lines+=['',rec['text']]
        target=url.removeprefix(base)
        cards.append(f'''<section class="entry" id="{target.lstrip('/').replace('#','-')}">
          <div class="label">{escape(code)} · {escape(label)}</div>
          <h2><a href="{target}">{escape(title)}</a></h2>{detail}
          <p class="excerpt" hidden></p>
          <div class="entry-links"><a href="{target}">Read {'publication' if links else 'discussion'} →</a>{links}</div></section>''')
    (out/'full-text.txt').write_text('\n'.join(lines)+'\n')
    count=len(records)-len(headings)
    body=f'''<article class="article archive">
      <div class="label">Appearinity Research · Open access</div>
      <h1>Research archive</h1>
      <p class="intro">Search {count} publications and {len(headings)} discussions. Follow each question to the argument, evidence and limits of the work.</p>
      <p class="by">{terms}</p>
      <div class="entry-links"><a href="/full-text.txt">Read all as text</a><a href="/full-text.json" download>Download JSON ↓</a><a href="/feed.xml">RSS</a></div>
      <div class="archive-search" hidden>
        <label for="archive-query">Search full text</label>
        <input type="search" id="archive-query" placeholder="Try truthmaker, AR-14 or free fall" autocomplete="off">
        <div role="status" id="archive-count"></div>
      </div>
      <noscript>Use your browser’s Find command in the text edition to search every passage.</noscript>
      {''.join(cards)}
      <a class="txt" href="#main">Back to search ↑</a></article>'''
    listing={'@type':'ItemList','numberOfItems':len(records),'itemListElement':[
        {'@type':'ListItem','position':i,'name':r['title'],'url':r['url']} for i,r in enumerate(records,1)]}
    page('archive','Research archive','Search full articles, study results and unresolved questions across five research programs. Read the discussions or download the complete text.',body,None,'loop',extra={'@type':'CollectionPage','mainEntity':listing})
