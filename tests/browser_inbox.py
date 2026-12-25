"""Optional pytest run with Playwright and installed Chrome."""
from threading import Thread

import pytest
from werkzeug.serving import make_server
from istamer.web import create_app


def test_inbox_browser(tmp_path):
    playwright = pytest.importorskip('playwright.sync_api')
    app = create_app(tmp_path / 'browser.sqlite3', testing=True)
    svc = app.extensions['istamer_service']
    server = make_server('127.0.0.1', 0, app)
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with playwright.sync_playwright() as engine:
            browser = engine.chromium.launch(channel='chrome')
            page = browser.new_page()
            page.set_default_timeout(4000)
            page.goto(origin + '/login')
            page.fill('[name=username]', 'A01')
            page.fill('[name=password]', 'demo-only')
            page.click('button[type=submit]')
            bell = page.locator('#bell')
            bell.press('Enter')
            page.get_by_text('No notifications yet.').wait_for()
            page.keyboard.press('Escape')
            assert bell.evaluate('e => e === document.activeElement')
            plan = svc.generate_current('A01', ['K03'])
            svc.approve_and_execute('A01', plan.id, plan.version, svc.now())
            for width in (360, 768, 1440):
                page.set_viewport_size(dict(width=width, height=800))
                svc.notifications.create('A01', 'TEST', 'Notice', '<b>Example</b>', key=f'test:{width}')
                page.goto(origin + '/plans/' + plan.id)
                page.get_by_text('Before execution', exact=True).wait_for()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.route('**/notifications', lambda route: route.fulfill(status=503), times=1)
                bell.click()
                page.get_by_text('Retry', exact=True).click()
                page.get_by_text('<b>Example</b>').first.wait_for()
                assert page.locator('#inbox').evaluate('e => e.scrollWidth <= e.clientWidth')
                count = int(bell.inner_text())
                mark = page.get_by_text('Mark as read', exact=True).first
                page.route('**/notifications/*/read', lambda route: route.fulfill(status=503), times=1)
                mark.click()
                page.get_by_text('Could not mark as read.', exact=False).wait_for()
                assert int(bell.inner_text()) == count
                mark.click()
                page.get_by_text(f'{count-1} unread', exact=True).wait_for()
                assert int(bell.inner_text()) == count-1
                page.locator('#inbox form button').click()
                page.reload()
                assert int(bell.inner_text()) == count-1
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
