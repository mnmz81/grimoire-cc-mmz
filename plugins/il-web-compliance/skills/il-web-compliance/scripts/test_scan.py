#!/usr/bin/env python3
"""Self-test for scan.py: a bad site must raise the expected findings, a clean site none above Low.

Usage: python3 test_scan.py
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan  # noqa: E402

BAD = {
    "index.html": """<!doctype html><html><head>
<meta name="viewport" content="width=device-width, user-scalable=no">
<script src="https://www.googletagmanager.com/gtag/js?id=G-X"></script>
<script>(function(h,o,t,j,a,r){h.hj=h.hj||function(){};h._hjSettings={hjid:1};})</script>
</head><body>
<img src="hero.jpg">
<div onClick="go()">Go</div>
<button><svg></svg></button>
<a href="/x">לחצו כאן</a>
<form action="http://api.example.com/lead">
  <input type="email" name="email" placeholder="Email">
  <input type="text" name="salary">
  <input type="checkbox" name="newsletter" checked> newsletter
</form>
<video autoplay src="a.mp4"></video>
<script src="https://cdn.userway.org/widget.js"></script>
</body></html>""",
    "app.css": "button:focus { outline: none; }",
    "track.js": "fetch('/api/track?email=' + user.email); const k = '%s';" % ("sk_" + "live_" + "a" * 24),
}

GOOD = {
    "index.html": """<!doctype html><html lang="he" dir="rtl"><head><title>בית</title>
<meta name="viewport" content="width=device-width, initial-scale=1"></head><body>
<img src="logo.png" alt="לוגו העסק">
<button aria-label="סגירה"><svg aria-hidden="true"></svg></button>
<form action="/lead">
  <label for="em">דוא"ל</label><input id="em" type="email" name="email" autocomplete="email">
  <label><input type="checkbox" name="newsletter"> אני מסכים/ה לקבל דיוור</label>
  <p>הפרטים יישמרו במאגר המידע שלנו. <a href="/privacy">מדיניות הפרטיות</a></p>
</form>
<footer><a href="/accessibility">הצהרת נגישות</a></footer>
</body></html>""",
    "app.css": "button:focus-visible { outline: 2px solid; }",
    # patterns that once gave false positives on a real Angular library
    "widget.ts": """const doc = 'Applied to a native `<input type="checkbox">` element.';
template: `<button type="button" (click)="x()"><ng-content /></button>
<mui-form-field label="Work email" controlId="work"><input muiInput id="work" type="text" /></mui-form-field>
<a muiSidebarItem [label]="link.label" href="/a"></a>
<div class="panel" tabindex="-1" (click)="$event.stopPropagation()"></div>`""",
    "main-ABC123.js": "var a={closed:!0,subscribe(t){return t},checked:true,x:1};" * 20,  # minified rxjs bundle
    # patterns that once gave false positives on a real Angular blog
    "search.ts": """/** Pure: reads <html lang> from page source. */
const lang = /<html\\b[^>]*\\blang=["']?([\\w-]+)/i.exec(html)?.[1];""",
    "cards.html": """<a class="card" [href]="card.href">
  <img [src]="card.src" [alt]="card.alt" />
</a>
<div class="prose" [innerHTML]="safeHtml()" (click)="onClick($event)"></div>""",
}


def run(files):
    with tempfile.TemporaryDirectory() as d:
        for name, body in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(body)
        s = scan.Scan(d)
        s.walk()
        s.finish()
        return s.findings


class ScanTest(unittest.TestCase):
    def test_bad_site(self):
        ids = {f["id"] for f in run(BAD)}
        expected = {"P-FORM-NO-NOTICE", "P-SENSITIVE", "P-TRACKER", "P-SESSION-REPLAY", "P-HTTP", "P-PII-IN-URL",
                    "P-MARKETING-PRECHECKED", "P-SECRET", "P-NO-POLICY", "A-HTML-LANG", "A-PAGE-TITLE", "A-IMG-ALT",
                    "A-INPUT-LABEL", "A-ZOOM-DISABLED", "A-CLICK-DIV", "A-NO-NAME", "A-LINK-TEXT", "A-AUTOPLAY",
                    "A-OVERLAY", "A-FOCUS-HIDDEN", "A-NO-STATEMENT"}
        self.assertEqual(expected - ids, set(), "missed findings")

    def test_clean_site(self):
        noisy = [f for f in run(GOOD) if f["severity"] != "Low"]
        self.assertEqual(noisy, [], "false positives on clean site")

    def test_no_duplicates(self):
        keys = [(f["id"], f["file"], f["line"]) for f in run(BAD)]
        self.assertEqual(len(keys), len(set(keys)))


if __name__ == "__main__":
    unittest.main()
