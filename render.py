"""Render paper PDFs and share cards from local source files only."""
from pathlib import Path
from html import escape
import json, shutil, os
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT=Path('public').resolve()
HOST='https://research.appearinity.com/'
def route_local(route):
    req=route.request.url
    if not req.startswith(HOST):
        return route.abort()
    path=urlsplit(req).path.lstrip('/') or 'index'
    if '.' not in path:
        path+='.html'
    file=(ROOT/path).resolve()
    if file.is_relative_to(ROOT) and file.is_file():
        return route.fulfill(path=file)
    route.fulfill(status=404,body='Missing file')

def launch(p):
    return p.chromium.launch(executable_path=os.getenv('CHROME_PATH') or shutil.which('google-chrome'))

def render(only=None):
    with sync_playwright() as p:
        browser=launch(p)
        tab=browser.new_page(viewport={'width':1200,'height':630}, reduced_motion='reduce')
        tab.route('**/*',route_local)
        for slug,item in json.loads((ROOT/'catalog.json').read_text()).items():
            if only and slug not in only:
                continue
            tab.goto(item['url'])
            tab.evaluate('document.fonts.ready')
            if item['ident']:
                header='<div style="font:10px Arial;color:#244cca;width:100%;margin:0 18mm;border-bottom:1px solid #bfcce3;padding:0 0 8px;display:flex;justify-content:space-between"><b>APPEARINITY RESEARCH</b><span>'+item['ident']+' &nbsp; / &nbsp; VERSION '+item['version']+'</span></div>'
                footer='<div style="font:10px Arial;color:#455475;width:100%;margin:0 18mm;border-top:1px solid #bfcce3;padding:8px 0 0;display:flex;justify-content:space-between"><span>research.appearinity.com/'+slug+' &nbsp; · &nbsp; Working draft</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'
                tab.pdf(path=ROOT/'papers'/(slug+'.pdf'),format='A4',margin={'left':'18mm','right':'18mm','top':'22mm','bottom':'22mm'},print_background=True,display_header_footer=True,header_template=header,footer_template=footer,tagged=True,outline=True)
                shutil.copyfile(ROOT/'papers'/(slug+'.pdf'), ROOT/(slug+'.pdf'))
            # Use the journal's original canvas art on each social card.
            title=escape(item['title'])
            html=f'''<!doctype html><html lang="en"><head><base href="{HOST}"><link rel="stylesheet" href="/site.css">
            <style>body{{width:1200px;height:630px;background:#f6f9ff}}main{{width:680px;height:630px;padding:53px 0 48px 53px;display:flex;flex-direction:column;justify-content:space-between}}canvas{{position:absolute;right:0;top:0;width:465px;height:630px}}h1{{font-size:70px;line-height:1.05;text-wrap:balance}}.brand{{display:flex;align-items:center;font-size:28px}}.label{{font-size:16px}}</style></head>
            <body><main><div class="brand"><img src="/mark.svg" alt="">Appearinity <span>Research</span></div><h1>{title}</h1><div class="label">{item['ident'] or 'Open research'} · {item['typ'] or 'research.appearinity.com'}</div></main><canvas data-shape="{item['kind']}"></canvas><nav></nav><script src="/figures.js"></script></body></html>'''
            tab.goto('about:blank')
            tab.set_content(html, wait_until='load')
            tab.evaluate('document.fonts.ready')
            assert tab.locator('canvas').evaluate('e=>e.width===465 && e.getContext("2d").getImageData(0,0,1,1).data[3]>0'),slug
            assert tab.locator('main').evaluate('e=>e.scrollHeight<=630'),slug
            tab.screenshot(path=ROOT/'social'/(slug+'.jpg'),type='jpeg',quality=84)
            print(slug,flush=True)
        browser.close()

if __name__=='__main__':
    render()
