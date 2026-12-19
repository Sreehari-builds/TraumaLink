"""End-to-end test against a fresh, temporary copy. Requires Playwright."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:8765/'
parser = argparse.ArgumentParser()
parser.add_argument('--screenshots', type=Path)
parser.add_argument('--runs', type=int, default=1)
args = parser.parse_args()
if args.screenshots:
    args.screenshots.mkdir(parents=True, exist_ok=True)

def state():
    with urllib.request.urlopen(URL+'state', timeout=2) as r:
        return json.load(r)

def go_click(page, name):
    page.get_by_text(name, exact=True).first.click()

def ready(page, name):
    expect(page.get_by_text(name, exact=True).first).to_be_visible(timeout=6000)

def snap(page, name):
    if args.screenshots:
        page.screenshot(path=str(args.screenshots / (name+'.png')), animations='disabled')

def badge(page, name):
    expect(page.locator('.pill').filter(has_text=name).first).to_be_visible(timeout=6000)

def test(browser):
    ctx = browser.new_context(viewport={'width':1440,'height':1000})
    a, h, n = ctx.new_page(), ctx.new_page(), ctx.new_page()
    errors = []
    for page in [a,h,n]:
        page.set_default_timeout(6000)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('dialog', lambda d: d.accept())
        page.goto(URL)
        ready(page,'Choose your portal')
    snap(a,'01-home')
    go_click(a,'Admin'); go_click(a,'Reset demo'); ready(a,'Demo restored')
    go_click(h,'Hospital'); expect(h.get_by_role('heading',name='Harbour Medical Centre')).to_be_visible()
    n.goto(URL+'#hospital/3'); expect(n.get_by_role('heading',name='Northstar General')).to_be_visible()
    go_click(a,'Public'); go_click(a,'Fill sample report'); snap(a,'02-report')
    go_click(a,'Submit incident'); a.wait_for_url('**/#public/1001')
    go_click(a,'Ambulance'); go_click(a,'Open incident'); go_click(a,'Register patient')
    a.locator('[aria-label="Front Head"]').click()
    a.locator('[name="Injury type"]').fill('Sample bruise')
    a.locator('[name=Name]').fill('Demo Patient')
    a.locator('[name=Age]').fill('28')
    snap(a,'03-assessment')
    go_click(a,'Save assessment'); ready(a,'Send hospital requests')
    t=time.monotonic()
    go_click(a,'Send hospital requests'); ready(h,'Accept')
    request_ms=round((time.monotonic()-t)*1000)
    ready(n,'Accept')
    assert not state()['c'][0].get('dest')
    assert not h.get_by_text('Demo Patient',exact=True).is_visible()
    snap(h,'04-hospital-request')
    go_click(h,'Decline'); badge(a,'Declined')
    h.locator('select').first.select_option('2'); ready(h,'Accept')
    t=time.monotonic(); go_click(h,'Accept'); ready(a,'Confirm destination')
    acceptance_ms=round((time.monotonic()-t)*1000)
    snap(a,'05-hospital-response')
    go_click(a,'Confirm destination'); ready(a,'Start transport')
    assert state()['c'][0]['dest']==2
    assert state()['c'][0]['req']['3']=='Cancelled'
    ready(n,'No incoming requests.')
    n.goto(URL+'#hospital/1'); badge(n,'Declined')
    assert not n.get_by_text('Demo Patient',exact=True).is_visible()
    assert not n.get_by_text('Complete handover',exact=True).is_visible()
    go_click(a,'Start transport'); ready(a,'Mark arrived')
    go_click(a,'Mark arrived'); ready(h,'Complete handover')
    go_click(h,'Complete handover'); badge(a,'Completed')
    a.reload(); badge(a,'Completed')
    expect(a.get_by_text('Head · Sample bruise',exact=False)).to_be_visible()
    go_click(a,'Admin'); ready(a,'Admin dashboard'); snap(a,'06-completed')
    go_click(a,'Add hospital')
    for k in ['Name','Emergency beds','ICU beds','Travel minutes']:
        a.locator('[name="'+k+'"]').fill('4')
    go_click(a,'Save hospital')
    expect(a.get_by_text('4 hospitals',exact=False)).to_be_visible()
    go_click(a,'Remove')
    # Remove may select a confirmed destination only if ordering changes.
    expect(a.get_by_text('3 hospitals',exact=False)).to_be_visible()
    # Confirm a version conflict is rejected.
    old=state()
    req=urllib.request.Request(URL+'state',json.dumps(old).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req) as r: assert r.status==200
    try:
        urllib.request.urlopen(req)
        raise AssertionError('stale write accepted')
    except urllib.error.HTTPError as e:
        assert e.code==409
    go_click(a,'Reset demo'); ready(a,'Demo restored')
    assert not state()['c']
    assert not errors, errors
    ctx.close()
    return {'request_visible_ms':request_ms,'acceptance_visible_ms':acceptance_ms}

if __name__ == '__main__':
    # Avoid resetting an existing demo instance.
    try:
        state()
    except OSError:
        pass
    else:
        sys.exit('Stop any running TraumaLink server on port 8765 before testing.')
    with tempfile.TemporaryDirectory() as tmp:
        for file in ['index.html','server.py']:
            shutil.copy(ROOT/file,tmp)
        server=subprocess.Popen([sys.executable,str(Path(tmp)/'server.py'),'--quiet'],cwd=tmp)
        try:
            for _ in range(60):
                try:
                    state()
                    break
                except OSError:
                    time.sleep(.1)
            else:
                raise RuntimeError('Server did not start')
            with sync_playwright() as p:
                options={}
                if os.environ.get('CHROMIUM_PATH'):
                    options['executable_path']=os.environ['CHROMIUM_PATH']
                browser=p.chromium.launch(**options)
                results=[test(browser) for _ in range(args.runs)]
                print(json.dumps({'passed_runs':len(results),'measurements':results},indent=2))
                browser.close()
        finally:
            server.terminate()
            server.wait(timeout=5)
