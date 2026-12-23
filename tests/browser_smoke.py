"""Verify navigation, comparison, saved link state and the native records at phone widths."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from urllib.parse import parse_qs, unquote, urlparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]

def run():
    records = {r['number']: r for r in json.loads((ROOT / 'data/register.json').read_text())['records']}
    arm_records = [r for r in records.values() if 'CANADARM' in r['name']]
    selected_status = records['2060180']['status']
    with TemporaryDirectory() as tmp:
        (Path(tmp)/'trademarktrail').symlink_to(ROOT/'dist',target_is_directory=True)
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=tmp))
        thread=Thread(target=server.serve_forever,daemon=True);thread.start()
        base=f'http://127.0.0.1:{server.server_port}/trademarktrail/'
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),args=['--no-sandbox'])
                page=browser.new_page(viewport={'width':1280,'height':900})
                page.goto(base)
                expect(page.get_by_role('heading',name='Follow a Canadian trademark')).to_be_visible()
                expect(page.get_by_label('First mark')).to_have_value('0871883')
                expect(page.get_by_label('Second mark')).to_have_value('0607708')
                page.get_by_label('Find a mark or number').fill('CANADARM')
                expect(page.locator('[data-mark]:visible')).to_have_count(len(arm_records))
                page.get_by_label('CIPO status').select_option(selected_status)
                expect(page.locator('[data-mark]:visible')).to_have_count(sum(r['status'] == selected_status for r in arm_records))
                page.reload()
                expect(page.locator('[data-mark]:visible')).to_have_count(sum(r['status'] == selected_status for r in arm_records))
                page.get_by_label('First mark').select_option('0607708')
                page.get_by_label('Second mark').select_option('0871883')
                expect(page.locator('[data-field="status"]').nth(0)).to_have_text(records['0607708']['status'])
                expect(page.locator('[data-field="status"]').nth(1)).to_have_text(records['0871883']['status'])
                expect(page.locator('[data-field="scope"]').nth(0)).to_have_text('Ice cream.')
                page.reload()
                expect(page.get_by_label('First mark')).to_have_value('0607708')
                page.goto(base)
                shots=ROOT/'browser-checks';shots.mkdir(exist_ok=True)
                page.screenshot(path=str(shots/'desktop.png'))
                page.set_viewport_size({'width':390,'height':844})
                for width in [390,320]:
                    page.set_viewport_size({'width':width,'height':844})
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    assert page.get_by_role('link',name='Find a trademark').bounding_box()['y']<650
                page.screenshot(path=str(shots/'mobile.png'))
                page.get_by_label('Nice class').select_option('9')
                page.get_by_label('Order by').select_option('new')
                page.reload()
                cards=page.locator('[data-mark]:visible')
                expect(cards).to_have_count(sum(9 in r['classes'] for r in records.values()))
                dates=cards.evaluate_all('rows => rows.map(row => row.dataset.filed)')
                assert dates==sorted(dates,reverse=True)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.get_by_role('button',name='Clear').click()
                expect(cards).to_have_count(len(records))
                # Search transfers only on a deliberate click. Capture the outgoing
                # navigation locally so CI does not depend on the national service.
                sent=[]
                def intercept(route):
                    sent.append(route.request.url)
                    route.fulfill(body="CIPO search",content_type="text/plain")
                page.route('https://ised-isde.canada.ca/**',intercept)
                page.get_by_label('Find a mark or number').fill('Absent brand & café')
                expect(page.locator('[data-matches]')).to_contain_text('No match among these')
                expect(page.locator('[data-mark]:visible')).to_have_count(0)
                expect(page.locator('[data-blank]')).to_be_visible()
                assert page.locator('.national-shortcut').get_attribute('href') == page.locator('[data-national]').get_attribute('href')
                assert not sent
                page.locator('[data-national]').click()
                query=parse_qs(urlparse(sent[0]).query)
                assert json.loads(unquote(query['payload'][0]))['textfield1']=='Absent brand & café'
                page.goto(base+'records/')
                choices=page.locator('[data-status-choice]')
                assert sum(int(n) for n in choices.locator('strong').all_text_contents()) == len(records)
                choices.first.click()
                selected=choices.first.get_attribute('data-status-choice')
                expect(page.get_by_label('CIPO status')).to_have_value(selected)
                expect(page.locator('[data-mark]:visible')).to_have_count(sum(r['status']==selected for r in records.values()))
                page.get_by_role('button',name='Clear').click()
                page.locator('[data-related-pair] a').first.click()
                expect(page.locator('[data-compare]')).to_be_visible()
                assert '#compare' in page.url
                page.goto(base+'records/')
                page.get_by_label('Find a mark or number').fill('0,871,883')
                expect(page.locator('[data-mark]:visible')).to_have_count(1)
                expect(page.locator('[data-number]')).to_have_attribute('href','https://ised-isde.canada.ca/cipo/trademark-search/871883?lang=eng')
                page.get_by_label('CIPO status').select_option(selected_status)
                page.get_by_role('button',name='Donair').click()
                expect(page.get_by_label('CIPO status')).to_have_value('')
                expect(page.locator('[data-number]')).to_be_hidden()
                expect(page.locator('[data-mark]:visible')).to_have_count(sum('donair' in r['name'].lower() for r in records.values()))
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.get_by_role('button',name='Clear').click()
                expect(page.locator('[data-mark]:visible')).to_have_count(len(records))
                page.goto(base)
                page.locator('[data-pairs] a').filter(has_text='TIMBITS').first.click()
                expect(page.locator('[data-field="scope"]').last).to_contain_text('virtual worlds')
                page.goto(base)
                page.get_by_role('link',name='Read the timeline').click()
                expect(page.locator('h1')).to_have_text('COFFEE CRISP')
                expect(page.get_by_text('Registration TMA510375.')).to_be_visible()
                page.locator('details summary').click()
                context=browser.new_context(java_script_enabled=False,viewport={'width':320,'height':720})
                native=context.new_page()
                native.goto(base+'records/')
                native.locator('a[href="./0170580/"]').click()
                expect(native.locator('h1')).to_have_text('BLUENOSE')
                expect(native.locator('.state')).to_have_text(records['0170580']['status'])
                assert native.evaluate('document.documentElement.scrollWidth <= innerWidth')
                native.get_by_role('link',name='What can CIPO redact').click()
                assert native.url == base+'address-privacy/'
                native.get_by_label('The address you want masked').check()
                native.locator('details summary').click()
                expect(native.locator('details p')).to_be_visible()
                assert native.evaluate('document.documentElement.scrollWidth <= innerWidth')
                native.goto(base+'highlights/#hockey')
                expect(native.locator('#hockey a[href="../records/0357653/"]')).to_be_visible()
                assert native.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.goto(base+'highlights/#bluenose')
                page.locator('#bluenose .secondary').click()
                expect(page.get_by_label('First mark')).to_have_value('0170580')
                expect(page.get_by_label('Second mark')).to_have_value('0234232')
                for width in (320,1200):
                    page.set_viewport_size({'width':width,'height':900})
                    page.goto(base+('records/' if width==320 else ''))
                    expect(page.locator('#query-note')).to_be_visible()
                    page.get_by_label('Find a mark or number').fill('CANADARM')
                    assert 'q=CANADARM' in page.url
                    with page.expect_request(base+'address-privacy/') as request:
                        page.get_by_role('link',name='Is your home address').click()
                    assert 'referer' not in request.value.all_headers()
                    assert page.url == base+'address-privacy/'
                    expect(page.locator('main input:not([type=checkbox]), main form, main textarea')).to_have_count(0)
                    checks=page.get_by_role('checkbox')
                    expect(checks).to_have_count(5)
                    local_requests=[]
                    def record_request(req):
                        local_requests.append(req.url)
                    page.on('request',record_request)
                    checks.first.check()
                    expect(checks.first).to_be_checked()
                    checks.first.uncheck()
                    page.remove_listener('request',record_request)
                    assert not local_requests and page.url == base+'address-privacy/'
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.screenshot(path=str(shots/f'privacy-{width}.png'),full_page=True)
                    page.goto(base+'fees/')
                    expect(page.locator('.fee-amount').first).to_have_text('$491.06')
                    page.locator('button[data-example]').filter(has_text='CANADARM').click()
                    expect(page.locator('.fee-amount').first).to_have_text('$2,130.50')
                    expect(page.locator('.fee-amount').last).to_have_text('$2,166.68')
                    page.locator('#example a').click()
                    page.get_by_role('link',name='What would this class count cost to file or renew?').click()
                    expect(page.locator('#count')).to_have_value('12')
                    page.locator('#count').fill('0')
                    expect(page.locator('.fee-amount')).to_have_count(0)
                    page.locator('#count').fill('2')
                    page.locator('#service').select_option('renewal')
                    page.locator('#channel').select_option('other')
                    expect(page.locator('.fee-amount').first).to_have_text('$929.59')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                browser.close()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()
if __name__=='__main__':
    run()
