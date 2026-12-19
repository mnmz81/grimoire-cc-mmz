#!/usr/bin/env python3
"""Heuristic compliance scanner for Israeli websites: privacy (Amendment 13) + accessibility (IS 5568 / WCAG AA).

Usage:
  scan.py <site-root>            human-readable report
  scan.py <site-root> --json     JSON findings (for the skill to post-process)
Exit code: 2 if any Critical finding, else 0.

Regex over source files (HTML, JSX/TSX, Angular/Vue/Svelte/Astro templates, CSS). Every hit is a lead to confirm
by reading the file, not a verdict. Python 3.8+ stdlib only.
"""
import argparse
import json
import os
import re
import sys

VERSION = "1.0"

SRC_EXT = {".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".mjs", ".vue", ".svelte", ".astro", ".php",
           ".njk", ".hbs", ".ejs", ".liquid", ".erb", ".cshtml", ".mdx"}
CSS_EXT = {".css", ".scss", ".sass", ".less"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "out", ".next", ".nuxt", ".angular", ".svelte-kit", "coverage",
             "vendor", ".cache", ".turbo", ".vercel", ".output", "storybook-static", "__pycache__", "generated",
             "testing", "e2e", "__tests__", "__mocks__", "fixtures"}
SKIP_FILE = re.compile(r"\.(spec|test|stories|min)\.[a-z]+$|\.d\.ts$")
MAX_BYTES = 1_500_000

SEVERITY_ORDER = ["Critical", "High", "Medium", "Low"]

I = re.IGNORECASE
S = re.IGNORECASE | re.DOTALL

# --- privacy patterns ---
PII_FIELD = re.compile(
    r"""<(input|textarea|select)\b[^>]*?(type\s*=\s*["'](email|tel)["']|"""
    r"""(name|id|formControlName|v-model|bind:value|autocomplete)\s*=\s*["'{][^"'}]*?"""
    r"""(e-?mail|phone|tel\b|mobile|first.?name|last.?name|full.?name|fullname|\bname\b|address|id.?number|teudat|"""
    r"""tz\b|passport|birth|שם|טלפון|דוא"?ל|כתובת))""", S)
NOTICE_WORDS = re.compile(r"privacy|פרטיות|סעיף\s*11|מאגר\s+המידע", I)
SENSITIVE = re.compile(
    r"""(name|id|formControlName|v-model|bind:value)\s*=\s*["'{][^"'}]*?(health|medical|diagnos|illness|disab|"""
    r"""salary|income|bank|account.?number|iban|credit|card.?number|cvv|biometric|face.?id|fingerprint|religio|"""
    r"""politic|criminal|sexual|ethnic|id.?number|teudat|passport)""", I)
GEOLOCATION = re.compile(r"navigator\.geolocation\.(getCurrentPosition|watchPosition)")
TRACKERS = [
    ("Google Analytics / GTM", re.compile(r"googletagmanager\.com|google-analytics\.com|\bgtag\s*\(|\bga\s*\(\s*['\"]create", I)),
    ("Meta Pixel", re.compile(r"connect\.facebook\.net|\bfbq\s*\(", I)),
    ("TikTok Pixel", re.compile(r"analytics\.tiktok\.com|\bttq\.(load|track)", I)),
    ("LinkedIn Insight", re.compile(r"snap\.licdn\.com|_linkedin_partner_id", I)),
    ("Segment", re.compile(r"cdn\.segment\.com|analytics\.load\s*\(", I)),
    ("Mixpanel", re.compile(r"mixpanel\.(init|track)|cdn\.mxpnl\.com", I)),
    ("Amplitude", re.compile(r"amplitude\.(init|getInstance)|cdn\.amplitude\.com", I)),
    ("Intercom", re.compile(r"widget\.intercom\.io|\bIntercom\s*\(", I)),
    ("Tawk.to", re.compile(r"embed\.tawk\.to", I)),
    ("Crisp", re.compile(r"client\.crisp\.chat", I)),
]
SESSION_REPLAY = [
    ("Hotjar", re.compile(r"static\.hotjar\.com|\bhj\s*\(\s*['\"]|_hjSettings", I)),
    ("Microsoft Clarity", re.compile(r"clarity\.ms|\bclarity\s*\(\s*['\"]", I)),
    ("FullStory", re.compile(r"fullstory\.com|_fs_org", I)),
    ("LogRocket", re.compile(r"LogRocket\.init|cdn\.logrocket", I)),
    ("Smartlook", re.compile(r"smartlook\.com|smartlook\s*\(\s*['\"]init", I)),
]
INSECURE_URL = re.compile(
    r"""(action|src|fetch\s*\(|axios\.\w+\s*\(|\burl\s*:|baseURL\s*:|apiUrl\s*[:=])\s*=?\s*[`"']http://"""
    r"""(?!localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\]|www\.w3\.org|schemas\.|purl\.org|ns\.adobe)""", I)
FORM_ACTION_HTTP = re.compile(r"""<form\b[^>]*action\s*=\s*["']http://(?!localhost|127\.)""", I)
PII_IN_URL = re.compile(r"""[?&](e-?mail|phone|tel|mobile|full_?name|first_?name|last_?name|id_?number|tz|address)=""", I)
MARKETING = re.compile(r"marketing|newsletter|subscribe|promo|mailing|דיוור|ניוזלטר|עדכונים|פרסומ|שיווק", I)
PRECHECK = re.compile(r"""\bchecked\b(?!\s*=\s*["']?(false|\{false\}))|defaultChecked|\[checked\]\s*=\s*["']true|"""
                      r""":\s*\[\s*true\b|FormControl\s*\(\s*true|useState\s*\(\s*true\s*\)|:\s*true\s*[,}]""", I)
SECRETS = re.compile(r"sk_live_[0-9a-zA-Z]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN (RSA |EC )?PRIVATE KEY-----|service_role")

# --- accessibility patterns ---
HTML_TAG = re.compile(r"<html\b[^>]*>", I)
IMG_TAG = re.compile(r"<(img|Image)\b(?:[^>{]|\{[^}]*\})*?/?>", re.DOTALL)
ALT_ATTR = re.compile(r"""(\s|^)(\[?alt\]?|:alt|\[attr\.alt\]|aria-hidden|role\s*=\s*["']presentation)\s*=""", I)
FIELD_TAG = re.compile(r"<(input|select|textarea)\b(?:[^>{]|\{[^}]*\})*?/?>", re.IGNORECASE | re.DOTALL)
NON_LABELLED_TYPES = re.compile(r"""type\s*=\s*["'](hidden|submit|button|reset|image)["']""", I)
ARIA_NAME = re.compile(r"""(aria-label|aria-labelledby|ariaLabel|\[attr\.aria-label\]|\[attr\.aria-labelledby\]|title|"""
                       r"""(?<![\w.-])\[?label\]?)\s*=""", I)  # bare label= : component renders its own name
SLOTTED = re.compile(r"<ng-content|<slot\b|\{\s*(props\.)?children\s*\}|\{@render|\{#slot", I)
STOP_ONLY_CLICK = re.compile(r"""(\(click\)|@click|on:click|onClick)\s*=\s*["'{]\s*(\(?\w*\)?\s*=>\s*)?\$?\w*\.stopPropagation\(\)\s*;?\s*["'}]""")
ID_ATTR = re.compile(r"""(?<![\w-])\[?id\]?\s*=\s*["'{]\s*([\w:.-]+)""")
LABEL_FOR = re.compile(r"""(?<![\w-])(for|htmlFor|\[for\]|\[attr\.for\])\s*=\s*["'{]\s*([\w:.-]+)""")
LABEL_OPEN = re.compile(r"<label\b", I)
LABEL_CLOSE = re.compile(r"</label\s*>", I)
VIEWPORT = re.compile(r"""<meta\b[^>]*name\s*=\s*["']viewport["'][^>]*>""", I)
ZOOM_BLOCK = re.compile(r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0+)?(?![\d.])", I)
OUTLINE_NONE = re.compile(r"outline\s*:\s*(none|0)\b", I)
FOCUS_VISIBLE = re.compile(r":focus-visible|focus-visible:", I)
TABINDEX_POS = re.compile(r"""tab[iI]ndex\s*=\s*["'{]?\s*[1-9]""")
CLICK_DIV = re.compile(r"""<(div|span|li|td|img)\b[^>]*?(\(click\)|onClick|@click|v-on:click|on:click)\s*=[^>]*>""", re.DOTALL)
INJECTED_HTML = re.compile(r"\[innerHTML\]|dangerouslySetInnerHTML|v-html|\{@html")
ROLE_ATTR = re.compile(r"""\brole\s*=""", I)
AUTOPLAY = re.compile(r"<(video|audio)\b[^>]*\bautoplay\b[^>]*>", I)
OVERLAYS = re.compile(r"accessibe\.com|acsbapp|userway\.org|equalweb|nagich|enable\.co\.il|accessiway|"
                      r"onthemap|access-widget|accessibility-widget|negishut-plugin|כפתור\s+נגישות", I)
VAGUE_LINK = re.compile(r">\s*(לחץ כאן|לחצו כאן|click here|here|read more|קרא עוד|קראו עוד|למידע נוסף|עוד)\s*</a", I)
BUTTON = re.compile(r"<(button|a)\b([^>]*)>(.*?)</\1\s*>", re.DOTALL | re.IGNORECASE)
TAGS = re.compile(r"<[^>]+>")
TITLE_TAG = re.compile(r"<title\b", I)
STATEMENT = re.compile(r"הצהרת\s+(ה)?נגישות|accessibility[\s-]+statement|/accessibility\b|/negishut|/nagishut|"
                       r"accessibility-statement|נגישות-האתר", I)
PRIVACY_PAGE = re.compile(r"מדיניות\s+(ה)?פרטיות|privacy[\s-]+policy|/privacy\b|privacy-policy|/פרטיות", I)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def in_code_span(text, pos):
    """Tag written as `<input>` in prose/docs, not real markup."""
    return pos > 0 and text[pos - 1] == "`" and text.find("`", pos) != -1 and text.find("`", pos) < text.find(">", pos) + 2


def snippet(text, pos, width=110):
    start = text.rfind("\n", 0, pos) + 1
    end = text.find("\n", pos)
    line = text[start:end if end != -1 else len(text)].strip()
    return line[:width] + ("…" if len(line) > width else "")


class Scan:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.findings = []
        self.seen = set()
        self.files = 0
        self.pii_files = []
        self.trackers = {}
        self.has_statement = False
        self.has_privacy_page = False
        self.has_focus_visible = False
        self.outline_hits = []

    def add(self, fid, domain, severity, path, text, pos, msg):
        rel, line = os.path.relpath(path, self.root), line_of(text, pos)
        if (fid, rel, line) in self.seen:
            return
        self.seen.add((fid, rel, line))
        self.findings.append({"id": fid, "domain": domain, "severity": severity, "file": rel, "line": line,
                              "message": msg, "snippet": snippet(text, pos)})

    def walk(self):
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
            for name in filenames:
                ext = os.path.splitext(name)[1].lower()
                if ext not in SRC_EXT and ext not in CSS_EXT or SKIP_FILE.search(name):
                    continue
                path = os.path.join(dirpath, name)
                if PRIVACY_PAGE.search(path):
                    self.has_privacy_page = True
                if STATEMENT.search(path) or re.search(r"accessib|negishut|nagishut", name, I):
                    self.has_statement = True
                try:
                    if os.path.getsize(path) > MAX_BYTES:
                        continue
                    with open(path, encoding="utf-8", errors="replace") as fh:
                        text = fh.read()
                except OSError:
                    continue
                self.files += 1
                if ext in CSS_EXT:
                    self.css(path, text)
                else:
                    self.source(path, text)
                    self.css(path, text)  # inline <style> / styled-components

    # ---------- per-file checks ----------
    def css(self, path, text):
        if FOCUS_VISIBLE.search(text):
            self.has_focus_visible = True
        for m in OUTLINE_NONE.finditer(text):
            self.outline_hits.append((path, text, m.start()))

    def source(self, path, text):
        if STATEMENT.search(text):
            self.has_statement = True
        if PRIVACY_PAGE.search(text):
            self.has_privacy_page = True
        self.privacy(path, text)
        self.a11y(path, text)

    def privacy(self, path, text):
        pii = PII_FIELD.search(text)
        if pii:
            self.pii_files.append(os.path.relpath(path, self.root))
            if not NOTICE_WORDS.search(text):
                self.add("P-FORM-NO-NOTICE", "privacy", "Critical", path, text, pii.start(),
                         "Collects personal data but this file has no privacy notice / link. Section 11 needs: "
                         "duty or voluntary + result of refusing, purpose, recipients, access right, correction right.")
        for m in SENSITIVE.finditer(text):
            self.add("P-SENSITIVE", "privacy", "High", path, text, m.start(),
                     "Possible sensitive data (מידע בעל רגישות מיוחדת): doubles fines. Confirm HTTPS, no URL/analytics "
                     "leakage, masking in session replay, explicit mention in the notice.")
        for m in GEOLOCATION.finditer(text):
            self.add("P-SENSITIVE", "privacy", "High", path, text, m.start(),
                     "Collects precise location: personal data, sensitive if it reveals a protected category. "
                     "Disclose purpose and recipients before asking.")
        for name, rx in TRACKERS:
            m = rx.search(text)
            if m:
                self.trackers.setdefault(name, os.path.relpath(path, self.root))
                self.add("P-TRACKER", "privacy", "Medium", path, text, m.start(),
                         "Third-party tracker '%s': online identifiers are personal data. Name it, its purpose and "
                         "recipient in the privacy policy; if EU users, require prior consent." % name)
        for name, rx in SESSION_REPLAY:
            m = rx.search(text)
            if m:
                self.trackers.setdefault(name, os.path.relpath(path, self.root))
                self.add("P-SESSION-REPLAY", "privacy", "High", path, text, m.start(),
                         "Session replay '%s' can capture what users type. Mask all inputs; never record sensitive "
                         "fields; disclose in the privacy policy." % name)
        for m in FORM_ACTION_HTTP.finditer(text):
            self.add("P-HTTP", "privacy", "Critical", path, text, m.start(),
                     "Form posts over plain HTTP: personal data unencrypted (security regs, reg. 14).")
        for m in INSECURE_URL.finditer(text):
            if FORM_ACTION_HTTP.match(text, text.rfind("<", 0, m.start() + 1)):
                continue
            self.add("P-HTTP", "privacy", "High", path, text, m.start(),
                     "Plain http:// endpoint or resource. Use HTTPS everywhere (security regs, reg. 14).")
        for m in PII_IN_URL.finditer(text):
            self.add("P-PII-IN-URL", "privacy", "High", path, text, m.start(),
                     "Personal data in a URL query string: leaks to logs, referrers and analytics. Send in a POST body.")
        for m in re.finditer(r"<input\b[^>]*>|^.*$", text, re.IGNORECASE | re.MULTILINE):
            chunk = m.group(0)
            if len(chunk) > 400:  # minified bundle line: 'subscribe' + ':true,' match by chance
                continue
            if MARKETING.search(chunk) and PRECHECK.search(chunk) and re.search(r"checkbox|checked|consent|true", chunk, I):
                self.add("P-MARKETING-PRECHECKED", "privacy", "High", path, text, m.start(),
                         "Marketing consent looks pre-checked / defaults to true. Communications Law s.30A needs "
                         "active opt-in: unchecked box, separate from terms.")
        for m in SECRETS.finditer(text):
            self.add("P-SECRET", "privacy", "Critical", path, text, m.start(),
                     "Secret or privileged key in source shipped to the browser / repo. Move to server env and rotate it.")

    def a11y(self, path, text):
        # <html> in a .ts/.js file is a comment or regex about markup; JSX/TSX layouts can hold the real one.
        script_only = os.path.splitext(path)[1].lower() in {".ts", ".js", ".mjs"}
        for m in ([] if script_only else HTML_TAG.finditer(text)):
            tag = m.group(0)
            if not re.search(r"\blang\s*=", tag, I):
                self.add("A-HTML-LANG", "a11y", "High", path, text, m.start(),
                         "<html> without lang (WCAG 3.1.1). Use lang=\"he\" dir=\"rtl\" for Hebrew.")
            elif re.search(r"""lang\s*=\s*["'](he|ar|iw)""", tag, I) and not re.search(r"\bdir\s*=", tag, I):
                self.add("A-HTML-LANG", "a11y", "Medium", path, text, m.start(),
                         "Hebrew/Arabic page without dir=\"rtl\" on <html>.")
            if not TITLE_TAG.search(text):
                self.add("A-PAGE-TITLE", "a11y", "Medium", path, text, m.start(), "Page has no <title> (WCAG 2.4.2).")
        for m in IMG_TAG.finditer(text):
            if not ALT_ATTR.search(m.group(0)):
                self.add("A-IMG-ALT", "a11y", "High", path, text, m.start(),
                         "Image without alt (WCAG 1.1.1). Decorative: alt=\"\"; informative: describe it.")
        self.labels(path, text)
        for m in VIEWPORT.finditer(text):
            if ZOOM_BLOCK.search(m.group(0)):
                self.add("A-ZOOM-DISABLED", "a11y", "Medium", path, text, m.start(),
                         "Viewport blocks zoom (user-scalable=no / maximum-scale=1). WCAG 1.4.4: remove it.")
        for m in TABINDEX_POS.finditer(text):
            self.add("A-TABINDEX-POSITIVE", "a11y", "Medium", path, text, m.start(),
                     "Positive tabindex breaks focus order (WCAG 2.4.3). Use 0 or -1 and DOM order.")
        for m in CLICK_DIV.finditer(text):
            if not ROLE_ATTR.search(m.group(0)) and not STOP_ONLY_CLICK.search(m.group(0)) \
                    and not INJECTED_HTML.search(m.group(0)):  # delegated clicks on rendered buttons
                self.add("A-CLICK-DIV", "a11y", "High", path, text, m.start(),
                         "Click handler on a non-interactive element, no role: unreachable by keyboard (WCAG 2.1.1). "
                         "Use <button>/<a>.")
        for m in AUTOPLAY.finditer(text):
            sev = "Medium" if re.search(r"\bmuted\b", m.group(0), I) else "High"
            self.add("A-AUTOPLAY", "a11y", sev, path, text, m.start(),
                     "Autoplaying media: needs pause/stop control; audio must not autoplay (WCAG 1.4.2, 2.2.2).")
        for m in OVERLAYS.finditer(text):
            self.add("A-OVERLAY", "a11y", "Medium", path, text, m.start(),
                     "Accessibility overlay widget. It does not fix the markup and does not count toward IS 5568; "
                     "sites relying on it alone are still sued.")
        for m in VAGUE_LINK.finditer(text):
            self.add("A-LINK-TEXT", "a11y", "Low", path, text, m.start(),
                     "Vague link text (WCAG 2.4.4). Say where the link goes.")
        for m in BUTTON.finditer(text):
            attrs, inner = m.group(2), m.group(3)
            if in_code_span(text, m.start()) or ARIA_NAME.search(attrs) or SLOTTED.search(inner) \
                    or re.search(r"""(\[alt\]|\[attr\.alt\]|:alt|\balt)\s*=\s*["'{][^"'}]+""", inner) or ARIA_NAME.search(inner):
                continue
            visible = TAGS.sub(" ", inner)
            if not re.search(r"\w", visible, re.UNICODE):
                self.add("A-NO-NAME", "a11y", "High", path, text, m.start(),
                         "<%s> with no text and no aria-label (icon-only?). Screen readers announce nothing "
                         "(WCAG 4.1.2, 2.4.4)." % m.group(1).lower())

    def labels(self, path, text):
        label_ids = {m.group(2) for m in LABEL_FOR.finditer(text)}
        for m in FIELD_TAG.finditer(text):
            tag = m.group(0)
            if in_code_span(text, m.start()) or NON_LABELLED_TYPES.search(tag) or ARIA_NAME.search(tag):
                continue
            idm = ID_ATTR.search(tag)
            # id referenced elsewhere (label for=, controlId=, aria-*): assume a wrapper labels it
            if idm and (idm.group(1) in label_ids or text.count('"%s"' % idm.group(1)) + text.count("'%s'" % idm.group(1)) > 1):
                continue
            before = text[:m.start()]
            if len(LABEL_OPEN.findall(before)) > len(LABEL_CLOSE.findall(before)):
                continue  # wrapped in <label>
            hint = " Placeholder is not a label." if re.search(r"placeholder", tag, I) else ""
            self.add("A-INPUT-LABEL", "a11y", "High", path, text, m.start(),
                     "Form field without a programmatic label (WCAG 1.3.1, 4.1.2)." + hint)

    # ---------- project-level checks ----------
    def finish(self):
        sev = "Low" if self.has_focus_visible else "Medium"
        for path, text, pos in self.outline_hits:
            self.add("A-FOCUS-HIDDEN", "a11y", sev, path, text, pos,
                     "outline removed" + (" (project has :focus-visible styles; confirm this element is covered)"
                                          if self.has_focus_visible else " and no :focus-visible replacement anywhere"
                                          " (WCAG 2.4.7)."))
        if not self.has_statement:
            self.findings.append({"id": "A-NO-STATEMENT", "domain": "a11y", "severity": "Critical", "file": "(project)",
                                  "line": None, "snippet": "",
                                  "message": "No accessibility statement page or link found (הצהרת נגישות). Required on "
                                             "every covered site (reg. 35): standard+level, what was done, what is not "
                                             "accessible, coordinator contact, update date."})
        if not self.has_privacy_page:
            self.findings.append({"id": "P-NO-POLICY", "domain": "privacy",
                                  "severity": "Critical" if self.pii_files or self.trackers else "Medium",
                                  "file": "(project)", "line": None, "snippet": "",
                                  "message": "No privacy policy page or link found. Needed wherever personal data or "
                                             "trackers are present (s.11 notice, rights, recipients)."})
        rank = {s: i for i, s in enumerate(SEVERITY_ORDER)}
        self.findings.sort(key=lambda f: (f["domain"], rank[f["severity"]], f["file"], f["line"] or 0))

    def summary(self):
        counts = {}
        for f in self.findings:
            counts.setdefault(f["domain"], {s: 0 for s in SEVERITY_ORDER})[f["severity"]] += 1
        return {"version": VERSION, "root": self.root, "files_scanned": self.files, "counts": counts,
                "forms_with_personal_data": self.pii_files, "trackers": self.trackers,
                "has_privacy_page": self.has_privacy_page, "has_accessibility_statement": self.has_statement}


def render(scan):
    s = scan.summary()
    out = ["il-web-compliance scan v%s · %s · %d files" % (VERSION, s["root"], s["files_scanned"]),
           "Heuristic: confirm each hit in the file before reporting it.", ""]
    for domain, title in (("privacy", "PRIVACY (Amendment 13)"), ("a11y", "ACCESSIBILITY (IS 5568 / WCAG AA)")):
        items = [f for f in scan.findings if f["domain"] == domain]
        c = s["counts"].get(domain, {})
        out.append("== %s: %s" % (title, ", ".join("%d %s" % (c.get(k, 0), k) for k in SEVERITY_ORDER)))
        for f in items:
            where = f["file"] + (":%d" % f["line"] if f["line"] else "")
            out.append("[%s] %s %s\n    %s" % (f["severity"], f["id"], where, f["message"]))
            if f["snippet"]:
                out.append("    > " + f["snippet"])
        out.append("")
    if s["trackers"]:
        out.append("Trackers seen: " + ", ".join(sorted(s["trackers"])))
    out.append("Privacy page: %s · Accessibility statement: %s" %
               ("yes" if s["has_privacy_page"] else "NO", "yes" if s["has_accessibility_statement"] else "NO"))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if not os.path.isdir(args.root):
        ap.error("not a directory: %s" % args.root)
    scan = Scan(args.root)
    scan.walk()
    scan.finish()
    if args.json:
        print(json.dumps({"summary": scan.summary(), "findings": scan.findings}, ensure_ascii=False, indent=2))
    else:
        print(render(scan))
    return 2 if any(f["severity"] == "Critical" for f in scan.findings) else 0


if __name__ == "__main__":
    sys.exit(main())
