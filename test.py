"""Run from the project root after build.py and render.py."""
from pathlib import Path
import tempfile,subprocess,sys,shutil,json
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
from render import ROOT,HOST,sync_playwright,route_local,launch

def validate():
    catalog=json.loads((ROOT/'catalog.json').read_text())
    papers=[s for s in catalog if catalog[s]['ident']]
    assert len(ET.parse(ROOT/'sitemap.xml').getroot())==len(catalog)
    assert len(ET.parse(ROOT/'feed.xml').findall('channel/item'))==len(papers)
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
            assert [c.select_one('.idx').text for c in cards]==[f'AR-{n:02}' for n in range(1,14)]
            for c in cards:
                paper=BeautifulSoup((ROOT/(c['href'][1:]+'.html')).read_text(),'html.parser')
                record=json.loads(paper.select_one('[type="application/ld+json"]').string)
                assert c.select_one('time')['datetime']==record['datePublished']
                assert c.select_one('.paper-date span').text=='Working draft'
        if f.stem in papers:
            assert (ROOT/'papers'/(f.stem+'.pdf')).read_bytes().startswith(b'%PDF')
            assert soup.select_one('meta[name="citation_pdf_url"]')
            v=metadata['version']
            assert 'Version '+v+',' in (ROOT/'papers'/(f.stem+'.bib')).read_text()
            assert 'version '+v+'.' in soup.select_one('.citation').text
            assert metadata['datePublished']<=metadata['dateModified']
            if f.stem in ('silence','loop','consciousness','scent'):
                assert metadata['dateModified']=='2026-12-28'
                assert v==('1.0' if f.stem=='scent' else '1.1')
                assert soup.select_one('a[href*="/blob/v1.1.0/content/"]')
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
    subprocess.run([sys.executable,ROOT/'models.py'],check=True)
    print('Links, metadata and calculations valid',flush=True)
    with sync_playwright() as p:
        browser=launch(p)
        tab=browser.new_page(reduced_motion='reduce')
        errors=[]
        tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.route('**/*',route_local)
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
        tab.goto(HOST)
        tab.locator('.menu').click()
        assert tab.locator('nav').is_visible()
        tab.keyboard.press('Escape')
        assert not tab.locator('nav').is_visible()
        tab.locator('[data-topic="AI systems"]').click()
        assert tab.locator('.tile:visible').count()==4
        tab.locator('#query').fill('AR-11')
        assert tab.locator('.tile:visible').count()==1
        tab.locator('#query').fill('nonsense')
        tab.locator('#empty button').click()
        assert tab.locator('.tile:visible').count()==13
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
        assert not errors,errors
        browser.close()
    print('Responsive layouts and controls passed')

if __name__=='__main__':validate()
