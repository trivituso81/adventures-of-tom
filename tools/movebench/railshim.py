"""animux1: the Move Workbench shows one section at a time (a rail of tabs), so a test that taps a control
in a section that is not on screen has to open that section first, the way a person would tap its tab.
`import railshim` (after playwright is imported) makes every click, fill, press, check, select and hover
call window.wbShowFor(element) first. The page does nothing for an element that is already on screen,
for the wide dashboard layout, or for a page that has no workbench."""
from playwright.sync_api import Locator, Page

_JS = "el=>{try{if(window.wbShowFor)window.wbShowFor(el)}catch(e){}}"
_ACTS = ['click', 'dblclick', 'fill', 'press', 'type', 'check', 'uncheck', 'hover', 'select_option',
         'set_input_files', 'scroll_into_view_if_needed', 'tap', 'focus']


def _loc(name):
    orig = getattr(Locator, name)

    def f(self, *a, **k):
        try:
            self.first.evaluate(_JS, timeout=2500)
        except Exception:
            pass
        return orig(self, *a, **k)
    f.__name__ = name
    return f


def _page(name):
    orig = getattr(Page, name)

    def f(self, selector, *a, **k):
        try:
            self.locator(selector).first.evaluate(_JS, timeout=2500)
        except Exception:
            pass
        return orig(self, selector, *a, **k)
    f.__name__ = name
    return f


for _n in _ACTS:
    if hasattr(Locator, _n):
        setattr(Locator, _n, _loc(_n))
    if hasattr(Page, _n):
        setattr(Page, _n, _page(_n))


# waiting for a control to become visible: open its section on the way (the section may not be on screen yet)
import time as _time
from playwright.sync_api import TimeoutError as _TE

_wfs = Page.wait_for_selector


def _wait_selector(self, selector, *a, **k):
    total = k.pop('timeout', 30000) or 30000
    end = _time.time() + total / 1000.0
    err = None
    while True:
        try:
            self.locator(selector).first.evaluate(_JS, timeout=300)
        except Exception:
            pass
        try:
            return _wfs(self, selector, *a, timeout=1200, **k)
        except _TE as e:
            err = e
            if _time.time() > end:
                raise err


Page.wait_for_selector = _wait_selector

_lwf = Locator.wait_for


def _loc_wait(self, *a, **k):
    total = k.pop('timeout', 30000) or 30000
    end = _time.time() + total / 1000.0
    while True:
        try:
            self.first.evaluate(_JS, timeout=300)
        except Exception:
            pass
        try:
            return _lwf(self, *a, timeout=1200, **k)
        except _TE as e:
            if _time.time() > end:
                raise e


Locator.wait_for = _loc_wait
