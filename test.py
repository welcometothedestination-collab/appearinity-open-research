"""Run from the project root after build.py and render.py."""
from pathlib import Path
import csv,tempfile,subprocess,sys,shutil,json
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
from render import ROOT,HOST,sync_playwright,route_local,launch

def validate_lab(tab, seeds=(13001,42001)):
    """Compare the actual downloads against Python at the published and a new seed."""
    tab.set_default_timeout(15000)
    tab.goto(HOST+'scent-lab')
    for seed in seeds:
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            if seed==13001:
                expected=Path('studies/ar13/run')
            else:
                expected=folder/'alternate'
                subprocess.run([sys.executable,'studies/ar13/simulate.py','--seed',str(seed),
                                '--out',expected],check=True,stdout=subprocess.DEVNULL)
            tab.fill('#seed',str(seed))
            tab.click('#generate .btn')
            tab.wait_for_function("seed => document.querySelector('#origin').textContent==='Your run · Seed '+seed",arg=seed)
            for selector,name in [('#summary','run.json'),('#download','run.csv')]:
                with tab.expect_download() as download:
                    tab.click(selector)
                download.value.save_as(folder/name)
            run=json.loads((folder/'run.json').read_text())
            reference=json.loads((expected/'summary.json').read_text())
            assert run['results']==reference['results']
            assert run['sets']==json.loads((expected/'memories.json').read_text())
            assert all(abs(a-b)<1e-10 for a,b in zip(run['settings']['weights'],reference['settings']['weights']))
            with (folder/'run.csv').open() as observed, (expected/'choices.csv').open() as saved:
                total=0
                for row,original in zip(csv.DictReader(observed),csv.DictReader(saved),strict=True):
                    closest=row.pop('closest_retrieved')
                    assert closest==original['retrieved'].split('|')[0]
                    assert all(original[k]==v for k,v in row.items()),(seed,total)
                    total+=1
                assert total==35000
            for mode in ['variation','stress','exact']:
                tab.click(f'[data-mode="{mode}"]')
                assert tab.inner_text('[data-arm="C"] b')==str(run['results'][mode]['successes']['C'])+' / 800'
            if seed==13001:
                tab.select_option('#arm','D')
                assert 'missed' in tab.inner_text('#verdict')
                tab.select_option('#arm','U')
                assert 'passed' in tab.inner_text('#verdict')
            tab.click('#miss')
            assert 'missed' in tab.inner_text('#verdict')
            tab.select_option('#cue','new')
            assert 'Unfamiliar' in tab.inner_text('#verdict')
            for width in (320,390,1280):
                tab.set_viewport_size(dict(width=width,height=900))
                assert tab.evaluate('document.documentElement.scrollWidth')<=width
            print('Browser results, choices and confidence intervals match Python',seed,flush=True)
    tab.click('#randomize')
    assert tab.input_value('#seed')!=str(seeds[-1])
    tab.click('#resetseed')
    assert tab.input_value('#seed')=='13001'


def validate_memory(tab,seeds=(14001,70421),offline=None):
    """Exercise all three panels and compare recomputed downloads with the archives."""
    root=Path('studies/ar14')
    url=offline or HOST+'memory-lab'
    tab.goto(url+'#phase-b')
    assert tab.locator('#tabs button[aria-pressed=true]').inner_text().startswith('14B')
    tab.click('#repeat')
    assert tab.input_value('#seed')=='70421'
    tab.click('#restore')
    assert tab.input_value('#seed')=='14001'
    for phase,n in enumerate([3,4,2]):
        tab.locator('#tabs button').nth(phase).click()
        assert tab.url.endswith('#phase-'+'abc'[phase])
        assert tab.locator('#pick button').count()==n
        for i in range(n):
            tab.locator('#pick button').nth(i).click()
            tab.locator('#groups').select_option(index=1)
            levels=tab.locator('#level option').count()
            assert levels>=1 and tab.locator('#level').is_disabled()==(levels==1)
            if levels>1:
                tab.locator('#level').select_option(index=levels-1)
            assert tab.locator('#plot .line').count() in (7,3)
            assert 'NaN' not in tab.inner_text('#plot')
            for width in (320,390,1280):
                tab.set_viewport_size({'width':width,'height':900})
                assert tab.evaluate('document.documentElement.scrollWidth')<=width
    tab.click('#other')
    assert tab.input_value('#seed')!='14001'
    tab.click('#start')
    tab.click('#stop')
    assert 'stopped' in tab.inner_text('#status')
    for seed in seeds:
        folder=root/('run' if seed==14001 else 'replication')
        tab.fill('#seed',str(seed))
        tab.click('#start')
        tab.wait_for_function("!document.querySelector('#start').disabled",timeout=180000)
        assert 'All three phases complete' in tab.inner_text('#status'),tab.inner_text('#status')
        assert str(seed) in tab.inner_text('#decision-count')
        for ext in ('csv','json'):
            with tab.expect_download() as d:
                tab.click('#'+ext)
            actual=d.value.path().read_text()
            assert d.value.suggested_filename==f'AR14-{seed}.{ext}'
            if ext=='csv':
                assert actual.strip()==(folder/'rates.csv').read_text().strip()
            else:
                result=json.loads(actual)
                expected=json.loads((folder/'summary.json').read_text())
                for key in ['seed','worlds','counts','rates','contrasts']:
                    assert result[key]==expected[key],key
        print('AR-14 browser rates, contrasts and exports verified',seed,flush=True)


def validate():
    catalog=json.loads((ROOT/'catalog.json').read_text())
    papers=[s for s in catalog if catalog[s]['ident']]
    assert len(ET.parse(ROOT/'sitemap.xml').getroot())==len(catalog)
    assert len(ET.parse(ROOT/'feed.xml').findall('channel/item'))==len(papers)
    records=json.loads((ROOT/'full-text.json').read_text())['records']
    by_url={r['url']:r for r in records}
    assert len(by_url)==len(records)
    plain=(ROOT/'full-text.txt').read_text()
    for rec in records:
        assert rec['title'] in plain and rec['text'] in plain
    assert 'Chapter 13' in by_url[HOST+'guide']['text']
    for f in ROOT.glob('*.html'):
        soup=BeautifulSoup(f.read_text(),'html.parser')
        assert len(soup.select('h1'))==1,f
        assert '{{' not in soup.get_text(),f
        assert json.loads(soup.select_one('[type="application/ld+json"]').string)['url']==soup.select_one('[rel=canonical]')['href']
        metadata=json.loads(soup.select_one('[type="application/ld+json"]').string)
        publisher=metadata['publisher']
        assert publisher['parentOrganization']['url']=='https://appearinity.com/',f
        assert 'https://github.com/welcometothedestination-collab/appearinity-open-research' in publisher['sameAs']
        assert not soup.select('script[src*="cloudflareinsights.com"]')
        if f.stem=='index':
            cards=soup.select('a.tile')
            assert [c.select_one('.idx').text for c in cards]==[f'AR-{n:02}' for n in range(1,15)]+['AR-P01','AR-P02']
            assert soup.select_one('.hero .btn')['href']=='/final-why'
            for c in cards:
                paper=BeautifulSoup((ROOT/(c['href'][1:]+'.html')).read_text(),'html.parser')
                record=json.loads(paper.select_one('[type="application/ld+json"]').string)
                assert c.select_one('time')['datetime']==record['datePublished']
                assert c.select_one('.paper-date span').text=='Working draft'
        if f.stem=='archive':
            assert metadata['mainEntity']['numberOfItems']==len(records)==len(soup.select('.entry'))
        if f.stem=='debates':
            for heading in soup.select('article h2'):
                assert by_url[HOST+'debates#'+heading['id']]['title']==heading.get_text(strip=True)
        if f.stem in papers:
            entry=by_url[metadata['url']]
            assert entry['title']==metadata['headline']==soup.h1.text==soup.select_one('[name=citation_title]')['content']
            assert entry['pdf']==soup.select_one('[name=citation_pdf_url]')['content']
            assert entry['pdf']==metadata['url']+'.pdf'==metadata['encoding']['contentUrl']
            assert soup.select_one('.citation_author').get_text(strip=True)==soup.select_one('[name=citation_author]')['content']
            pdf=ROOT/(f.stem+'.pdf')
            assert 0<pdf.stat().st_size<5_000_000
            assert pdf.read_bytes()==(ROOT/'papers'/pdf.name).read_bytes()
            assert soup.select_one(f'a[href="/{pdf.name}"]')
            assert entry['question'] and len(entry['text'])>500
            if metadata['@type']=='ScholarlyArticle':
                assert metadata['abstract']==soup.select_one('p.intro').text

            assert (ROOT/'papers'/(f.stem+'.pdf')).read_bytes().startswith(b'%PDF')
            assert soup.select_one('meta[name="citation_pdf_url"]')
            v=metadata['version']
            assert 'Version '+v+',' in (ROOT/'papers'/(f.stem+'.bib')).read_text()
            assert 'version '+v+'.' in soup.select_one('.citation').text
            assert metadata['datePublished']<=metadata['dateModified']
            if f.stem=='final-why':
                assert metadata['identifier']=='AR-P02' and metadata['datePublished']=='2026-12-31'
                assert metadata['discussionUrl']==HOST+'debates#final-why'
                assert soup.select_one('a[href*="/blob/v1.5.0/content/final-why.md"]')
                assert v=='1.0' and len(soup.select('.lamp-study details'))==4
                assert soup.select_one('#faith') and soup.select_one('#fitrah')
                assert 'https://quran.com/30/30' in metadata['citation']
            if f.stem=='nothingness':
                assert metadata['identifier']=='AR-P01' and metadata['datePublished']=='2026-12-30'
                assert soup.select_one('a[href*="/blob/v1.4.1/content/nothingness.md"]')
                assert len(soup.select('.hotel .stages li'))==5
                assert v=='1.1' and metadata['mainEntityOfPage']==metadata['url']
                assert '/truthmakers/' in ' '.join(metadata['citation'])
                assert 'B depends on A' in soup.select_one('.relation').text
                assert soup.select_one('#answer') and soup.select_one('#truthmakers')
                assert len(soup.select('.crumbs [itemprop="item"]'))==3
                assert soup.title.text!=BeautifulSoup((ROOT/'index.html').read_text(),'html.parser').title.text
            if f.stem=='memory':
                assert metadata['identifier']=='AR-14' and v=='1.0'
                assert soup.select_one('a[href*="/blob/v1.3.0/content/memory.md"]')
                assert soup.select_one('a.download[href="/memory-lab"]')
            if f.stem in ('silence','loop','consciousness','scent'):
                assert metadata['dateModified']==('2026-12-29' if f.stem=='scent' else '2026-12-28')
                assert v=='1.1'
                tag='v1.2.0' if f.stem=='scent' else 'v1.1.0'
                assert soup.select_one(f'a[href*="/blob/{tag}/content/"]')
                for label in ('founder','evidence','hypothesis'):
                    assert soup.select_one('.'+label), (f,label)
        ids=[e['id'] for e in soup.select('[id]')]
        assert len(set(ids))==len(ids),f
        for el in soup.select('[href],[src],meta[property="og:image"]'):
            link=el.get('href') or el.get('src') or el['content']
            if link.startswith(HOST):
                link='/'+link[len(HOST):]
            if link.startswith(('http','mailto:')):continue
            name,_,anchor=link.split('?')[0].partition('#')
            file=ROOT/(name.lstrip('/') or 'index') if name else f
            if not file.suffix:file=file.with_suffix('.html')
            assert file.is_file(),(f,link)
            if anchor:assert 'id="'+anchor+'"' in file.read_text(),(f,link)
    with tempfile.TemporaryDirectory() as temp:
        for study in ['handoff','transit']:
            path=shutil.copy(ROOT/'data'/(study+'.py'),temp)
            subprocess.run([sys.executable,path],check=True)
            assert Path(path).with_suffix('.csv').read_bytes()==(ROOT/'data'/(study+'.csv')).read_bytes()
    subprocess.run([sys.executable,'verify.py'],cwd='studies/ar14',check=True)
    subprocess.run([sys.executable,'studies/ar13/verify.py'],check=True)
    subprocess.run([sys.executable,ROOT/'models.py'],check=True)
    print('Links, metadata and calculations valid',flush=True)
    with sync_playwright() as p:
        browser=launch(p)
        tab=browser.new_page(reduced_motion='reduce')
        errors=[]
        tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.context.route('**/*',route_local)
        for item in catalog.values():
            tab.goto(item['url'])
            tab.evaluate('document.fonts.ready')
            for width in (1440,1280,1121,1100,1024,960,959,768,390,320):
                tab.set_viewport_size(dict(width=width,height=900))
                assert tab.evaluate('document.documentElement.scrollWidth')<=width,(item['url'],width)
                assert tab.locator('#nav').is_visible()==(width>=960),(item['url'],width)
                assert tab.locator('.menu').is_visible()==(width<960),(item['url'],width)
                if width>=960:
                    assert tab.locator('#nav').evaluate('e=>e.getBoundingClientRect().right<=innerWidth && e.getBoundingClientRect().left>document.querySelector("header .brand").getBoundingClientRect().right'),(item['url'],width)
        tab.goto(HOST+'archive')
        tab.fill('#archive-query','truthmaker maximalism')
        assert tab.locator('#nothingness mark').count()==1
        tab.fill('#archive-query','two falling balls')
        assert tab.locator('#debates-earth-radius mark').count()==1
        tab.fill('#archive-query','_____')
        assert tab.locator('.entry:visible').count()==0
        tab.fill('#archive-query','')
        assert tab.locator('.entry:visible').count()==len(records)
        tab.goto(HOST)
        tab.locator('.menu').click()
        assert tab.locator('nav').is_visible()
        tab.keyboard.press('Escape')
        assert not tab.locator('nav').is_visible()
        tab.locator('[data-topic="AI systems"]').click()
        assert tab.locator('.tile:visible').count()==5
        tab.locator('#query').fill('AR-11')
        assert tab.locator('.tile:visible').count()==1
        tab.locator('#query').fill('nonsense')
        tab.locator('#empty button').click()
        assert tab.locator('.tile:visible').count()==16
        tab.locator('[data-topic="Philosophy"]').click()
        assert tab.locator('.tile:visible').count()==2
        tab.locator('.hero .btn').click()
        tab.wait_for_url(HOST+'final-why')
        assert tab.locator('.lamp-study details[open]').count()==1
        tab.locator('.lamp-study summary').nth(2).click()
        assert tab.locator('.lamp-study p').nth(2).is_visible()
        tab.emulate_media(media='print')
        assert tab.locator('.lamp-study p:visible').count()==4
        tab.emulate_media(media='screen')
        tab.locator('a[href="/debates#final-why"]').click()
        tab.wait_for_url(HOST+'debates#final-why')
        assert tab.locator('a:has-text("Respond to D-06")').count()==1
        tab.goto(HOST+'nothingness')
        for i in range(1,6):
            assert tab.locator('.hotel').get_attribute('data-step')==str(i)
            assert tab.locator('.stages li:visible').count()==1
            assert tab.locator('.stages li').nth(i-1).is_visible()
            tab.locator('.advance').click()
        assert tab.locator('.previous').is_disabled()
        tab.locator('.advance').click()
        tab.locator('.previous').click()
        assert tab.locator('.stages li').first.is_visible()
        tab.emulate_media(media='print')
        assert tab.locator('.stages li:visible').count()==5
        tab.emulate_media(media='screen')
        tab.locator('a[href="/debates#absence"]').click()
        tab.wait_for_url(HOST+'debates#absence')
        assert tab.locator('a:has-text("Respond to D-05")').count()==1
        tab.goto(HOST)
        tab.locator('#query').fill('scent')
        assert tab.locator('.tile:visible').count()==1
        tab.locator('.path-banner').click()
        paths=tab.locator('.steps a').evaluate_all('links=>links.map(a=>a.href)')
        assert len(paths)==7
        tab.locator('.journey .btn').click()
        for i,url in enumerate(paths,1):
            tab.wait_for_url(url,timeout=4000)
            tab.locator('.trail').filter(has_text=f'{i} of 7').locator('a').last.click()
        tab.wait_for_url(HOST+'debates#feeling')
        assert tab.locator('a:has-text("Respond to D-04")').count()==1
        tab.goto(HOST+'handoff')
        tab.locator('#copycite').click()
        tab.wait_for_function("document.querySelector('#copymsg').textContent.length>0",timeout=3000)
        tab.goto(HOST+'guide')
        assert tab.locator('.chapter').count()==13
        tab.locator('[data-z="99"]').click()
        assert '16400' in tab.locator('#redresults').inner_text()
        tab.goto(HOST+'experiments')
        tab.locator('#trip').select_option('100')
        assert 'Earth' in tab.locator('#tr').inner_text()
        validate_lab(tab)
        validate_memory(tab)
        assert not errors,errors
        browser.close()
    print('Responsive layouts and controls passed')

if __name__=='__main__':validate()
