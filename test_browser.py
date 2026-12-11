"""Optional browser integration tests: pip install playwright; install Chromium or set CHROMIUM_PATH."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(os.environ.get('DEMO_URL','http://127.0.0.1:8765/'))
    assert '4396' in page.locator('#kpis').inner_text()
    page.locator('#caseFinding').click();page.locator('[name=status]').last.select_option('Closed');page.locator('#form button.primary').click();assert 'Retest must pass' in page.locator('#err').inner_text();page.locator('#cancel').click()
    page.locator('#caseTest').click();page.locator('[name=status]').last.select_option('Pass');page.locator('#form button.primary').click();assert 'AUD-0002: Pass' in page.locator('#caseState').inner_text()
    page.locator('#caseFinding').click();page.locator('[name=status]').last.select_option('Closed');page.locator('#form button.primary').click();assert 'FIN-0001: Closed' in page.locator('#caseState').inner_text()
    page.reload();assert 'FIN-0001: Closed' in page.locator('#caseState').inner_text()
    page.locator('#history').click();assert 'AUD-0002' in page.locator('#logbody').inner_text();page.locator('#log button').click()
    page.locator('[data-module="Audit tests"]').click();page.locator('#status').select_option('Fail');assert '80 matching' in page.locator('#count').inner_text()
    with page.expect_download() as download: page.locator('#export').click()
    assert download.value.suggested_filename=='Audit_tests.csv'
    assert not errors,errors
    print('PASS: browser render, closure gate, retest, closure, persistence, history, filter, CSV download; no uncaught page errors')
    browser.close()
